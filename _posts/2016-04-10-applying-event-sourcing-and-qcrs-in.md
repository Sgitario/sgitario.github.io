---
layout: post
title: Applying Event Sourcing and CQRS in a legacy project
date: 2016-04-10
tags: [ Design Patterns ]
---
I was assigned to a legacy project that combined a management system with a reporting tool. The high-level architecture looked like this:

![Legacy Architecture]({{ site.url }}{{ site.baseurl }}/images/qcrs_legacy_architecture.png)

A Mule ESB listens for events raised by third-party services. Each event passes through queues that enrich it with data from gateway services. Finally, the events are sent to the application service. Both application and gateway services use a layered architecture with application, service, and data-access tiers.

This architecture may look familiar to many of you. Let's look at its drawbacks:
1. **Slow UI:** Users request reports from the application service (read operations), while it is also processing event-driven writes.
2. **Concurrency:** The application service must handle concurrent events from the ESB.
3. **Auditing:** The application service must manually audit changes to every entity in the database.
4. **Traceability:** We cannot reconstruct the sequence of changes after an event because we do not have proper snapshots or data history.
5. **Scalability:** We must scale the entire application service, the gateway services, or all the applications within the Mule ESB.

# How do Event Sourcing and CQRS help here?

This architecture separates the components that perform read and write operations, addressing points 1 and 2. It also works directly with events rather than entities. In other words, the events themselves are stored in the database in chronological order, which helps with points 3 and 4. Because the components are more granular, they are easier to scale, addressing point 5.

However, this approach also has some disadvantages:

## What about eventual consistency?

Eventual consistency means that changes may not appear in the UI immediately when the application service receives an update. There will always be some delay, so we need to agree on this with stakeholders first.

## What about validation?

Events are our source of truth, but data conflicts and constraint violations can still occur.

# First Step: ESB replacement
Why use a Mule ESB instance to orchestrate incoming events? Unless you have a compelling reason, replace it with consumer services and orchestrate the logic with RabbitMQ. This approach is:

* **Easier to deploy and scale:** Add another consumer to a queue.
* **Greater application granularity:** If a consumer or producer is failing, we can detect it more easily.
* **Technology-agnostic:** We can choose the framework best suited to each consumer or producer.

With RabbitMQ, we can still provide high availability and fault tolerance.

![New Architecture]({{ site.url }}{{ site.baseurl }}/images/qcrs_events.png)

# Second Step: Event Sourcing
Refactoring the ESB layer into consumer services addresses the earlier drawbacks, but the database remains a bottleneck: the application service still handles both read and write operations. Let's introduce event-store tables:

![Event Store]({{ site.url }}{{ site.baseurl }}/images/qcrs_event_store.png)

The event store can reside in one or more database instances. It stores events only, so the application and consumer services append events instead of updating entities. For example, the Attributes Event Store might contain:

* Event 1: Entity X has a `distributionStatus` attribute with the value “Pending.”

When the application service learns that entity X is ready for distribution, it appends a new event to the Attributes Event Store:

* Event 2: Entity X has a `distributionStatus` attribute with the value “Ready.”
* Event 1: Entity X has a `distributionStatus` attribute with the value “Pending.”

This gives us data history and the ability to replay events and trace changes.

It is important to use optimistic locking when appending to the event store. One solution is to add a `version` column and verify that the version we read at the start of the transaction still matches the current version before adding a new event. More information is available [here](https://docs.jboss.org/hibernate/orm/4.0/devguide/en-US/html/ch05.html).

# Final Step: CQRS (Command Query Responsibility Segregation)
The application service is also used for reporting. With an event store, read operations would need to process all the events for an entity, which would likely increase latency. We need to split the application service into two components: query components for reads and command components for writes.

Command components process incoming commands and append the corresponding events to the event store. Query components read from the read model, a user-friendly projection of the event store. For example, if the event store contains ten events describing different attributes of an entity, the read model could represent them as a single row or as a table with foreign keys. An event handler updates the read model based on events in the event store.

![Final Architecture]({{ site.url }}{{ site.baseurl }}/images/qcrs_final_architecture.png)

There are many ways to implement the event handler. You can also configure how often it refreshes or invalidates data in the read model; that refresh interval contributes to the system's eventual consistency.
