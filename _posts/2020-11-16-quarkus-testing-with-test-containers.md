---
layout: post
title: Quarkus Testing with Test Containers
date: 2020-11-16
tags: [ Quarkus ]
---

In my [previous post](https://sgitario.github.io/quarkus-test-framework/), I covered how to test several Quarkus applications using Quarkus's built-in tooling. This works well when testing a single module. For a multi-module project, an easier approach is to use [Testcontainers](https://www.testcontainers.org/) and [Docker](https://www.docker.com/). Let's see how.

## Context

Let's start with a multi-module project like this:

```bash
├── Parent
│   ├── Quarkus App 1
│   ├── Quarkus App 2
│   └── Integration Tests
```

The goal is to run Docker images during the integration-test phase so Testcontainers can start them.

## The Quarkus Container Image JIB extension

To configure Quarkus to build a Docker image while compiling each application module, we need the [Quarkus Container Image Jib](https://quarkus.io/guides/container-image) extension.

To enable the extension, add it to `pom.xml`:

```xml
<dependency>
    <groupId>io.quarkus</groupId>
    <artifactId>quarkus-container-image-jib</artifactId>
</dependency>
```

Then configure the Docker image attributes in `application.properties`:

``` properties
quarkus.container-image.build=true # This property will enable the extension to build the image into Docker
quarkus.container-image.group=my-group
quarkus.container-image.name=quarkus-app-one
```

## Set Up the Integration Tests

We're writing integration tests, so we need the Maven [Failsafe plugin](https://maven.apache.org/surefire/maven-failsafe-plugin/). First, ensure the Quarkus application modules are built by configuring the plugin dependencies in `pom.xml`:

```xml
<build>
    <plugins>
        <plugin>
            <groupId>org.apache.maven.plugins</groupId>
            <artifactId>maven-failsafe-plugin</artifactId>
            <dependencies>
                <!-- ensure modules were built, but not added in the 
                    classpath -->
                <dependency>
                    <groupId>org.sgitario.quarkus.examples</groupId>
                    <artifactId>my-app-one</artifactId>
                    <version>${project.version}</version>
                    <scope>runtime</scope>
                </dependency>
                <dependency>
                    <groupId>org.sgitario.quarkus.examples</groupId>
                    <artifactId>my-app-one</artifactId>
                    <version>${project.version}</version>
                    <scope>runtime</scope>
                </dependency>
            </dependencies>
            <executions>
                <execution>
                    <id>run-tests</id>
                    <phase>integration-test</phase>
                    <goals>
                        <goal>integration-test</goal>
                        <goal>verify</goal>
                    </goals>
                </execution>
            </executions>
            <configuration>
                <systemPropertyVariables>
                    <container.image.my-app-one>my-group/quarkus-app-one:${project.version}</container.image.my-app-one>
                    <container.image.my-app-two>my-group/quarkus-app-two:${project.version}</container.image.my-app-two>
                </systemPropertyVariables>
                <classesDirectory>${project.build.outputDirectory}</classesDirectory>
            </configuration>
        </plugin>
    </plugins>
  </build>
```

> This is not required for a multi-module project, but it is better to be safe.

Then add the Testcontainers dependencies:

```xml
<dependency>
    <groupId>org.testcontainers</groupId>
    <artifactId>junit-jupiter</artifactId>
    <version>5.7.0</version>
    <scope>test</scope>
</dependency>
```

Next, configure the complete deployment by writing a custom JUnit 5 extension:

```java
public class MyFullDeploymentExtension implements BeforeAllCallback, AfterAllCallback {

    public static final String MY_FIRST_APP_ALIAS = "firstApp";

    private Network network;
    private MyCustomServiceContainer myFirstService;
    private MyCustomServiceContainer mySecondService;

    @Override
    public void beforeAll(ExtensionContext context) throws Exception {
        network = Network.newNetwork();

        myFirstService = new MyCustomServiceContainer("one", 8081);
        myFirstService.withNetwork(network);
        myFirstService.withNetworkAliases(MY_FIRST_APP_ALIAS);
        myFirstService.start();

        mySecondService = new MyCustomServiceContainer("two", 8082);
        mySecondService.withNetwork(network);
        mySecondService.start();
    }

    @Override
    public void afterAll(ExtensionContext context) throws Exception {
        closeSilently(mySecondService);
        closeSilently(myFirstService);
    }

    public int getMyFirstServicePort() {
        return myFirstService.getMappedPort();
    }

    public int getMySecondServicePort() {
        return mySecondService.getMappedPort();
    }

    private static final void closeSilently(AutoCloseable object) {
        // ...
    }
}
```

We configure the services to run on the same network so they can communicate with each other. Do the same for third-party services such as databases or message brokers.

Here's the `MyCustomServiceContainer` class:

```java
public class MyCustomServiceContainer extends GenericContainer<BaseServiceContainer> {

    private static final Logger LOGGER = LoggerFactory.getLogger(BaseServiceContainer.class);

    private static final String IMAGE = "container.image.";

    private final int port;

    public MyCustomServiceContainer(String name, int port) {
        super(System.getProperty(IMAGE + name, getDefaultImageValue(name)));
        this.port = port;

        withLogConsumer(new Slf4jLogConsumer(LOGGER));
        waitingFor(Wait.forLogMessage(".*Listening on:.*", 1));
        withExposedPorts(port);
    }

    public int getMappedPort() {
        return getMappedPort(port);
    }

    private static final String getDefaultImageValue(String name) {
        // This is to IDE compability only.
        return String.format("my-group/quarkus-app-%s:1.0.0-SNAPSHOT", name);
    }
}
```

We can also override the default properties using environment variables.

## Let's Write The Test

Let's write a test to verify that each Quarkus application's health endpoint returns OK:

```java
@Testcontainers
public class HealthIT {

    private static final String HEALTH_PATH = "/health";

    @RegisterExtension
    static final MyFullDeploymentExtension deployment = new MyFullDeploymentExtension();

    @BeforeAll
    public static void beforeAll() {
        RestAssured.defaultParser = Parser.JSON;
    }

    @Test
    public void myFirstServiceHealthEndpointShouldBeOk() {
        givenMyFirstQuarkusAppEndpoint().get(HEALTH_PATH).then().statusCode(HttpStatus.SC_OK);
    }

    @Test
    public void mySecondServiceHealthEndpointShouldBeOk() {
        givenMySecondQuarkusAppEndpoint().get(HEALTH_PATH).then().statusCode(HttpStatus.SC_OK);
    }

    private RequestSpecification givenMyFirstQuarkusAppEndpoint() {
        return given().port(deployment.getMyFirstServicePort());
    }

    private RequestSpecification givenMySecondQuarkusAppEndpoint() {
        return given().contentType(ContentType.JSON).accept(ContentType.JSON).port(deployment.getMySecondServicePort());
    }
} 
```

That's all there is to it!
