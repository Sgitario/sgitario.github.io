#let ink = rgb("#1D2939")
#let muted = rgb("#667085")
#let accent = rgb("#087E8B")
#let rule = rgb("#D0D5DD")

#set page(
  paper: "a4",
  margin: (x: 15mm, top: 12mm, bottom: 13mm),
  footer: context [
    #set text(size: 7.5pt, fill: rgb("#98A2B3"))
    #grid(
      columns: (1fr, auto),
      [Jose Carvajal Hilario],
      [#counter(page).display()],
    )
  ],
)
#set text(font: "Source Sans Pro", size: 9pt, fill: ink, lang: "en")
#set par(leading: 0.78em, spacing: 0.58em)
#set list(indent: 1.2em, body-indent: 0.3em, spacing: 0.58em)

#let section(title) = [
  #v(0.65em)
  #text(size: 9.5pt, weight: "bold", fill: accent)[#upper(title)]
  #v(0.18em)
  #line(length: 100%, stroke: 0.5pt + rule)
  #v(0.28em)
]

#let experience(company, role, date, body) = block(
  above: 0.62em,
  breakable: false,
)[
  #grid(
    columns: (1fr, auto),
    [
      #text(size: 10pt, weight: "bold")[#company] \
      #text(size: 8.3pt, weight: "medium", fill: muted)[#role]
    ],
    align(right)[#text(size: 8pt, fill: muted)[#date]],
  )
  #body
]

#let project(title, body) = block(
  above: 0.58em,
  breakable: false,
)[
  #text(size: 9.5pt, weight: "bold")[#title] \
  #text(size: 8.7pt, fill: muted)[#body]
]

#let credential(title, detail) = block(
  above: 0.48em,
  breakable: false,
)[
  #text(size: 8.5pt, weight: "bold")[#title] \
  #text(size: 7.8pt, fill: muted)[#detail]
]

#grid(
  columns: (1fr, auto),
  gutter: 1em,
  [
    #text(size: 8pt, weight: "bold", fill: accent)[CURRICULUM VITAE]
    #v(0.25em)
    #text(size: 25pt, weight: "bold", fill: ink)[Jose Carvajal Hilario]
    #v(0.2em)
    #text(size: 11pt, weight: "semibold")[
      Senior Software Developer
      #text(fill: muted)[|]
      AI Engineer
    ]
  ],
  align(right)[
    #text(size: 8pt, fill: muted)[Barcelona, Spain] \
    #link("tel:+34685190709")[+34 685 19 78 09] \
    #link("mailto:josecarvajalhilario@gmail.com")[josecarvajalhilario\@gmail.com] \
    #link("https://www.linkedin.com/in/jose-carvajal-hilario/")[linkedin.com/in/jose-carvajal-hilario] \
    #link("https://sgitario.github.io/")[sgitario.github.io]
  ],
)
#v(0.45em)
#line(length: 100%, stroke: 1.5pt + accent)

#section("Profile")
Software engineer with 20 years of experience building cloud-native platforms,
open-source frameworks, and developer tools. Focused on practical AI engineering:
agent harnesses, MCP integrations, safety guardrails, evaluations, and workflow
automation. Combines architecture and hands-on Java development with a track
record of delivering reusable solutions across teams.

#section("Core Expertise")
AI engineering & agentic workflows #text(fill: muted)[·]
Model Context Protocol (MCP) #text(fill: muted)[·]
Java #text(fill: muted)[·]
Quarkus #text(fill: muted)[·]
Spring Boot #text(fill: muted)[·]
Kubernetes #text(fill: muted)[·]
OpenShift #text(fill: muted)[·]
Cloud architecture #text(fill: muted)[·]
Distributed systems #text(fill: muted)[·]
Observability (Sumo Logic, Splunk, Datadog) #text(fill: muted)[·]
Test automation #text(fill: muted)[·]
C++

#section("Experience")
#experience(
  "Red Hat",
  "Senior Software Developer · Full-time",
  "Barcelona · Jan 2020–Present",
)[
  #list(
    [Expert in Quarkus and Spring Boot; contributor to Quarkus extensions such as Unleash and Helm; founded the Quarkus QE Test Framework, a JUnit framework for local, OpenShift, and Kubernetes environments.],
    [Expert in cloud solutions and observability platforms including Sumo Logic, Splunk, and Datadog, among others; worked across Red Hat Business Automation and Quarkus.],
    [Joined a Red Hat committee focused on agentic AI workflows.],
  )
]

#experience(
  "Wefox",
  "Senior Java Developer · Full-time",
  "Barcelona · Oct–Dec 2019",
)[
  #text(size: 7.8pt, fill: muted)[Java · Spring Boot · Microservices]
]

#experience(
  "Piksel Inc",
  "Lead Developer · Full-time",
  "Málaga · Jan 2014–Oct 2019",
)[
  #list(
    [Waffle: Led a proof of concept for customizable video-transcoding workflows designed to scale vertically and horizontally.],
    [American telecom customer: Built behavior-driven website tests with the automation team.],
    [Piksel Mosaic: Developed an Android app for video and social-news discovery, with recommendations based on user likes; was the sole Android developer.],
    [American media customers: Led work on a premiere-localization workflow site for a 15-person, multi-location team and served as remote technical lead, owning client requirements, architecture, code quality, and releases.],
  )
  #text(size: 7.8pt, fill: muted)[Java · Spring Boot · Hibernate · Event-driven systems · Camel · Akka · MongoDB · JBehave · Selenium · Android · Guice · Spring · Oracle · Mule · AWS · Kubernetes · Splunk · Flink]
]

