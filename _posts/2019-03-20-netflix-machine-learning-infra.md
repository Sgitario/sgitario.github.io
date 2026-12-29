---
layout: post
title: The Netflix Machine Learning Infrastructure
date: 2019-03-20
tags: [ Netflix, Machine Learning ]
---

When building machine-learning models for different domains, data scientists usually face two questions:
- How can I deploy my model and see the results?
- Will my model affect the rest of the system?

These questions are mainly about infrastructure and collaboration, which require DevOps support. We can think of two roles:

1. **Data scientist:** Write a model for a given problem, then deploy it and inspect the results.
2. **DevOps engineer:** Run multiple models independently in a cluster and build a data warehouse to store and trigger results.

We'll briefly introduce the Netflix machine-learning infrastructure, where [Metaflow](https://blog.metaflow.fr/) provides an interface between data scientists and DevOps.

# A Machine Learning Stack

- Data Warehouse: Cluster Infrastructure and Distributed Storage
- Compute Resources: Cluster Resources Management
- Job Scheduler: Model Execution Management
- Versioning: Model Versioning
- Collaboration Tools: Model Repository
- Model Deployment
- ML Libraries

## Data Scientist viewpoint

A data scientist focuses on writing models with an **ML Library** and deploying them with a **Model Deployment** tool.

## DevOps viewpoint

A DevOps engineer manages multiple **versioned** models with a **Job Scheduler** running on **Compute Resources** backed by a cluster and a **Data Warehouse**.

# The Netflix Machine Learning Stack

- Data Warehouse: [Spark](https://spark.apache.org/) + [S3](https://aws.amazon.com/es/s3/)
- Compute Resources: [Titus](https://netflix.github.io/titus/) (alternative: [Kubernetes](https://kubernetes.io/))
- Job Scheduler: [Meson](https://medium.com/netflix-techblog/meson-workflow-orchestration-for-netflix-recommendations-fc932625c1d9) (alternative: [Airflow](https://airflow.apache.org/))
- Versioning: [Metaflow](https://blog.metaflow.fr/)
- Collaboration Tools: [Nteract](https://nteract.io/)
- Model Deployment: [Metaflow](https://blog.metaflow.fr/)
- ML Libraries: [R](https://cran.r-project.org/) or Python

## Titus

Titus is a container management platform that natively works with AWS. It manages a large number of AWS EC2 instances for service workloads. From [the Titus documentation](https://netflix.github.io/titus/overview/):

"Titus is a framework on top of [Apache Mesos](http://mesos.apache.org/), a cluster-management system that brokers available resources across a fleet of machines. Titus consists of a replicated, leader-elected scheduler called Titus Master, which handles the placement of containers onto a large pool of EC2 virtual machines called Titus Agents, which manage each container's life cycle. Zookeeper manages leader election, and Cassandra persists the master's data. The Titus architecture is shown below."

![Titus Architecture]({{ site.url }}{{ site.baseurl }}/images/titus-arch.png)

## Meson

[Meson](https://medium.com/netflix-techblog/meson-workflow-orchestration-for-netflix-recommendations-fc932625c1d9) is a workflow management tool to provide task isolation with Titus (and then [Apache Mesos](http://mesos.apache.org/)) and job scheduling:

![Meson Architecture]({{ site.url }}{{ site.baseurl }}/images/meson_arch.png)

## NTeract

Why do we need a new tool if we already have Git as a source repository? Nteract is more than a source repository: data scientists also need to collaborate in real time while working on shared models or notebooks. Nteract is a desktop application that supports simultaneous editing by multiple users. I hadn't used it before, and I think it's really cool.

## Metaflow

Metaflow lets data scientists work with the layers described above in one place. It supports Python and [R](https://cran.r-project.org/).

Let's look at the following example from [this presentation](https://www.youtube.com/watch?v=XV5VGddmP24):
```python
from metaflow import FlowSpec, step

class MyFlow(FlowSpec):

    @step
    def start(self):
        self.x = 0
        self.next(self.a, self.b)

    @step
    def a(self):
        self.x += 2
        self.next(self.join)

    @step
    def b(self):
        self.x += 3
        self.next(self.join)

    @step
    def join(self, inputs):
        self.out = max(i.x for i in inputs)
        self.next(self.end)

MyFlow()
```

Run it like this:
```bash
> python myscript.py run
```

Here are some of its features:

- **Resume from a step:** Each step has a persistent state.

Fields such as **self.x** are persisted after each method annotated with **@step**. Therefore, we can resume a model from a specific step:
```bash
> python myscript.py resume B
```

This is helpful when troubleshooting.

- **Scalability:** We can use Titus annotations on each step.

Each method annotated with **@step** is scheduled independently by the **Job Scheduler**. We can also declare [Titus](https://netflix.github.io/titus/) compute resources with the **@titus** annotation:
```python
// ...

    @titus(cpu=16, gpu=1)
    @step
    def a(self):
        self.x += 2
        self.next(self.join)

    @titus(memory=20000)
    @step
    def b(self):
        self.x += 3
        self.next(self.join)

// ...
```

- **Load data from S3 using Table**

The goal is to load and analyze large datasets. How can we do that efficiently with Metaflow?
```python
from metaflow import Table
// ...
    @titus(memory=20000, network=20000)
    @step
    def load(self):
        df = Table('my_s3_user', 'a_table')
        self.next(self.end)

// ...
```

- **Versioning with namespaces**

```bash
# Access coworker 1's runs
namespace('user:user1')
run = Flow('MyFlow').latest_run
print(run.id)
print(run.tags) 

# Access coworker 2's runs
namespace('user:user2')
run = Flow('MyFlow').latest_run
print(run.id)
print(run.tags) 

# Access everyone's runs
namespace(None)
run = Flow('MyFlow').latest_run
print(run.id)
```
- **Deploy with a simple [Meson](https://medium.com/netflix-techblog/meson-workflow-orchestration-for-netflix-recommendations-fc932625c1d9) create command**

```bash
python myscript.py meson create
```

- **View model metrics in notebooks and through Metaflow hosting**

Data scientists can expose job results through endpoints:
```python
from metaflow import WebServiceSpec
from metaflow import endpoint

class MyWebService(WebServiceSpec):

    @endpoint
    def show_data(self, request_dict):
        result = self.artifacts.flow.x
        return { 'x': result }
```

```bash
curl http://host/show_data
{"x": 3}
```

# Conclusions

This article is based on an [InfoQ presentation](https://www.youtube.com/watch?v=XV5VGddmP24) by [Ville Tuulos](https://twitter.com/vtuulos) from Netflix.
