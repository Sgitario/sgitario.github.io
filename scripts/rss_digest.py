#!/usr/bin/env python3
"""RSS digest generator for the blog agent.

Runs (mainly) from GitHub Actions (`.github/workflows/digest.yml`). Fetches
the configured RSS feeds, asks Claude to pick the articles most relevant to
the author's technical blog and draft three blog post ideas with LinkedIn
posts, then sends the result by email through Gmail SMTP.

Required environment variables:
    ANTHROPIC_API_KEY    Anthropic API key (console.anthropic.com).
    GMAIL_ADDRESS        Gmail account that sends the digest.
    GMAIL_APP_PASSWORD   16-character Gmail app password (no spaces).
    RECIPIENT_EMAIL      Address that receives the digest.
    RSS_FEEDS            Comma-separated RSS feed URLs.

Optional environment variables:
    ANTHROPIC_MODEL       Model override (default: claude-sonnet-5-6).
    MAX_ARTICLE_AGE_DAYS  Recency window for articles (default: 5).
    MAX_ITEMS_PER_FEED    Cap per feed (default: 15).
    PROFILE_CONTEXT       Description of the blog/author used to rank articles.

Exit codes: 0 on success (including "no recent articles"), 1 on failure.
"""

from __future__ import annotations

import html
import logging
import os
import re
import smtplib
import ssl
import sys
from datetime import date, datetime, timedelta, timezone
from email.message import EmailMessage
from typing import Any

import feedparser

try:
    import anthropic
except ImportError:  # pragma: no cover - friendly error when deps missing
    anthropic = None

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465
DEFAULT_MODEL = "claude-sonnet-5-6"
DEFAULT_MAX_AGE_DAYS = 5
DEFAULT_MAX_ITEMS_PER_FEED = 15
LLM_TIMEOUT_SECONDS = 120.0

DEFAULT_PROFILE_CONTEXT = (
    "A senior software engineer's personal technical blog. Topics: Java and "
    "Spring Boot/Quarkus, software architecture (event sourcing, CQRS), "
    "Python, cloud platforms, CI/CD and DevOps practices, and AI/LLM "
    "integration. The author also shares professional insights on LinkedIn."
)

SYSTEM_PROMPT = """\
You are a content strategist for a software engineer's personal technical
blog. You receive a list of recent RSS articles and a short description of
the blog author's profile. Select the topics most relevant to the author's
audience and produce:

1. Exactly three concrete blog post ideas inspired by the articles. For each
   idea include: a working title, a short outline (3-5 bullets), the angle
   that makes it valuable to the author's readers, and a link to the source
   article it is based on.
2. A LinkedIn post draft for each idea (2-4 short paragraphs, professional
   but personal tone, ending with a question that invites discussion).

Format the entire response as a clean, self-contained HTML fragment using
only <h2>, <h3>, <p>, <ul>, <li>, <strong> and <a> tags. Do not include
<html>, <body>, markdown or code fences. Write everything in English.
"""

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
logger = logging.getLogger("rss_digest")


def _required_env(name: str) -> str:
    """Read a required environment variable or exit with a clear error."""
    value = os.environ.get(name, "").strip()
    if not value:
        logger.error("Missing required environment variable: %s", name)
        sys.exit(1)
    return value


def _int_env(name: str, default: int) -> int:
    """Read a positive integer environment variable with a fallback."""
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError:
        logger.warning("Ignoring invalid %s=%r; using default %d", name, raw, default)
        return default
    return value if value > 0 else default


def _strip_html(text: str) -> str:
    """Remove HTML tags, unescape entities and collapse whitespace."""
    without_tags = re.sub(r"<[^>]+>", " ", text or "")
    without_entities = html.unescape(without_tags)
    return re.sub(r"\s+", " ", without_entities).strip()