#experience(
  "Toptal Community",
  "CTO · Part-time",
  "2017–2018",
)[
  #list(
    [Led and recruited the development team.],
    [Introduced an agile process across stakeholders.]
  )
]
#experience(
  "Baeldung",
  "Technical Writer · Internship",
  "2017–2018",
)[
  Learned professional technical writing and published articles for a large developer audience on Java, Spring, Hibernate, Mockito, and testing.
]
#experience(
  "Ericsson",
  "Senior Software Developer",
  "Málaga · Apr 2012–Jan 2014",
)[
  #list(
    [Trace Processing Server: Designed and developed a high-performance server to process traces often larger than 4 GB and report results.],
    [EDOS-DP: Analyzed, designed, and developed services supporting Ericsson's service portfolio.]
  )
  #text(size: 7.8pt, fill: muted)[Java · C++ · C · MySQL · Spring WS · Spring DI · Spring Integration · PostgreSQL · GWT]
]
#experience(
  "Altran",
  "Senior Software Developer",
  "Barcelona · Apr 2011–Apr 2012",
)[
  #list(
    [Instrument simulator: Designed and developed a simulator, contributing to software architecture in a small team; intended as a standard tool for Roche instruments.],
    [Workflow Designer: Built a Workflow Foundation designer for authoring workflows and sending them to applications for execution on real instruments.]
  )
  #text(size: 7.8pt, fill: muted)[.NET · Silverlight · WPF · Workflow Foundation · REST]
]
#experience(
  "iSoft Sanidad",
  "Senior Software Developer",
  "Málaga · Apr 2007–Apr 2011",
)[
  #list(
    [R&D: Built reusable Windows services for peer-to-peer communication over TCP using HL7 and DICOM; upgraded a mobile storage-management application with a new interface.],
    [Healthcare web applications: Promoted and built a reusable JSF component suite for a doctors' patient-management site developed by a 10-person team.],
    [Delivered a Silverlight primary-care application with teams in Málaga and India, and an ASP.NET MVC 2 site for online prescriptions and assistance in the UK market.],
    [Dutch-team proof of concept: Sole technical contributor through requirements and development; its success led to a funded project team of up to 40 people.]
  )
  #text(size: 7.8pt, fill: muted)[C\# · Visual Basic · .NET · HL7 · DICOM · JSF · jQuery · JBoss · Silverlight · WCF · ASP.NET MVC]
]
#experience(
  "University of Malaga",
  "Researcher · Languages and Computer Science Department",
  "Málaga · Aug 2006–Apr 2007",
)[
  Researched genetic-algorithm approaches for discovering composite materials with strength requirements from different directions; this work formed the thesis for the Computer Systems Engineering qualification.
  #text(size: 7.8pt, fill: muted)[Borland C++]
]

#section("Selected AI Engineering Work")
#project(
  "Swatch Command Center",
  [Built a team-wide AI engineering harness for Jira work, cross-repository pull-request reviews, CI debugging, CVE triage, support investigations, and release notes. It includes 52 skills, seven roles, and custom MCP servers for stage/prod SQL queries, internal APIs, and CI debugging, with guardrails, a threat model, and quality evaluations. It has brought some routine tasks from hours down to minutes.],
)
#project(
  "Gabi MCP Servers",
  [Developed custom MCP servers for Gabi, bringing project-specific tools into AI-assisted workflows.],
)
#project(
  "Blog AI Command Center",
  [Built a Claude-powered GitHub Actions workflow for twice-weekly RSS trend summaries and blog ideas, plus an #raw("@claude") issues-and-pull-requests agent that can edit files and open PRs. Authentication uses Workload Identity Federation instead of static API keys.],
)

#grid(
  columns: (1fr, 1fr),
  gutter: 1.2em,
  [
    #section("Education")
    #credential("Computer Engineering", [University of Malaga · 2007–2011])
    #text(size: 7.8pt, fill: muted)[Final-year project: Built a multi-system web application using Node.js on the server and HTML5, jQuery, and Knockout.js on the client; received an outstanding score. #link("https://www.youtube.com/watch?v=-nWD2t5eCkQ")[Demo].]
    #credential("Computer Systems Engineering", [University of Malaga · 2003–2006])
    #text(size: 7.8pt, fill: muted)[Final-year thesis: Explored genetic-algorithm approaches for identifying composite materials with multidirectional strength requirements; implemented in Borland C++.]
    #credential("Master in Computer Science · Erasmus", [University of Luxembourg · 2008–2009])
    #text(size: 7.8pt, fill: muted)[Coursework: Web Programming, Non-Cooperative Information Routing, Parallel Grid Computing, Intelligent Systems, Artificial Intelligence, and Project Management.]
  ],
  [
    #section("Certifications")
    #credential("Red Hat Certified Enterprise Application Developer", [EX183 · 2021])
    #credential("Java SE 8 Programmer I", [Oracle · 2013])
  ],
)

#section("Selected Achievements & Projects")
#list(
  [Annual GitHub contributions: 1,804 (2023), 1,457 (2024), 1,383 (2025), and 2,750 in 2026 as of Dec 28.],
  [2026 public delivery: 274 of 309 pull requests merged (about 89%) across 230 contribution days.],
  [Ranked \#1 contributor to the team's Subscriptions Watch repository, with 922 commits among 51 contributors in 2026.],
  [IBC 2014 Best of Show Award for Piksel Mosaic.],
  [Consumer Android application with more than 31,000 installs.],
  [Quarkus Hackathon (2020): created a Quarkus extension for Web3j; #link("https://github.com/Sgitario/lottery-web3j-quarkus")[source].],
  [Created the setup-container-registry GitHub Action to set up a Docker Registry with one action.],
)

#section("Languages")
Spanish #text(fill: muted)[(native)] #text(fill: muted)[·]
English #text(fill: muted)[(B2 speaking/listening; C1 reading/writing)]
