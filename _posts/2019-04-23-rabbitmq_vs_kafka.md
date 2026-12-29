---
layout: post
title: RabbitMQ vs Apache Kafka
date: 2019-04-23
tags: [ RabbitMQ, Kafka ]
---

[RabbitMQ](https://www.rabbitmq.com/) uses queue data structures (FIFO). Messages are transient, and queues are optimized for efficient writes and reads at either end of the sequence.

[Apache Kafka](https://kafka.apache.org/) uses a log data structure in which each message is identified by a sequence number. The log is append-only and ordered, and the data is persistent.

# RabbitMQ

Let's summarize the main concepts:
- Publishers send messages to exchanges.
- Exchanges route messages to queues or other exchanges.
- Consumers read messages from queues.

![RabbitMQ Concepts]({{ site.url }}{{ site.baseurl }}/images/RabbitMQ_concepts_1.png)

RabbitMQ uses virtual hosts to support multi-tenant architectures and isolate configuration.

## Routing: How Exchanges route messages to Queues
- **Fanout exchange:** Sends each message to every bound queue. Each consumer receives every message, and we can scale out by adding consumers.
- **Direct exchange:** Uses the message's *Routing Key* to route it to a queue.
- **Topic exchange:** Uses the *Routing Key* as a pattern to route messages to queues. For example, it can route messages with a key such as `booking.*` to Queue A.
- **Header exchange:** Routes messages based on their headers.
- **Random exchange:** Sends a message to a randomly selected exchange. It works like a load balancer but cannot guarantee message order.
- **Consistent hashing exchange:** Partitions messages across queues using a hash of the *Routing Key*, a header, or another message property.
- **Sharding plugin:** Distributes messages across queues on multiple hosts using a hash of the *Routing Key*.

### Automatic Routing when Queue Limit reached
We can configure queue limits such as maximum length, size, or time to live (TTL). When a limit is reached, messages can be routed to a dead-letter exchange to avoid losing them.

## Queues Types

- Ephemeral: 
**Auto-delete queues and exchanges:** Automatically deleted when the last consumer unsubscribes.
**Queue expiration:** Sets a time limit for a queue's lifetime.
**Exclusive queues:** Private queues.

- **Lazy queues:** Memory-optimized queues.

- **Priority queues:** Messages are no longer processed in FIFO order. Publishers set message priorities, which can make queue limits tricky.

# Apache Kafka

Kafka runs as a cluster of nodes, with data organized into topics and partitions replicated across multiple nodes.

![RabbitMQ Concepts]({{ site.url }}{{ site.baseurl }}/images/kafka_concepts_1.png)

The main concepts:
- **Producers:** Append messages to the end of a topic.
- **Message:** Uniquely identified by a *record key*.
- **Topic:** A collection of partitions.
- **Partition:** A log that is replicated across nodes.
- **Consumer group:** A group of consumers that collectively reads from a topic's partitions.
- **Consumers:** Track their position in each partition they read from; this is called the *consumer offset*.

Data is automatically removed from partitions according to a retention policy based on time or partition size.

## Event Sourcing

Periodically, Kafka removes older versions of messages (by *record key*) and keeps only the latest version.

This allows Apache Kafka to serve as an event store and a single source of truth at the center of an architecture.

## Avro Schema Registry

What if a message's format changes—for example, if a message that had one field now has two? Apache Kafka uses the [Apache Avro](https://avro.apache.org/docs/1.8.1/spec.html) Schema Registry to manage schema evolution safely and maintain backward compatibility.

# Conclusion

The main difference is that Apache Kafka is designed for scalable event streaming and can be used as an event store, while RabbitMQ is designed to route messages.

We can build an architecture with either Kafka or RabbitMQ, but we should choose based on the problem we're solving. For example, when using RabbitMQ, we need to consider message ordering and queue load. If we process messages to ship a product much faster than messages to cancel a purchase, we might ship the product even after the purchase is canceled. With Kafka, we need to think carefully about which topics to use.

What about message priority? RabbitMQ supports priority queues, but they are not recommended in this scenario. Instead, we can use a separate virtual host to handle priority messages and route them there. With Kafka, we can create separate topics for priority messages.

If our problem requires reading old messages, we should use Kafka unless we plan to add persistent storage to RabbitMQ, which would be like reinventing the wheel.

Finally, let's summarize the problems that each one tries to solve:

## RabbitMQ
- AMQP connector
- Easily Evolvable Topologies
- Transient Messages
- Flexible Message Routing

## Apache Kafka
- Data Replication
- Event Store
- Simple Scaling
- Message History
- Persistent Messages

[Presentation by Jack Vanlightly](https://www.youtube.com/watch?v=sjDnqrnnYNM)
