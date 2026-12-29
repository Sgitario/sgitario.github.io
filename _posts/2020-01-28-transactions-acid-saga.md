---
layout: post
title: Transactions - ACID vs SAGA
date: 2020-01-28
tags: [ Design Patterns ]
---

## ACID (Atomicity, Consistency, Isolation, Durability)

Consensus:
- Two-phase commit protocol (2PC)

Check whether all dependent services can complete the transaction.
If they are all prepared, commit the transaction in every service.
Otherwise, abort it and cancel the work in all dependent services.

The problem is that resources remain locked while services wait for the two-phase commit. If something fails (for example, the user doesn't pay), it can take time to release those resources.

- 3PC
- Paxos
- Raft

## SAGA

Saga addresses this issue by executing transactions independently in each service. If a later service cannot process its transaction, the earlier services must cancel or compensate their transactions.

The trade-off is that the transaction remains in an inconsistent state until the last service completes or all earlier transactions are compensated.

Mapping from ACID:

- Atomicity -> Basically Available
- Consistency -> Soft state
- Isolation -> Eventual consistency
- Durability

One Java implementation of Saga transactions is [MicroProfile LRA](https://github.com/eclipse/microprofile-lra).
