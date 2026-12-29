---
layout: post
title: Quarkus QE Test Framework
date: 2021-05-26
tags: [ Quarkus ]
---

Throughout my career, I've been passionate about frameworks. That started when I first encountered the Spring ecosystem, or perhaps when I was a .NET developer. Either way, I've always enjoyed well-designed APIs and established patterns for integrating components. That's why I was excited to join the [Quarkus](https://github.com/quarkusio/quarkus) project as a Quality Engineer.

My work on Quarkus focuses on ensuring the quality of its integrations and the framework. We already have many test suites covering:
- OpenShift deployments
- Baremetal testing
- Dev mode testing

However, one thing was missing: a single test suite that lets us write a test once, run it in any environment (OpenShift, Kubernetes, AWS, and others), and easily deploy multiple Quarkus applications as part of the same test case. This motivated me to propose the [Quarkus QE test framework](https://github.com/quarkus-qe/quarkus-test-framework).

I'm pleased to announce that [the first release](https://github.com/quarkus-qe/quarkus-test-framework/releases/tag/0.0.1) of the Quarkus QE test framework is available. The next release already has some exciting features in the works!

The main features are:
- Easily deploy multiple Quarkus applications and third-party components in a single test.
- Write a test once and run it anywhere (in the cloud, on bare metal, and more).
- Developer- and tester-friendly.
- Focus on Quarkus features, such as defining custom source classes and build-time or runtime properties.
- Isolate tests; for example, on OpenShift or Kubernetes, each test runs in an ephemeral namespace.

## Getting Started

To use Quarkus applications in your tests, first add the core dependency to `pom.xml`:

```xml
<dependency>
	<groupId>io.quarkus.qe</groupId>
	<artifactId>quarkus-test-core</artifactId>
</dependency>
```

Then write the first test case:

```java
@QuarkusScenario
public class PingPongResourceIT {

    @QuarkusApplication(classes = PingResource.class)
    static final RestService pingApp = new RestService();

    @QuarkusApplication(classes = PongResource.class)
    static final RestService pongApp = new RestService();

    // will include all the classes within the current module including the ping and pong resources
    @QuarkusApplication
    static final RestService pingPongApp = new RestService();

    @Test
    public void shouldPingWorks() {
        ping.given().get("/ping").then().statusCode(HttpStatus.SC_OK).body(is("ping"));
        ping.given().get("/pong").then().statusCode(HttpStatus.SC_NOT_FOUND);
    }

    @Test
    public void shouldPongWorks() {
        pong.given().get("/pong").then().statusCode(HttpStatus.SC_OK).body(is("pong"));
        pong.given().get("/ping").then().statusCode(HttpStatus.SC_NOT_FOUND);
    }

    @Test
    public void shouldPingPongWorks() {
        pingpong.given().get("/ping").then().statusCode(HttpStatus.SC_OK).body(is("ping"));
        pingpong.given().get("/pong").then().statusCode(HttpStatus.SC_OK).body(is("pong"));
    }
}
```

This test runs three Quarkus applications in a single test case.

Run the test suite with:

``` bash
mvn clean verify
```

We've written the test case once; now let's run it in different environments:

- Native

``` bash
mvn clean verify -Dnative
```

The framework builds all the Quarkus applications in native mode and runs them. Add a Maven profile as described in [the documentation](https://github.com/quarkus-qe/quarkus-test-framework#native).

- OpenShift

If our test case supports OpenShift scenarios, we need to declare this by extending the test case:

```java
@OpenShiftScenario
public class OpenShiftPingPongResourceIT extends PingPongResourceIT {
}
```

We can also choose a deployment strategy:
- `@OpenShiftScenario(deployment = OpenShiftDeploymentStrategy.Build)`: Uses a custom template to deploy the components to OpenShift.
- `@OpenShiftScenario(deployment = OpenShiftDeploymentStrategy.UsingContainerRegistry)`: Pushes the Quarkus application image to an intermediate container registry, which OpenShift then pulls from.
- `@OpenShiftScenario(deployment = OpenShiftDeploymentStrategy.UsingOpenShiftExtension)`: Uses the Quarkus OpenShift extension to deploy the application. This method does not support selecting custom classes.
- `@OpenShiftScenario(deployment = OpenShiftDeploymentStrategy.UsingOpenShiftExtensionAndDockerBuildStrategy)`: Uses the Quarkus OpenShift extension with the Docker build strategy. This method does not support selecting custom classes.

- Kubernetes

Kubernetes works similarly to OpenShift:

```java
@KubernetesScenario
public class KubernetesPingPongResourceIT extends PingPongResourceIT {
}
```

### Containers

What if tests need third-party components such as databases or message brokers? We could use [Testcontainers](https://www.testcontainers.org/), but those tests would not work as-is on OpenShift, Kubernetes, or other cloud infrastructure. The test framework provides an abstraction for this.

First, add the additional module:

```xml
<dependency>
	<groupId>io.quarkus.qe</groupId>
	<artifactId>quarkus-test-containers</artifactId>
</dependency>
```

Now we can deploy services with Docker:

```java
@QuarkusScenario
public class GreetingResourceIT {

    private static final String CUSTOM_PROPERTY = "my.property";

    @Container(image = "quay.io/bitnami/consul:1.9.3", expectedLog = "Synced node info", port = 8500)
    static final DefaultService consul = new DefaultService();

    @QuarkusApplication
    static final RestService app = new RestService();

    // ...
}
```

When running on bare metal, the framework uses Testcontainers internally. The container abstraction also lets the service run when the test suite is extended to OpenShift or Kubernetes.

### Architecture

This framework follows the **extension model**. We can extend its functionality by adding dependencies that provide additional features. For example, Quarkus applications run locally by default, but adding the OpenShift or Kubernetes modules lets us run the same test there by adding `@OpenShiftScenario` or `@KubernetesScenario`.

![Quarkus QE test framework components]({{ site.url }}{{ site.baseurl }}/images/quarkusqe_test_framework_components.png)

## Future

There is still a lot of work in progress. Planned enhancements include:

- Run tests in parallel (currently limited by Testcontainers and the `oc` CLI).
- Add AWS support.
- Support Source-to-Image deployments on OpenShift.
- Add tracing and measurements for test execution and service start/stop performance.
