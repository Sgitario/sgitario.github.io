---
layout: post
title: My 2026 Annual Productivity Summary
date: 2026-12-28
tags: [ Productivity, AI, Running, Personal ]
---

It's that time of the year again. Last December I wrote [my first annual productivity summary](/my-2025-annual-productivity-summary/), and it was a nice way to stop and look at what really mattered. So here is the 2026 version, with the same three parts as last year: my work, my sport, and a bit of my personal life.

# Professional Highlights

## Contributions and Team Impact

The big number: **2,750 contributions in 2026** (with a few days left in the year), mostly across projects in [Red Hat Insights](https://github.com/RedHatInsights) and [Quarkiverse](https://github.com/quarkiverse). The numbers of the last few years were going down little by little — 1,804 in 2023, 1,457 in 2024, 1,383 in 2025 — **almost the double of last year** which is expected taking into account the new AI tools I'm using :)

Some other numbers I like:

- **309 pull requests opened and 274 merged** in public repos. That is an ~89% merge rate, so my work was landing, not waiting in review queues
- **230 days with at least one contribution**, and my longest streak ever: 12 days in a row in December
- **October was my busiest month with 380 contributions**, thanks to a big push on our service modernization

What about the team? In `rhsm-subscriptions` (Subscriptions Watch), our team's main repo, I was the **#1 contributor out of 51 people**, with 922 commits since the start of the year. That is almost 5 times more than the next human teammate. And a fun detail: the #2 "contributor" was a CI bot, so I even beat the machines. 

## Key Focus Areas

### 1. AI for Productivity Enhancement

Last year I wrote: *"Looking ahead to 2026, I want to deepen my AI integration by implementing more intelligent solutions, particularly custom MCP (Model Context Protocol) servers for our projects."* Well, that happened, and it is the main reason my contribution graph almost doubled. In 2026, AI stopped being an experiment for me and became just another part of my day.

The clearest example is this blog. I turned it into a small AI command center: a GitHub Actions job reads my RSS feeds, asks Claude for a summary of industry trends plus ideas for new posts, and emails it to me twice a week. On issues and pull requests, anyone can call an AI agent with a simple `@claude`, and the agent can edit files and open PRs on its own. There are no static API keys anywhere — authentication uses Workload Identity Federation. It is a small thing, but it proves the idea I wanted to test: assistants that live inside your real tools, not just chat windows.

I also joined a **Red Hat committee about agentic AI workflows** this year. We share what our teams are doing, so I get to see early what works and what does not, at company level. It keeps me honest about where all this is going.

My opinion from last year has not changed: **AI is great at executing, but not at inventing.** The best solution still needs a human with the creative idea; the agent just makes it happen faster. And my advice for junior developers is the same: the struggle is the learning. If you never fight the problem yourself, you never learn the "why" behind the solution.

### 2. Harness Engineering

This is the thing I am most proud of this year.

I built `swatch-command`, an AI engineering harness for my whole team. Think of it as a command center that any of us can open in Cursor or Claude Code to do the daily work: Jira tickets, PR reviews across repos, CI debugging, CVE triage, support investigations, release notes. The numbers today: **52 skills**, 7 roles, custom MCP servers (stage/prod SQL queries, our internal APIs, CI debugging), plus guardrails and a threat model so the agent knows exactly what it can and cannot do, and evals to check the quality.

Why does this matter? Because tasks that used to eat hours of my day now take minutes. And it is not only me — the whole team gets the same superpowers, and new people onboard faster because the harness knows our processes. That multiplication effect is worth much more than my own 2,750 contributions.

For next year, I am already playing with more advanced and more autonomous techniques. If 2026 was about giving the agent good tools, 2027 will be about giving it more freedom to use them.

### 3. Architectural Evolution

The event-driven work I described in 2025 is now the normal way our services talk to each other. This year was about **logging and tracing**. I modernized how our services send logs and traces, using sidecars: each service writes its logs to a shared volume, and an OpenTelemetry collector sidecar ships both logs and traces to Splunk. The part I like most is that the solution is generic — the exact same pattern works for our Spring Boot services and our Quarkus services, so every team gets consistent observability almost for free. 

### 4. Technology Stack Modernization

This year I wanted to really understand where Java is going, so I wrote two posts about it: [Java 16 to 21 New Features](/java-16-to-21-new-features/) and [Java 21 to 25 New Features](/java-21-to-25-new-features/). Writing them took me from "I have heard about virtual threads" to actually understanding the changes, and some of those features went straight into our services at work.

# Running and Athletic Achievements

As I said last year, running is my active meditation: some of my best technical ideas show up during an easy run. This year I started swimming and cycling too, so now I am learning all three parts of triathlon. Here are my running and swimming totals for 2026:

![Total running distance in 2026]({{ site.url }}{{ site.baseurl }}/images/distancia_total_2026.png)

![Total swimming distance in 2026]({{ site.url }}{{ site.baseurl }}/images/distancia-total-natacion-2026.png)

## My First Triathlon

The big new thing of the year: **I did my first triathlon**. And the results were, honestly, a disaster. And I loved it.

The sea was rough that day, with a lot of waves, and in the swimming part I really thought I was going to drown. I panicked, I swallowed water, and at some point I just wanted to get out. The team around me helped me to calm down and keep going. And then something funny happened: in the running part, exhausted as I was, I ended up helping other people who were struggling like me a few minutes before. The learning was huge. Not about technique or pace — about what you do when things go wrong, and how much a team can lift you up. Yes, this applies to software teams too. :)

