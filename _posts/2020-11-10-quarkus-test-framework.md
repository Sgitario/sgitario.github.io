---
layout: post
title: Quarkus Test Framework
date: 2020-11-10
tags: [ Quarkus ]
---

[Quarkus](https://quarkus.io/) is a popular Java framework aiming to become a reference for cloud-native applications. One of its competitors is [Spring Boot](https://spring.io/projects/spring-boot). To attract users, Quarkus needs an excellent and enjoyable developer experience. This post covers how developers can test Quarkus applications.

The Quarkus documentation provides two useful guides:

- [Getting Started with Testing](https://quarkus.io/guides/getting-started-testing)
- [Test Coverage](https://quarkus.io/guides/tests-with-coverage) using [JaCoCo](https://www.eclemma.org/jacoco/).

The following table summarizes Quarkus's testing features:

| Feature | Description |
| ------- | --------------------------- | ------- | ----- | ---------------------------- | ---------- |
| [Use random port in Tests](https://quarkus.io/guides/getting-started-testing#controlling-the-test-port) | Via the `quarkus.http.test-port` property |
| [Inject Resources in Tests](https://quarkus.io/guides/getting-started-testing#injecting-a-uri) | Using the `@TestHTTPResource` annotation |
| [Inject Beans in Tests](https://quarkus.io/guides/getting-started-testing#injection-into-tests) | Using the `@Inject` annotation |
| [Support Transactions](https://quarkus.io/guides/getting-started-testing#applying-interceptors-to-tests) | |
| [Support Test Profiles](https://quarkus.io/guides/getting-started-testing#testing_different_profiles) | |
| [Support of Native testing](https://quarkus.io/guides/getting-started-testing#native-executable-testing) | Using the `@NativeImageTest` annotation |
| [Integration with RestAssured](https://quarkus.io/guides/getting-started-testing#restassured) | |
| [Integration with Mockito](https://quarkus.io/guides/getting-started-testing#mock-support) | We can provide our mocks using `QuarkusMock` or spy beans using `InjectSpy` |
| [Integration with Testcontainers](https://quarkus.io/guides/getting-started-testing#quarkus-test-resource) | Using `QuarkusTestResourceLifecycleManager` interface |

Now that we've reviewed the built-in Quarkus testing features, let's cover some more advanced scenarios.

For more advanced features, the Quarkus QE team has released a new test framework that can:

| Feature |
| ------- |
| Deploy multiple Quarkus applications |
| Update build-time and runtime properties during a test |
| Start and stop Quarkus applications and third-party containers |
| Deploy test scenarios to OpenShift and Kubernetes without changes |
| Verify application logs and metrics |
| Produce test execution traces and metrics |

And much more! Learn more about this framework on [GitHub](https://github.com/quarkus-qe/quarkus-test-framework) and in [my blog post](https://sgitario.github.io/quarkus-qe-test-framework/).

## Getting Started

- Add the Quarkus JUnit 5 extension to `pom.xml`:

```xml
<dependency>
    <groupId>io.quarkus</groupId>
    <artifactId>quarkus-junit5</artifactId>
    <scope>test</scope>
</dependency>
```

- Configure logging in the Maven Surefire plugin:

```xml
<plugin>
    <artifactId>maven-surefire-plugin</artifactId>
    <version>${surefire-plugin.version}</version>
    <configuration>
       <systemPropertyVariables>
          <java.util.logging.manager>org.jboss.logmanager.LogManager</java.util.logging.manager>
       </systemPropertyVariables>
    </configuration>
</plugin>
```

Now we're ready to write services and tests. See [this example](https://quarkus.io/guides/getting-started-testing#recap-of-http-based-testing-in-jvm-mode) for reference.

## How to Test Several Quarkus Applications at Once

The goal is to run several Quarkus applications using [JUnit 5 extensions](https://junit.org/junit5/docs/current/user-guide/#extensions), like this:

```java
public class MyTest {

    @RegisterExtension
    static final Extension firstQuarkusApp = // ...

    @RegisterExtension
    static final Extension secondQuarkusApp = // ...

    @Test
    public void test() {
        // ...
    }
}
``` 

Or:

```java
@ExtendWith({ FirstAppExtension.class, SecondAppExtension.class })
public class MyTest {

    @Test
    public void test() {
        // ...
    }
}
``` 

First, let's recap: the `quarkus-junit5` dependency provides functionality for testing a single Quarkus application:

```java
@QuarkusTest
public class GreetingResourceTest {

    @Test
    public void testHelloEndpoint() {
        given()
          .when().get("/hello")
          .then()
             .statusCode(200)
             .body(is("hello"));
    }
}
```

The `hello` endpoint must be in the project's source folder. We can also test the application with different profiles:

```java
public class MockGreetingProfile implements QuarkusTestProfile {

    @Override
    public Map<String, String> getConfigOverrides() { 
        return Collections.singletonMap("quarkus.resteasy.path","/api");
    }

    // ...
}
```

```java
@QuarkusTest
@TestProfile(MockGreetingProfile.class)
public class GreetingResourceTest {

    @Test
    public void testHelloEndpoint() {
        given()
          .when().get("/api/hello")
          .then()
             .statusCode(200)
             .body(is("hello"));
    }
}
```

What if we need several Quarkus applications running independently? Quarkus has built-in support for this through [ShrinkWrap](https://developer.jboss.org/docs/DOC-14138). Here's how to use it:

First, add an internal Quarkus testing dependency:

```xml
<dependency>
    <groupId>io.quarkus</groupId>
    <artifactId>quarkus-junit5-internal</artifactId>
    <scope>test</scope>
</dependency>
```

This dependency is intended for Quarkus extension developers. However, it can also be useful when testing a custom extension or running two independent Quarkus applications.

Now, we have available these Quarkus extensions: 

| Extension | Can Be Used for Quarkus Apps | Reload | Debug | Can Deploy Multiple Applications | Documented |
| --------- | ----------------------------- | ------ | ----- | ----------------------------- | ---------- |
| [QuarkusUnitTest](https://quarkus.io/guides/writing-extensions#testing-extensions) | No | No | Yes | Yes | Yes |
| [QuarkusDevModeTest](https://quarkus.io/guides/writing-extensions#testing-hot-reload) | Yes | Hot reload (modify methods) | Yes | No | Yes |
| QuarkusProdModeTest | Yes | Restart (start/stop methods) | No | Yes | No |

`QuarkusUnitTest` is focused on Quarkus extension development, so we'll skip it because our goal is to test several Quarkus applications at once.

`QuarkusDevModeTest` implements the [TestInstanceFactory](https://junit.org/junit5/docs/5.3.0/api/org/junit/jupiter/api/extension/TestInstanceFactory.html) interface. JUnit 5 does not support multiple extensions implementing this interface in the same test, so we'll skip this extension too.

That leaves the `QuarkusProdModeTest` extension as an option. Let's use it to build a ping-pong example.

### Ping Pong Example

We'll build two Quarkus applications:
- A Pong application with a REST endpoint that returns "pong":

```java
@Path("/pong")
public class PongResource {

    @GET
    @Produces(MediaType.TEXT_PLAIN)
    public String getPong() {
        return "pong";
    }
}
```

Configure it with `pong.properties`:

``` properties
# Quarkus
quarkus.http.port=8082
```

- A Ping application with a REST endpoint that returns "ping" followed by the Pong application's response, producing "ping pong":

```java
@Path("/ping")
public class PingResource {

    @Inject
    @RestClient
    PongClient pongClient;

    @GET
    @Produces(MediaType.TEXT_PLAIN)
    public String getPing(@Context HttpHeaders headers) {
        return "ping " + pongClient.getPong();
    }
}
```

```java
@RegisterRestClient
public interface PongClient {
    @GET
    @Path("/pong")
    @Produces(MediaType.TEXT_PLAIN)
    String getPong();

}
```

Configure it with `ping.properties`:

``` properties
# Quarkus
quarkus.http.port=8081

# RestClient
io.quarkus.qe.ping.PongClient/mp-rest/url=http://localhost:8082 
io.quarkus.qe.ping.PongClient/mp-rest/scope=javax.inject.Singleton 
```

Here's the test that runs both applications independently:

```java
public class PingPongResourceTest {

    private static final int PING_PORT = 8081;
    private static final int PORT_PORT = 8082;

    @RegisterExtension
    static final QuarkusProdModeTest pongApp = new QuarkusProdModeTest()
            .setArchiveProducer(() -> ShrinkWrap.create(JavaArchive.class)
                    .addClasses(PongResource.class))
            .setRun(true)
            .setRuntimeProperties(PropertiesUtils.toMap("pong.properties"));

    @RegisterExtension
    static final QuarkusProdModeTest pingApp = new QuarkusProdModeTest()
            .setArchiveProducer(() -> ShrinkWrap.create(JavaArchive.class)
                    .addClasses(PingResource.class, PongClient.class))
            .setRun(true)
            .setRuntimeProperties(PropertiesUtils.toMap("ping.properties"));

    @Test
    public void testPong() {
        given()
                .when().port(PORT_PORT).get("/pong")
                .then().statusCode(HttpStatus.SC_OK)
                .body(is("pong"));
    }

    @Test
    public void testPingPong() {
        given()
                .when().port(PING_PORT).get("/ping")
                .then().statusCode(HttpStatus.SC_OK)
                .body(is("ping pong"));
    }
}
```

Both applications should start as expected:

``` plain
 ____  __  _____   ___  __ ____  ______ 
 --/ __ \/ / / / _ | / _ \/ //_/ / / / __/ 
 -/ /_/ / /_/ / __ |/ , _/ ,< / /_/ /\ \   
--\___\_\____/_/ |_/_/|_/_/|_|\____/___/   
10:52:30 INFO  traceId=, parentId=, spanId=, sampled= [io.quarkus] (main) Quarkus 1.9.2.Final on JVM started in 1.954s. Listening on: http://0.0.0.0:8081
10:52:30 INFO  traceId=, parentId=, spanId=, sampled= [io.quarkus] (main) Profile prod activated. 
10:52:30 INFO  traceId=, parentId=, spanId=, sampled= [io.quarkus] (main) Installed features: [cdi, rest-client, resteasy]
__  ____  __  _____   ___  __ ____  ______ 
 --/ __ \/ / / / _ | / _ \/ //_/ / / / __/ 
 -/ /_/ / /_/ / __ |/ , _/ ,< / /_/ /\ \   
--\___\_\____/_/ |_/_/|_/_/|_|\____/___/   
10:52:36 INFO  traceId=, parentId=, spanId=, sampled= [io.quarkus] (main) Quarkus 1.9.2.Final on JVM started in 1.664s. Listening on: http://0.0.0.0:8082
10:52:36 INFO  traceId=, parentId=, spanId=, sampled= [io.quarkus] (main) Profile prod activated. 
10:52:36 INFO  traceId=, parentId=, spanId=, sampled= [io.quarkus] (main) Installed features: [cdi, rest-client, resteasy]
```

We used `setRuntimeProperties` because of an issue with the `QuarkusProdModeTest` extension (see the conclusion). Another limitation is that we cannot debug the endpoints directly in the IDE; we need to attach to the process manually.

## Conclusions

- Quarkus uses [JBoss Logging](https://docs.jboss.org/hibernate/orm/4.3/topical/html/logging/Logging.html). We need to define the logging manager in the Surefire or Failsafe plugins to see the logs:

```xml
<plugin>
    <artifactId>maven-surefire-plugin</artifactId>
    <version>${surefire-plugin.version}</version>
    <configuration>
       <systemPropertyVariables>
          <java.util.logging.manager>org.jboss.logmanager.LogManager</java.util.logging.manager>
          <maven.home>${maven.home}</maven.home>
       </systemPropertyVariables>
    </configuration>
</plugin>
```

- The Quarkus `DevModeTest` JUnit extension implements the `TestInstanceFactory` interface.
- The Quarkus `ProdModeTest` JUnit extension is not documented.
- The Quarkus `ProdModeTest` JUnit extension ignores `application.properties`:

Using QuarkusDevModeTest, we can do this:

```java
@RegisterExtension
static final QuarkusDevModeTest config = new QuarkusDevModeTest()
        .setArchiveProducer(() -> ShrinkWrap.create(JavaArchive.class)
            .addClasses(PongResource.class)
            .addAsResource("pong.properties", "application.properties"));

@Test
public void testPong() {
    given()
    .when().port(PongApplicationExtension.PORT).get("/pong")
    .then().statusCode(HttpStatus.SC_OK)
    .body(is("pong"));
}
```

This example works fine, but using QuarkusProdModeTest, it's not working:

```java
@RegisterExtension
static final QuarkusProdModeTest config = new QuarkusProdModeTest()
        .setArchiveProducer(() -> ShrinkWrap.create(JavaArchive.class)
            .addClasses(PongResource.class)
            .addAsResource("pong.properties", "application.properties"))
        .setRun(true);

@Test
public void testPong() {
    given()
    .when().port(PongApplicationExtension.PORT).get("/pong")
    .then().statusCode(HttpStatus.SC_OK)
    .body(is("pong"));
}
```

This fails because `pong.properties` is ignored. The `.withConfigurationResource("pong.properties")` option is ignored as well. The only workaround I found is:

```java
@RegisterExtension
static final QuarkusDevModeTest config = new QuarkusDevModeTest()
        .setArchiveProducer(() -> ShrinkWrap.create(JavaArchive.class)
            .addClasses(PongResource.class))
        .setRun(true)
        .setRuntimeProperties(PropertiesUtils.toMap("ping.properties"));

@Test
public void testPong() {
    given()
    .when().port(PongApplicationExtension.PORT).get("/pong")
    .then().statusCode(HttpStatus.SC_OK)
    .body(is("pong"));
}
```

- Source code is available [here](https://github.com/Sgitario/quarkus-examples/tree/main/quarkus-opentracing).
