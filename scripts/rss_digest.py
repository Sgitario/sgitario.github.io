#!/usr/bin/env python3
"""RSS digest generator for the blog agent.

Runs (mainly) from GitHub Actions (`.github/workflows/digest.yml`). Fetches
the configured RSS feeds, asks Claude for an industry-trends summary and
three blog post ideas with LinkedIn drafts, and appends a per-feed list of
everything published since the last digest email. The result is sent through
Gmail SMTP.

Authentication (either one):
    ANTHROPIC_API_KEY        Static API key — local development only. In
                             GitHub Actions the script uses Workload Identity
                             Federation instead (no static key to leak).
    ANTHROPIC_FEDERATION_RULE_ID + ANTHROPIC_ORGANIZATION_ID
                             Workload Identity Federation: the SDK exchanges
                             the OIDC JWT at ANTHROPIC_IDENTITY_TOKEN_FILE
                             for a short-lived access token automatically.
                             Optional: ANTHROPIC_SERVICE_ACCOUNT_ID,
                             ANTHROPIC_WORKSPACE_ID.

Required environment variables (email delivery):
    GMAIL_ADDRESS        Gmail account that sends the digest.
    GMAIL_APP_PASSWORD   16-character Gmail app password (no spaces).
    RECIPIENT_EMAIL      Address that receives the digest.

Feeds:
    scripts/feeds.txt    Default source: one URL per line, '#' starts a comment.
    RSS_FEEDS            Optional override: comma-separated URLs.

Optional environment variables:
    ANTHROPIC_MODEL       Model override (default: claude-sonnet-5-6).
    LAST_DIGEST_AT        ISO 8601 timestamp of the previous successful
                          workflow run (set by the workflow).
                          Falls back to a MAX_ARTICLE_AGE_DAYS window.
    MAX_ARTICLE_AGE_DAYS  Fallback recency window (default: 3 days).
    MAX_ITEMS_PER_FEED    Cap per feed for the articles sent to Claude
                          (default: 5) — keeps the prompt small.
    LISTING_MAX_PER_FEED  Cap per feed for the email list of links
                          (default: 10).
    PROFILE_CONTEXT       Description of the blog/author used to rank articles.

Command-line options:
    --check-new-articles  Check for recent feed entries without using Claude
                          or requiring email credentials. Prints a
                          `has_new_articles=true|false` GitHub Actions output.

Exit codes: 0 on success (including "no recent articles"), 1 on failure.
"""

from __future__ import annotations

import argparse
import html
import logging
import os
import re
import smtplib
import socket
import ssl
import sys
from datetime import date, datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path
from typing import Any

import feedparser

try:
    import anthropic
except ImportError:  # pragma: no cover - friendly error when deps missing
    anthropic = None

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465
DEFAULT_MODEL = "claude-sonnet-5-6"
DEFAULT_MAX_AGE_DAYS = 3
DEFAULT_MAX_ITEMS_PER_FEED = 5
DEFAULT_LISTING_MAX_PER_FEED = 10
LLM_TIMEOUT_SECONDS = 120.0
FEEDS_FILE = Path(__file__).resolve().parent / "feeds.txt"

# Polite UA: some feeds reject requests without a recognizable User-Agent.
FEED_USER_AGENT = "sgitario-blog-digest/1.0 (+https://sgitario.github.io)"

# Global socket timeout so a hanging feed never stalls the whole Action run.
socket.setdefaulttimeout(30)

DEFAULT_PROFILE_CONTEXT = (
    "A senior software engineer's personal technical blog. Topics: Java and "
    "Spring Boot/Quarkus, software architecture (event sourcing, CQRS), "
    "Python, cloud platforms, CI/CD and DevOps practices, and AI/LLM "
    "integration. The author also shares professional insights on LinkedIn."
)

