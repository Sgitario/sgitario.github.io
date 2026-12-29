---
layout: post
title: Distributed Tracing in Microservices Architectures
date: 2019-10-09
tags: [ Design Patterns, Microservices, Jaeger ]
---

Observability lets us answer questions such as:

* Which services did the request pass through?
* What did each service do while processing the request?
* If the request was slow, where were the bottlenecks?
* If the request failed, where did the errors occur?
* How did the execution differ from normal system behavior (structurally or in performance)?
* What was on the request's critical path?
* Who should be paged?

Source: [the presentation](https://www.youtube.com/watch?v=EW9GjQNcyzI).
For distributed tracing, use [Jaeger](https://www.jaegertracing.io/docs/1.8/).
