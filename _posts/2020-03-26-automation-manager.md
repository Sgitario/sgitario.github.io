---
layout: post
title: Red Hat Automation Manager
date: 2020-03-26
tags: [ jBPM ]
---

Red Hat's Automation Manager product has two versions:

- [Red Hat Process Automation Manager](https://developers.redhat.com/products/rhpam/overview) uses [jBPM](https://sgitario.github.io/jbpm-introduction/) and provides an administration site for managing processes.
- [Red Hat Decision Manager](https://www.redhat.com/en/technologies/jboss-middleware/decision-manager) uses [Drools](https://sgitario.github.io/drools-introduction/) and is intended for use in the middleware layer.

Without going into the differences between the versions, the architecture consists of:

![Architecture]({{ site.url }}{{ site.baseurl }}/images/redhat-automation-manager-architecture.png)

The main components are:

- **Business/Decision Manager:** A site for configuring users, projects, tasks, and more.
- **KIE Server:** The execution server where our processes run.
- **Smart Router:** Groups multiple KIE Servers.

The product can also be configured for:

- **Persistence:** Uses various databases, including MySQL, Oracle, and PostgreSQL.
- High Availability
- Message Broker