SYSTEM_PROMPT = """\
You are a content strategist for a software engineer's personal technical
blog. You receive a list of recent RSS articles and a short description of
the blog author's profile. Produce three sections:

1. An "Industry Trends" section: 5-7 bullets summarizing the most
   significant developments and themes across the articles (new releases,
   architecture shifts, ecosystem moves, notable opinions). Each bullet
   links to the most relevant source article when applicable. Group related
   news under one bullet instead of writing one bullet per article.
2. Exactly three concrete blog post ideas inspired by the articles. For each
   idea include: a working title, a short outline (3-5 bullets), the angle
   that makes it valuable to the author's readers, and a link to the source
   article it is based on.
3. A LinkedIn post draft for each idea (2-4 short paragraphs, professional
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


def _parse_since(raw: str) -> datetime | None:
    """Parse LAST_DIGEST_AT (e.g. GitHub's updated_at for a successful run)."""
    raw = raw.strip()
    if not raw:
        return None
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        logger.warning("Ignoring invalid LAST_DIGEST_AT=%r", raw)
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def load_feed_urls() -> list[str]:
    """Resolve the feed list.

    Precedence: the RSS_FEEDS environment variable (comma-separated) — used
    for testing alternative lists — then `scripts/feeds.txt` (one URL per
    line, '#' starts a comment).
    """
    raw = os.environ.get("RSS_FEEDS", "").strip()
    if raw:
        urls = [url.strip() for url in raw.split(",") if url.strip()]
        if urls:
            return urls

    try:
        lines = FEEDS_FILE.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        logger.error("RSS_FEEDS is not set and %s could not be read: %s", FEEDS_FILE, exc)
        sys.exit(1)

    urls = [line.strip() for line in lines if line.strip() and not line.strip().startswith("#")]
    if not urls:
        logger.error("No feeds found in %s", FEEDS_FILE)
        sys.exit(1)
    return urls


def fetch_recent_feed_items(
    feed_urls: list[str],
    since: datetime | None,
    max_age_days: int,
    max_items_per_feed: int,
) -> list[dict[str, Any]]:
    """Fetch recent entries grouped by feed.

    Returns one dict per feed: {"feed_title", "feed_url", "articles": [...]}
    with the articles published after the cutoff (undated entries are
    included). Feeds with no recent articles are kept with an empty list so
    the email can show them. A single broken feed never breaks the digest.
    """
    cutoff = since or (datetime.now(timezone.utc) - timedelta(days=max_age_days))
    if since:
        logger.info("Listing articles published after %s", cutoff.isoformat())
    else:
        logger.info("No LAST_DIGEST_AT set; falling back to a %d-day window", max_age_days)

    feeds_data: list[dict[str, Any]] = []
    for url in feed_urls:
        feed_data: dict[str, Any] = {"feed_title": url, "feed_url": url, "articles": []}
        try:
            parsed = feedparser.parse(url, request_headers={"User-Agent": FEED_USER_AGENT})
            if parsed.bozo and not parsed.entries:
                raise ValueError(f"Could not parse the feed: {parsed.bozo_exception}")
            if parsed.feed.get("title"):
                feed_data["feed_title"] = parsed.feed["title"]
            taken = 0
            for entry in parsed.entries:
                if taken >= max_items_per_feed:
                    break
                published = entry.get("published_parsed") or entry.get("updated_parsed")
                published_dt = None
                if published is not None:
                    published_dt = datetime(*published[:6], tzinfo=timezone.utc)
                    if published_dt < cutoff:
                        continue
                feed_data["articles"].append(
                    {
                        "title": entry.get("title", "Untitled"),
                        "link": entry.get("link", ""),
                        "summary": _strip_html(entry.get("summary", ""))[:600],
                        "published_dt": published_dt,
                    }
                )
                taken += 1
        except Exception as exc:  # noqa: BLE001 - one bad feed must not stop the rest
            logger.error("Failed to fetch RSS feed %s: %s", url, exc)
        feeds_data.append(feed_data)

    total = sum(len(feed["articles"]) for feed in feeds_data)
    logger.info("Fetched %d recent article(s) from %d feed(s)", total, len(feed_urls))
    return feeds_data


def fetch_digest_feed_data() -> tuple[list[str], list[dict[str, Any]], datetime | None, int]:
    """Fetch feed entries using the digest's configured date and listing limits."""
    feeds = load_feed_urls()
    max_age_days = _int_env("MAX_ARTICLE_AGE_DAYS", DEFAULT_MAX_AGE_DAYS)
    listing_cap_per_feed = _int_env("LISTING_MAX_PER_FEED", DEFAULT_LISTING_MAX_PER_FEED)
    since = _parse_since(os.environ.get("LAST_DIGEST_AT", ""))
    feeds_data = fetch_recent_feed_items(feeds, since, max_age_days, listing_cap_per_feed)
    return feeds, feeds_data, since, max_age_days


def select_prompt_articles(feeds_data: list[dict[str, Any]], cap_per_feed: int) -> list[dict[str, Any]]:
    """Pick at most cap_per_feed articles per feed for the Claude prompt."""
    selected: list[dict[str, Any]] = []
    for feed in feeds_data:
        selected.extend(feed["articles"][:cap_per_feed])
    return selected


def build_listing_html(feeds_data: list[dict[str, Any]], since_label: str) -> str:
    """Render the per-feed list of recent posts as an escaped HTML fragment."""
    parts = [f"<h2>Latest posts per feed ({html.escape(since_label)})</h2>"]
    for feed in feeds_data:
        parts.append(f"<h3>{html.escape(str(feed['feed_title']))}</h3>")
        articles = feed["articles"]
        if not articles:
            parts.append("<p><em>No new posts since the last digest.</em></p>")
            continue
        parts.append("<ul>")
        for article in articles:
            title = html.escape(article["title"] or "Untitled")
            link = html.escape(article["link"], quote=True)
            published = article.get("published_dt")
            when = f" ({published:%d %b})" if published else ""
            parts.append(f'<li><a href="{link}">{title}</a>{when}</li>')
        parts.append("</ul>")
    return "\n".join(parts)


def build_client() -> anthropic.Anthropic:
    """Build the Anthropic client with either authentication mode.

    - Workload Identity Federation (GitHub Actions): no API key. The SDK
      reads ANTHROPIC_FEDERATION_RULE_ID / ANTHROPIC_ORGANIZATION_ID (plus
      the optional ANTHROPIC_SERVICE_ACCOUNT_ID / ANTHROPIC_WORKSPACE_ID)
      and exchanges the OIDC JWT at ANTHROPIC_IDENTITY_TOKEN_FILE for a
      short-lived access token on the first request, refreshing it as needed.
    - Static API key (local development only): set ANTHROPIC_API_KEY.
    """
    if anthropic is None:
        logger.error("The 'anthropic' package is not installed. Run: pip install -r requirements.txt")
        sys.exit(1)

    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if api_key:
        return anthropic.Anthropic(api_key=api_key, timeout=LLM_TIMEOUT_SECONDS, max_retries=2)

    federation_rule_id = os.environ.get("ANTHROPIC_FEDERATION_RULE_ID", "").strip()
    if federation_rule_id:
        logger.info("Using Workload Identity Federation (no static API key)")
        return anthropic.Anthropic(timeout=LLM_TIMEOUT_SECONDS, max_retries=2)

    logger.error(
        "No Anthropic credentials found. Either set ANTHROPIC_API_KEY (local "
        "development) or the Workload Identity Federation variables used by "
        "GitHub Actions (ANTHROPIC_FEDERATION_RULE_ID, "
        "ANTHROPIC_ORGANIZATION_ID, ANTHROPIC_IDENTITY_TOKEN_FILE)."
    )
    sys.exit(1)


def generate_digest_html(
    client: anthropic.Anthropic,
    articles: list[dict[str, Any]],
    model: str,
    profile_context: str,
) -> str:
    """Ask Claude for the trends summary and blog post ideas in HTML."""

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
    parser = argparse.ArgumentParser(description="Generate and send the RSS digest.")
    parser.add_argument(
        "--check-new-articles",
        action="store_true",
        help="Check RSS feeds and print whether recent articles exist; do not call Claude.",
    )
    args = parser.parse_args()

    if args.check_new_articles:
        feeds, feeds_data, _, _ = fetch_digest_feed_data()
        has_new_articles = any(feed["articles"] for feed in feeds_data)
        logger.info(
            "RSS preflight: %s across %d feed(s)",
            "new articles found" if has_new_articles else "no new articles",
            len(feeds),
        )
        print(f"has_new_articles={'true' if has_new_articles else 'false'}")
        return 0

    gmail_address = _required_env("GMAIL_ADDRESS")
    app_password = _required_env("GMAIL_APP_PASSWORD")
    recipient = _required_env("RECIPIENT_EMAIL")

    model = os.environ.get("ANTHROPIC_MODEL", "").strip() or DEFAULT_MODEL
    prompt_cap_per_feed = _int_env("MAX_ITEMS_PER_FEED", DEFAULT_MAX_ITEMS_PER_FEED)
    profile_context = os.environ.get("PROFILE_CONTEXT", "").strip() or DEFAULT_PROFILE_CONTEXT
    feeds, feeds_data, since, max_age_days = fetch_digest_feed_data()
    all_articles = [article for feed in feeds_data for article in feed["articles"]]
    if not all_articles:
        # Keep this guard even though the workflow runs a separate preflight.
        logger.warning("No recent articles found in %d feed(s); nothing to send", len(feeds))
        return 0

    # Claude gets a capped subset per feed; the email lists everything found.
    prompt_articles = select_prompt_articles(feeds_data, prompt_cap_per_feed)

    try:
        client = build_client()
        digest_html = generate_digest_html(client, prompt_articles, model, profile_context)
    except Exception:  # noqa: BLE001 - surfaced as a failed Action run
        logger.exception("Claude digest generation failed")
        return 1

    since_label = f"since {since:%d %b %Y %H:%M UTC}" if since else f"last {max_age_days} days"
    listing_html = build_listing_html(feeds_data, since_label)
    email_html = f"{digest_html}\n<hr>\n{listing_html}"

    subject = f"Blog digest - {date.today().isoformat()} ({len(all_articles)} new articles)"
    try:
        send_email(gmail_address, app_password, recipient, subject, email_html)
    except (smtplib.SMTPException, OSError):
        logger.exception("Failed to send the digest email")
        return 1

    logger.info(
        "Digest sent to %s (%d articles listed, %d analyzed by Claude)",
        recipient,
        len(all_articles),
        len(prompt_articles),
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