![My first triathlon in 2026]({{ site.url }}{{ site.baseurl }}/images/first-triatlon-2026.png)

This is the part where I almost drowned. The waves were no joke.

![Swimming in the rough sea during my first triathlon]({{ site.url }}{{ site.baseurl }}/images/triatlon2026-nadar.jpeg)

## The Sub-40 10K (Not Yet)

My other goal for the year was to go under 40 minutes in a 10K race. **I failed.** I got close, but not close enough - by only 7 seconds :(. It stings a little, but I will keep trying. Some goals are good exactly because they take more than one year.

![My sub-40 attempt in a 10K race in 2026]({{ site.url }}{{ site.baseurl }}/images/carrera-sub40-2026.png)

## Plans for 2027

- **Consolidate my swimming training**, so the next triathlons do not feel like a survival exercise, and do several of them
- A **half marathon in January**
- And the big one: the **Barcelona Marathon in March**

# Personal Milestones

## Almost Three Weeks in Malaysia

We kept traveling a lot this year. We spent almost three weeks in Malaysia, and it has become my favorite place I have visited so far. It had everything: jungle, paradise beaches, rich culture, and impressive cities. We saw orangutans, sharks, manta rays, turtles, and so many monkeys — all in their natural habitat. It was an amazing trip.

![Wildlife and nature from our trip to Malaysia in 2026]({{ site.url }}{{ site.baseurl }}/images/malasia2026.jpeg)

We also visited many other places, including Florence and Pisa. In Pisa, I got what I think is a very original photo:

![My very original photo in Pisa]({{ site.url }}{{ site.baseurl }}/images/pisa2026.jpeg)

## Family Matters

![Family in Florence in 2026]({{ site.url }}{{ site.baseurl }}/images/florencia2026-compressed.jpg)

I am so proud of my son Victor. He keeps getting better at triathlon - he is a great swimmer and cyclist. This year he also started trail running and finished some really long distances for a 10-year-old. Watching him take on these challenges makes me very happy.

![Victor celebrating a 2026 achievement]({{ site.url }}{{ site.baseurl }}/images/victor_gana_2026.jpeg)

And Albin, our dog, is still the same Albin we know and love:

![Albin in 2026]({{ site.url }}{{ site.baseurl }}/images/albin2026.jpeg)

One more very happy family moment: our family grew this year with the birth of my niece Lola. Welcome, Lola!

# Conclusion

Looking back, 2026 was a year of trying new things and learning as I went. At work, AI and the harness I built helped me do more and share that help with my team. Outside work, I started swimming and cycling, tried my first triathlon (and nearly got washed away), and learned how much people can help each other when things get tough.

There was also lots of travel, time with my family, and a new niece to welcome. I am proud of what we all did this year, and excited for what comes next: more swimming, more triathlons, a half marathon in January, and the Barcelona Marathon in March.

Thanks for reading, and here is to a great 2027!
