---
layout: post
title: Introduction to Jester Benchmarks
date: 2022-04-01
tags: [ Java, Jester, JMH, Benchmark ]
---

The [Java Microbenchmark Harness (JMH)](https://github.com/openjdk/jmh) is a popular tool for writing Java benchmarks. It is maintained by [OpenJDK](https://openjdk.java.net/projects/code-tools/jmh/), and many guides explain how to write benchmarks for everything from throughput to memory usage. For example, a simple benchmark might look like this:

```java
int x = 1;
int y = 2;

@Benchmark
public int measure() {
    return (x + y);
}
```

This benchmark measures the sum of two integers.

But how can we use JMH to benchmark an entire application? Suppose we want to call our application through a REST endpoint:

```java
@Benchmark
public String measureRest() {
    // call http://host:port/path from my application
}
```

**Note:** Benchmarking through REST endpoints adds some latency because of the network layer.

To run this benchmark, we first need to start and stop the application around the benchmark so each run starts from a clean state and produces realistic results. How can we do this in Java while integrating with JMH? This is where [Jester](https://github.com/Sgitario/jester/) can help.

[Jester](https://github.com/Sgitario/jester/) is a JUnit 5 extension I've been working on. It evolves the [Quarkus QE Testing Framework](https://github.com/quarkus-qe/quarkus-test-framework) with more cloud-focused features and support beyond [Quarkus](https://quarkus.io/). For example, Jester lets us write test scenarios like this:

```java
@Jester
public class KeycloakGreetingResourceIT {
    private static final String CLIENT_ID = "test-application-client";
    private static final String CLIENT_SECRET = "test-application-client-secret";

    @Container(image = "quay.io/keycloak/keycloak:14.0.0", expectedLog = "Admin console listening", ports = 8080)
    static DefaultService keycloak = new DefaultService().withProperty("KEYCLOAK_IMPORT", "resource::/keycloak-realm.json");

    @Quarkus
    static RestService secured = new RestService().withProperty("quarkus.oidc.auth-server-url", this::getRealmUrl)
            withProperty("quarkus.oidc.client-id", CLIENT_ID)
            .withProperty("quarkus.oidc.credentials.secret", CLIENT_SECRET);

    @Test
    public void testSecuredEndpointWithInvalidToken() {
        secured.given().get("/hello").then().statusCode(HttpStatus.SC_UNAUTHORIZED);
    }

    // ...
}
```

**Note:** The example above is available [here](https://github.com/Sgitario/jester/blob/main/examples/quarkus-oidc/src/test/java/io/jester/examples/quarkus/oidc/KeycloakGreetingResourceIT.java).

This test starts a Keycloak container using the `quay.io/keycloak/keycloak` image and a Quarkus application whose source is in the current module. To run it locally with Maven, use `mvn verify -Dit.test=KeycloakGreetingResourceIT`. Jester can also run the container and Quarkus application in Kubernetes: annotate `KeycloakGreetingResourceIT` with `RunOnKubernetes` or pass `-Dts.scenario.target=kubernetes` to Maven. You must already be logged in to a Kubernetes cluster.

Jester currently supports local and Kubernetes deployments of Quarkus, Spring Boot, and container-based applications.

Now that we've introduced Jester, wouldn't it be useful to benchmark the services deployed as part of a test scenario? For example:

```java
@Jester
public class GreetingResourceIT {   

    @Quarkus
    static RestService app = new RestService();

    @Benchmark
    public Object measure() {
        return app.given().get("/hello");
    }
}
```

That's exactly what the [Jester benchmark extension](https://github.com/Sgitario/jester#jester-benchmarks) is for. After adding the dependency, implement the `EnableBenchmark` interface:

```java
@Jester
public class GreetingResourceIT implements EnableBenchmark {   

    @Quarkus
    static RestService app = new RestService();

    @Benchmark
    public Object measure() {
        return app.given().get("/hello");
    }
}
```

Then JMH features and annotations are available during scenario execution.

Benchmark results are saved to `target/benchmarks-results/GreetingResourceIT.json`. We can visualize them by uploading the file to a JMH visualizer such as [this one](https://jmh.morethan.io/).

## Runtime Application Benchmarks

In the previous section, we saw how to write JMH benchmarks and deploy services using Jester.

Now let's benchmark runtime frameworks such as Spring Boot and Quarkus by comparing equivalent applications written with each framework.

### The Ping Pong REST application

The simplest REST application has a GET endpoint that returns a string. Let's implement it with different runtime frameworks.

- **Quarkus:**

```java
import javax.ws.rs.GET;
import javax.ws.rs.Path;
import javax.ws.rs.Produces;
import javax.ws.rs.core.MediaType;

@Path("/ping")
public class PingResource {

    @GET
    @Produces(MediaType.TEXT_PLAIN)
    public String ping() {
        return "pong";
    }
}
```

Quarkus can use either [RESTEasy Classic](https://quarkus.io/guides/rest-json) or [RESTEasy Reactive](https://quarkus.io/guides/resteasy-reactive).
Find these implementations [here](https://github.com/Sgitario/frameworks-benchmarks/tree/main/rest-benchmark).

- **Spring Boot:**

For Spring, we need two classes: the controller and the application:

```java
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class GreetingApplication {

    public static void main(String[] args) {
        SpringApplication.run(GreetingApplication.class, args);
    }
}

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class GreetingResource {

    @GetMapping("/ping")
    public String pong() {
        return "pong";
    }
}
```

Find these implementations [here](https://github.com/Sgitario/frameworks-benchmarks/tree/main/rest-benchmark).

### The Throughput Benchmark

Let's measure the overall throughput (operations per second) of these applications: Quarkus with RESTEasy Classic, Quarkus with RESTEasy Reactive, and Spring Boot Web.

Jester also supports deploying services from other source locations, which is what we'll do here.
The application sources are [here](https://github.com/Sgitario/frameworks-benchmarks/tree/main/rest-benchmark), so let's write the benchmark:

```java
@Jester
public class ThroughputBenchmarks implements EnableBenchmark {

    @Quarkus(location = "../quarkus-resteasy-reactive")
    public static HttpService quarkusReactive = new HttpService();

    @Quarkus(location = "../quarkus-resteasy-classic")
    public static HttpService quarkusClassic = new HttpService();

    @Spring(location = "../spring-boot-web")
    public static HttpService springWeb = new HttpService();

    @Benchmark
    public String quarkusResteasyReactive() {
        return runBenchmark(quarkusReactive);
    }

    @Benchmark
    public String quarkusResteasyClassic() {
        return runBenchmark(quarkusClassic);
    }

    @Benchmark
    public String springWeb() {
        return runBenchmark(springWeb);
    }

    private String runBenchmark(HttpService service) {
        HttpResponse<String> response = service.getString("/ping");
        assertEquals("pong", response.body());
        return response.body();
    }
}
```

**Note:** The `HttpService` implementation uses the Java HTTP Client, which is better suited to performance testing than the RestAssured framework.

The benchmarks above run all three applications at the same time, which could compromise the measurements.
Fortunately, Jester supports disabling automatic service startup with `.setAutoStart(false)`. The services then remain stopped by default, and we can use JMH states to start and stop them around each benchmark with Jester's `ServiceState` implementation:

```java
@Quarkus(location = "../quarkus-resteasy-reactive")
public static HttpService quarkusReactive = new HttpService().setAutoStart(false);

public static class QuarkusResteasyReactiveState extends ServiceState<HttpService> {

    public QuarkusResteasyReactiveState() {
        super(quarkusReactive);
    }
}
```

`ServiceState` is a utility that prevents us from repeating the same code for every service:

```java
@State(Scope.Benchmark)
public class ServiceState<T extends Service> {

    private final T service;

    public ServiceState(T service) {
        this.service = service;
        if (service.isRunning()) {
            throw new IllegalStateException(
                    "Service is already running! You need to declare services using `.setAutoStart(false)`");
        }
    }

    public T getService() {
        return service;
    }

    @Setup(Level.Trial)
    public void doSetup() {
        service.start();
    }

    @TearDown(Level.Trial)
    public void doTearDown() {
        service.stop();
    }
}
```

Now we can inject these states into our benchmark; JMH handles the rest:

```java
@Benchmark
public String quarkusResteasyReactive(QuarkusResteasyReactiveState state) {
    return runBenchmark(state);
}
```

The final benchmark is available [here](https://github.com/Sgitario/frameworks-benchmarks/blob/main/rest-benchmark/benchmarks/src/test/java/io/sgitario/benchmarks/rest/ThroughputBenchmarks.java).

After running `mvn clean install`, the benchmark results are generated at `target/benchmarks-results/ThroughputBenchmarks.json`. If we visualize them with the JMH visualizer, we get a plot like this:

![benchmark results]({{ site.url }}{{ site.baseurl }}/images/quarkus-spring-rest-performance.png)

## Conclusions

The Jester benchmark extension aims to simplify benchmarking applications, which may be useful for other developers as well.

In the future, I'll add more useful applications and benchmarks to [this repository](https://github.com/Sgitario/frameworks-benchmarks).
