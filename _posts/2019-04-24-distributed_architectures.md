---
layout: post
title: Distributed Architectures
date: 2019-04-24
tags: [ Design Patterns, Kafka ]
---

When choosing a distributed architecture, we need to consider several factors, including:
- Scalability: How can we scale the system?
- Message volume: How many requests do we need to handle?
- Message Priorities
- Eventual Consistency: do we need my response just now and quick? Does it exist?

Let's see some approaches.

# Case #1: Three-Layer Architecture

Presentation layer: Angular / React / plain JavaScript
Service layer: Spring Boot / Micronaut / Node.js
Data layer: Oracle DB / Cassandra

![Three-Layer Architecture]({{ site.url }}{{ site.baseurl }}/images/distributed_case_1_three_layer.png)

This is the classic, general-purpose approach, and it is still valid today.

To scale up, we can deploy more instances in the presentation and service layers and put a load balancer, such as Nginx or ELB, in front of them.
The data layer is more complex because it requires replication patterns for resilience.

## Requirements

- Stateless business layer
- Framework flexibility
- Load Balancer
- Low eventual consistency, depending on the resilience patterns used in the data layer.

## Disadvantages

- High latency
- Single purpose: Only to handle user requests.

# Case #2: Sharding

This extends Case #1 by adding shards or partitions across different networks.

![Sharding]({{ site.url }}{{ site.baseurl }}/images/distributed_case_2_sharding.png)

This architecture is often chosen when deploying across regions. It routes messages so we can scale instances by service or region.

## Requirements

- Same as Case #1
- Network team to deal with management of a more complex network
- Configuration server to manage configuration, naming and sync like Zookeeper

## Disadvantages

- Same as Case #1
- More complex architecture
- Difficulty on monitoring all the shards

# Case #3: Eventing

Producers: Send events to the event processor.
Event processor: Kafka or an ESB.
Consumers: Listen for events from the event processor.

![CQRS]({{ site.url }}{{ site.baseurl }}/images/distributed_case_3_cqrs.png)

Use this when the solution can tolerate eventual consistency and needs to handle user requests, data enrichment, or analytics.

This architecture is useful when a system serves several purposes, such as handling user requests, integrations, and analytics.

But wait—Kafka or an ESB? They serve different purposes. Let's discuss their advantages and disadvantages, and when to use each as an event processor.

## Kafka as Event Processor

Kafka can be used to store events, making it a good fit for Command Query Responsibility Segregation (CQRS) architectures.

Kafka is persistent, so we can use it as the primary event log and maintain a database projection for low-latency reads in the service layer.

### Requirements

- Immutable Data: Events. Advantages: rollback in history and rewind. 
- Event Rewind
- Messages rollback
- Troubleshooting
- Eventual Consistency
- High scalability

### Disadvantages

- No global ordering (Kafka guarantees ordering only within a partition, so we need to choose partition keys carefully.)

## ESB as Event Processor

I'm not a big fan of ESBs such as Mule. Smaller services can often provide the same functionality more simply and quickly.

ESBs can be useful as an integration layer across third-party systems and gateways, making them a good fit for data-enrichment applications.

### Requirements

- Flexibility to add many kinds of integration, such as HTTP to AMQP or REST JSON to XML.

### Disadvantages

- Hard to scale up concrete integrations
- Scalability: depending on the service we finally use though
- Might need a messaging broker like RabbitMQ 

# Conclusion

Regardless of the architecture, distributed systems still need solutions for logging, service discovery, and fault tolerance. We can address these challenges with established patterns such as circuit breakers and event buses.
