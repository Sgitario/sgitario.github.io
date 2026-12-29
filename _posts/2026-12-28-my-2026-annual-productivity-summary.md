---
layout: post
title: My 2026 Annual Productivity Summary
date: 2026-12-28
tags: [ Productivity, AI, Running, Personal ]
---

It's that time of year again. Last December, I wrote [my first annual productivity summary](/my-2025-annual-productivity-summary/), which was a nice way to pause and reflect on what mattered most. Here's the 2026 edition, with the same three parts as last year: work, sport, and a little personal life.

# Professional Highlights

## Contributions and Team Impact

The big number: **2,750 contributions in 2026** (with a few days left in the year), mostly across projects in [Red Hat Insights](https://github.com/RedHatInsights) and [Quarkiverse](https://github.com/quarkiverse). My contribution count had declined over the previous few years—from 1,804 in 2023 to 1,457 in 2024 and 1,383 in 2025—so this year's total is **almost double last year's**, partly thanks to the new AI tools I'm using. :)

Some other numbers I like:

- **309 pull requests opened and 274 merged** in public repositories. That's an 89% merge rate, so my work was landing rather than waiting in review queues.
- **230 days with at least one contribution**, and my longest streak ever: 12 days in a row in December.
- **October was my busiest month, with 380 contributions**, thanks to a big push on service modernization.

What about the team? In `rhsm-subscriptions` (Subscriptions Watch), our main repository, I was the **#1 contributor among 51 people**, with 922 commits since the start of the year. That's nearly five times as many as the next human teammate. A fun detail: the #2 "contributor" was a CI bot, so I even beat the machines.

## Key Focus Areas

### 1. AI for Productivity Enhancement

Last year I wrote: *"Looking ahead to 2026, I want to deepen my AI integration by implementing more intelligent solutions, particularly custom MCP (Model Context Protocol) servers for our projects."* Well, that happened, and it is the main reason my contribution graph almost doubled. In 2026, AI stopped being an experiment for me and became just another part of my day.

The clearest example is this blog. I turned it into a small AI command center: a GitHub Actions job reads my RSS feeds, asks Claude for a summary of industry trends plus ideas for new posts, and emails it to me twice a week. On issues and pull requests, anyone can call an AI agent with a simple `@claude`, and the agent can edit files and open PRs on its own. There are no static API keys anywhere — authentication uses Workload Identity Federation. It is a small thing, but it proves the idea I wanted to test: assistants that live inside your real tools, not just chat windows.

I also joined a **Red Hat committee on agentic AI workflows** this year. We share what our teams are doing, so I get an early view of what works and what doesn't across the company. It keeps me honest about where all this is going.

My opinion from last year hasn't changed: **AI is great at executing, but not at inventing.** The best solutions still need a human with the creative idea; an agent just helps bring them to life faster. My advice to junior developers is the same: struggling with a problem is part of learning. If you never work through the problem yourself, you never learn the "why" behind the solution.

### 2. Harness Engineering

This is the thing I am most proud of this year.

I built `swatch-command`, an AI engineering harness for my whole team. Think of it as a command center we can open in Cursor or Claude Code to handle daily work: Jira tickets, cross-repository PR reviews, CI debugging, CVE triage, support investigations, and release notes. It currently has **52 skills**, seven roles, custom MCP servers (for stage/prod SQL queries, internal APIs, and CI debugging), guardrails, a threat model, and evaluations to check quality.

Why does this matter? Tasks that used to take hours now take minutes. And it's not just me—the whole team gets the same capabilities, and new people onboard faster because the harness understands our processes. That multiplier effect is worth much more than my own 2,750 contributions.

For next year, I'm already exploring more advanced and autonomous techniques. If 2026 was about giving the agent good tools, 2027 will be about giving it more freedom to use them.

### 3. Architectural Evolution

The event-driven architecture I described in 2025 is now the normal way our services communicate. This year, I focused on **logging and tracing**. I modernized how our services send logs and traces using sidecars: each service writes logs to a shared volume, and an OpenTelemetry Collector sidecar ships both logs and traces to Splunk. What I like most is that the solution is generic—the same pattern works for our Spring Boot and Quarkus services, giving every team consistent observability with little extra effort.

### 4. Technology Stack Modernization

This year, I wanted to understand where Java is heading, so I wrote two posts about it: [Java 16 to 21 New Features](/java-16-to-21-new-features/) and [Java 21 to 25 New Features](/java-21-to-25-new-features/). Writing them took me from "I've heard about virtual threads" to understanding the changes, and some of those features have already made their way into our services at work.

# Running and Athletic Achievements

As I said last year, running is my active meditation: some of my best technical ideas come to me during an easy run. This year, I also started swimming and cycling, so I'm now learning all three parts of triathlon. Here are my running and swimming totals for 2026:

![Total running distance in 2026]({{ site.url }}{{ site.baseurl }}/images/distancia_total_2026.png)

![Total swimming distance in 2026]({{ site.url }}{{ site.baseurl }}/images/distancia-total-natacion-2026.png)

## My First Triathlon

The big new thing this year: **I did my first triathlon**. Honestly, the result was a disaster—and I loved it.

The sea was rough, with plenty of waves, and during the swim I genuinely thought I might drown. I panicked, swallowed water, and at one point just wanted to get out. The team around me helped me calm down and keep going. Then something funny happened: during the run, even though I was exhausted, I ended up helping people who had been struggling just like me a few minutes earlier. The biggest lesson wasn't about technique or pace; it was about what you do when things go wrong and how much a team can lift you up. Yes, this applies to software teams too. :)

![My first triathlon in 2026]({{ site.url }}{{ site.baseurl }}/images/first-triatlon-2026.png)

This is where I almost drowned. The waves were no joke.

![Swimming in the rough sea during my first triathlon]({{ site.url }}{{ site.baseurl }}/images/triatlon2026-nadar.jpeg)

## The Sub-40 10K (Not Yet)

My other goal for the year was to run a 10K in under 40 minutes. **I failed.** I came close, but not close enough—I missed it by just seven seconds. It stings a little, but I'll keep trying. Some goals are good precisely because they take more than one year.

![My sub-40 attempt in a 10K race in 2026]({{ site.url }}{{ site.baseurl }}/images/carrera-sub40-2026.png)

## Plans for 2027

- **Build consistency in my swim training** so the next triathlons feel less like survival—and complete several of them.
- Run a **half marathon in January**.
- And the big one: run the **Barcelona Marathon in March**.

# Personal Milestones

## Almost Three Weeks in Malaysia

We traveled a lot this year. We spent almost three weeks in Malaysia, which has become my favorite place I've visited so far. It had everything: jungle, beautiful beaches, rich culture, and impressive cities. We saw orangutans, sharks, manta rays, turtles, and many monkeys—all in their natural habitats. It was an amazing trip.

![Wildlife and nature from our trip to Malaysia in 2026]({{ site.url }}{{ site.baseurl }}/images/malasia2026.jpeg)

We also visited many other places, including Florence and Pisa. In Pisa, I got what I think is a very original photo:

![My very original photo in Pisa]({{ site.url }}{{ site.baseurl }}/images/pisa2026.jpeg)

## Family Matters

![Family in Florence in 2026]({{ site.url }}{{ site.baseurl }}/images/florencia2026-compressed.jpg)

I'm so proud of my son Victor. He's getting better at triathlon and is a great swimmer and cyclist. This year, he also started trail running and completed some very long distances for a 10-year-old. Watching him take on these challenges makes me very happy.

![Victor celebrating a 2026 achievement]({{ site.url }}{{ site.baseurl }}/images/victor_gana_2026.jpeg)

And Albin, our dog, is still the same Albin we know and love:

![Albin in 2026]({{ site.url }}{{ site.baseurl }}/images/albin2026.jpeg)

One more very happy family moment: our family grew this year with the birth of my niece Lola. Welcome, Lola!

# Conclusion

Looking back, 2026 was a year of trying new things and learning as I went. At work, AI and the harness I built helped me do more and share those benefits with my team. Outside work, I started swimming and cycling, tried my first triathlon (and nearly got washed away), and learned how much people can help each other when things get tough.

There was also plenty of travel, time with family, and a new niece to welcome. I'm proud of what we all accomplished this year and excited for what's next: more swimming, more triathlons, a half marathon in January, and the Barcelona Marathon in March.

Thanks for reading, and here's to a great 2027!
