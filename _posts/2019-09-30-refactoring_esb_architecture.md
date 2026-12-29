---
layout: post
title: Refactoring an ESB based architecture
date: 2019-09-30
tags: [ Design Patterns ]
---

In [my previous post](https://sgitario.github.io/distributed_architectures/), I introduced several distributed architectures. I confess that I'm not a big fan of ESB-based architectures: in my view, they work well only for third-party integrations—and even that is generous. Let me explain why I dislike them.

Let's start by looking at the original architecture:

![ESB Architecture]({{ site.url }}{{ site.baseurl }}/images/esb_architecture_1.png)

Responsibilities:

- **Producers:** Send events or requests to the ESB layer through a queue or HTTP.
- **Enrichers:** Listen for messages on an inbound queue, process them using flow transformations, and send them to an outbound queue.
- **Gateway:** A service between a third party and the enrichers.

Not every ESB-based architecture works the same way, but, in summary, the ESB layer listens for messages, processes them, and sends the results to an output.

Before redesigning the architecture, we need to be clear about the problems we want to solve. This might sound obvious, but in practice we often feel the need to upgrade to the latest trendy solutions, frameworks, or versions just because they're new. So, what problems do we want to solve?

### Inefficient resources usage

In the architecture above, we would need at least N × Gateway instances, one Consumer, one Producer, and one ESB instance. The ESB instance has several disadvantages:

- Large applications

ESB applications integrate technologies such as HTTP, REST, JSON, and XML. However, this requires many embedded frameworks, which consume CPU and memory.

- Not very flexible for scaling up

Regardless of how we build applications in the ESB, we eventually need to deploy an entire ESB instance to scale up.

- Complex to logging and troubleshooting

Even with message tracker numbers or correlation IDs, following and monitoring messages can be tedious. In the end, we still need a logging infrastructure to support the ESB layer.

### Quality of service

It is difficult to handle a large load or service failures. What if we receive a sudden spike in requests or one of the gateways starts failing? The ESB layer does not provide built-in tools for handling or monitoring these scenarios, so we need to address them ourselves. We can use well-known distributed-system patterns such as the [circuit breaker](https://martinfowler.com/bliki/CircuitBreaker.html) or [bulkhead](https://docs.microsoft.com/es-es/azure/architecture/patterns/bulkhead) to fail fast. We'll discuss this more later.

We also need to consider how to prioritize requests from specific sources. Our solution should let us implement this behavior.

## Refactor 1: Replace ESB

The first refactor replaces each flow application with a single-purpose application, which we'll call an integrator service. As a good practice, each flow and service should do only one thing.

![ESB Refactor 1]({{ site.url }}{{ site.baseurl }}/images/esb_refactor_1.png)

What do we achieve with this refactor?

+ We can scale at the instance or flow level.
+ The instances are lightweight and consume less memory.

However, we're still far from our goal:

- Resource usage is still inefficient: we need at least N × Gateway instances, one Consumer, one Producer, and M × Integration Service instances.
- We still need a way to monitor the instances.
- We have not addressed quality of service.

## Refactor 2: Replace Gateways

What is a gateway? It is a service that routes a request to a third party. Why build one when several solutions already address this problem, such as [Zuul](https://github.com/Netflix/zuul), [Spring Cloud Gateway](https://spring.io/projects/spring-cloud-gateway), and [Amazon API Gateway](https://aws.amazon.com/es/api-gateway/)? For on-premises architectures, I would choose Zuul, a well-known solution that works well with Spring Boot. For AWS-based cloud architectures, I would choose Amazon API Gateway. One benefit is that an API Gateway request can trigger an AWS Lambda function; I'll revisit this in the appendix.

![ESB Refactor 2]({{ site.url }}{{ site.baseurl }}/images/esb_refactor_2.png)

+ A lighter architecture: one Zuul cluster, one Consumer, one Producer, and M × Integration Service instances.
+ We gain Zuul's built-in benefits. For example, we can define strategies and patterns with rules to prioritize requests.

## Refactor 3: Quality of Service

Let's separate concerns and use the strengths of both the services ecosystem and message-queue systems. In this section, we'll use RabbitMQ as our message broker and Spring Boot profiles for our instances:

![ESB Refactor 3]({{ site.url }}{{ site.baseurl }}/images/esb_refactor_3.png)

From the services-ecosystem perspective, this refactor redesigns our integrator services to be queue-agnostic and profile-based. Depending on the configuration, each service listens and writes to a queue in a specific virtual host.

Now we have instances that need different configurations. How do we manage them in production? We can use Kubernetes. It lets us change configuration with ConfigMaps and deploy instances on-premises. We can also configure the services and Kubernetes to use a logging cluster such as the Elastic Stack (for on-premises solutions).

From message queue systems:

* RabbitMQ virtual hosts let us deploy the same queue structure while customizing request priorities. We can dedicate a virtual host to a customer or to high-priority requests, then deploy integrator services to use that host.
* Apply strategies for handling large request volumes, such as routing messages to dead-letter queues when a condition is met.

## Conclusion

The main conclusion from this post is that the original architecture was trying to "reinvent the wheel" by reimplementing solutions already provided by well-designed tools and frameworks such as Kubernetes, RabbitMQ, Zuul, Elasticsearch, and Spring Cloud. The key is to clarify the problems we need to solve, understand our infrastructure's constraints, and make the best use of our technology stack.

## Appendix: Cloud Solution

I didn't want to finish this post without comparing an on-premises solution with a cloud solution. If we used the AWS stack, what might the architecture look like?

![ESB Cloud]({{ site.url }}{{ site.baseurl }}/images/esb_cloud.png)

I don't have extensive experience with cloud solutions, but I've used AWS services often and have been studying the available options. Let's review the final cloud diagram:

- The integrator services can be replaced by AWS Lambda functions, triggered by API Gateway or SQS.
- The producer would be our only 24/7 service. Depending on the solution, the consumer may be optional; if needed, it could run on an EC2 instance.
- We don't need Kubernetes or Zuul here because AWS provides APIs and a console for managing instances and configuration. We can centralize management and define our infrastructure in templates to deploy it across regions.
- We can use Amazon CloudWatch to view instance logs in one place.