def fetch_rss_articles(
    feed_urls: list[str],
    max_age_days: int,
    max_items_per_feed: int,
) -> list[dict[str, str]]:
    """Fetch recent entries from the configured RSS feeds.

    A single broken feed never breaks the whole digest.
    """
    cutoff = datetime.now(timezone.utc) - timedelta(days=max_age_days)
    articles: list[dict[str, str]] = []

    for url in feed_urls:
        try:
            parsed = feedparser.parse(url)
            if parsed.bozo and not parsed.entries:
                raise ValueError(f"Could not parse the feed: {parsed.bozo_exception}")
            taken = 0
            for entry in parsed.entries:
                if taken >= max_items_per_feed:
                    break
                published = entry.get("published_parsed") or entry.get("updated_parsed")
                if published is not None:
                    published_dt = datetime(*published[:6], tzinfo=timezone.utc)
                    if published_dt < cutoff:
                        continue
                articles.append(
                    {
                        "title": entry.get("title", "Untitled"),
                        "link": entry.get("link", ""),
                        "summary": _strip_html(entry.get("summary", ""))[:600],
                        "published": entry.get("published", ""),
                    }
                )
                taken += 1
        except Exception as exc:  # noqa: BLE001 - one bad feed must not stop the rest
            logger.error("Failed to fetch RSS feed %s: %s", url, exc)

    logger.info("Fetched %d recent article(s) from %d feed(s)", len(articles), len(feed_urls))
    return articles


def generate_digest_html(articles: list[dict[str, str]], api_key: str, model: str, profile_context: str) -> str:
    """Ask Claude to filter the articles and draft blog post ideas in HTML."""
    if anthropic is None:
        raise RuntimeError("The 'anthropic' package is not installed. Run: pip install -r requirements.txt")

    article_lines = []
    for index, article in enumerate(articles, start=1):
        article_lines.append(
            f"{index}. {article.get('title', 'Untitled')}\n"
            f"   Link: {article.get('link', '(no link)')}\n"
            f"   Summary: {article.get('summary', '(no summary)')}"
        )
    user_prompt = (
        f"Author profile:\n{profile_context}\n\n"
        "Recent RSS articles:\n"
        + "\n".join(article_lines)
        + "\n\nProduce the digest now."
    )

    client = anthropic.Anthropic(api_key=api_key, timeout=LLM_TIMEOUT_SECONDS, max_retries=2)
    logger.info("Calling Claude (%s) with %d articles", model, len(articles))
    message = client.messages.create(
        model=model,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )
    digest_html = "".join(block.text for block in message.content if getattr(block, "text", None)).strip()
    if not digest_html:
        raise RuntimeError("Claude returned an empty digest")
    return digest_html


def send_email(gmail_address: str, app_password: str, recipient: str, subject: str, html_body: str) -> None:
    """Send the digest via Gmail SMTP (SSL, port 465) using an App Password."""
    message = EmailMessage()
    message["From"] = gmail_address
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(
        "This digest is formatted in HTML; please view it with an HTML-capable email client."
    )
    message.add_alternative(html_body, subtype="html")

    with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=ssl.create_default_context(), timeout=60) as server:
        server.login(gmail_address, app_password)
        server.send_message(message)


def main() -> int:
    api_key = _required_env("ANTHROPIC_API_KEY")
    gmail_address = _required_env("GMAIL_ADDRESS")
    app_password = _required_env("GMAIL_APP_PASSWORD")
    recipient = _required_env("RECIPIENT_EMAIL")
    feeds = [url.strip() for url in _required_env("RSS_FEEDS").split(",") if url.strip()]

    model = os.environ.get("ANTHROPIC_MODEL", "").strip() or DEFAULT_MODEL
    max_age_days = _int_env("MAX_ARTICLE_AGE_DAYS", DEFAULT_MAX_AGE_DAYS)
    max_items_per_feed = _int_env("MAX_ITEMS_PER_FEED", DEFAULT_MAX_ITEMS_PER_FEED)
    profile_context = os.environ.get("PROFILE_CONTEXT", "").strip() or DEFAULT_PROFILE_CONTEXT

    articles = fetch_rss_articles(feeds, max_age_days, max_items_per_feed)
    if not articles:
        logger.warning("No recent articles found in %d feed(s); nothing to send", len(feeds))
        return 0

    try:
        digest_html = generate_digest_html(articles, api_key, model, profile_context)
    except Exception:  # noqa: BLE001 - surfaced as a failed Action run
        logger.exception("Claude digest generation failed")
        return 1

    subject = f"Blog digest - {date.today().isoformat()} ({len(articles)} articles)"
    try:
        send_email(gmail_address, app_password, recipient, subject, digest_html)
    except (smtplib.SMTPException, OSError):
        logger.exception("Failed to send the digest email")
        return 1

    logger.info("Digest sent to %s (%d articles considered)", recipient, len(articles))
    return 0


if __name__ == "__main__":
    sys.exit(main())
