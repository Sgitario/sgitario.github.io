---
layout: post
title: MicroProfile 4.0 Changes
date: 2021-04-13
tags: [ Java ]
---

MicroProfile 4.0 was released in December 2020 and announced [here](https://microprofile.io/2020/12/23/microprofile-4-0-is-now-available/).

Let's look at the most relevant changes between versions 3.0 and 4.0.

## Changes that affect all modules

- **Updated to use [Jakarta EE 8](https://jakarta.ee/release/8/) dependencies**

## MicroProfile Config 2.0

- **Added bulk extraction of properties into a POJO using `@ConfigProperties`**

We can now inject a group of properties with the same prefix into a POJO.

For example, having these properties:

``` properties
server.host = localhost
server.port=9080
server.endpoint=query
server.old.location=London
```

Then, we can map these properties onto a POJO class doing:

```java
@ConfigProperties(prefix="server")
@ApplicationScoped
public class Details {
    String host;
    int port;
    String endpoint;
    @ConfigProperty(name="old.location")
    String location;
}
```

- **Property expression enhancements**

Property resolution has been enhanced. For example, we can now write:

``` properties
server.url=http://${server.host}/endpoint
server.host=example.org
```

The `server.url` property then resolves to `http://example.org/endpoint`.

We can also use the following syntax for property expressions:

``` properties
server.url=http://${server.host:default.org}/endpoint # default properties
server.url=http://${host:${default-host}}/endpoint # nested properties
server.url=http://${server.host}/${path} # composed properties
server.url=\\${server.host} # no substitution: we would get "${server.host}"
```

> **Note:** This can be a breaking change. To disable the feature, set `mp.config.property.expressions.enabled` to `false`.

Finally, we can inject `ConfigValue` directly into our Java classes:

```java
@Dependent
public class MyBean {
    @Inject
    @ConfigProperty(name = "server.host")
    private ConfigValue configValue;

    // configValue.getName() -> server.host
    // configValue.getValue() -> example.org
    // configValue.getSourceName() -> where the value is coming from
    // configValue.getSourceOrdinal() -> the ordinal of the injected value (depends on the source)
    // configValue.getRawValue() -> No substitution: ${server.host}
}
```

- **Added configuration profiles (for example, dev, testing, and live)**

We can select the active MicroProfile configuration profile using the `mp.config.profile` property.
We can then use profile-specific properties:

``` properties
%dev.vehicle.name=car
%live.vehicle.name=train
%testing.vehicle.name=bike
vehicle.name=lorry
```

Or define them directly in property files:

``` plain
META-INF\microprofile-config.properties
META-INF\microprofile-config-dev.properties
META-INF\microprofile-config-prod.properties
META-INF\microprofile-config-testing.properties
```

- **Changes to the `ConfigSource` interface**

By implementing the `ConfigSource` interface, you can add a new source of configuration properties to your application.

For example, we can implement an in-memory configuration source that stores properties in a map:

```java
public class CustomConfigSource implements ConfigSource {

    private static final int ORDINAL = 999;

    Map<String, String> customProperties = new HashMap<>();

    @Override
    public Map<String, String> getProperties() {
        return customProperties;
    }

    @Override
    public int getOrdinal() {
        return ORDINAL;
    }

    @Override
    public String getValue(String propertyName) {
        return customProperties.get(propertyName);
    }

    @Override
    public String getName() {
        return "Custom Config Source";
    }
}
```

The implementation above will not compile with MicroProfile 4.x because `getProperties()` is now optional, while `getPropertyNames()` must be implemented:

```java
public class CustomConfigSource implements ConfigSource {

    private static final int ORDINAL = 999;

    Map<String, String> customProperties = new HashMap<>();

    @Override
    public Set<String> getPropertyNames() {
        return customProperties.keySet();
    }

    @Override
    public int getOrdinal() {
        return ORDINAL;
    }

    @Override
    public String getValue(String propertyName) {
        return customProperties.get(propertyName);
    }

    @Override
    public String getName() {
        return "Custom Config Source";
    }
}
```

- **Empty values are no longer valid**

Having this property:

``` plain
server.url=
```

This now throws a `NoSuchElementException`.

## MicroProfile Health 3.0

- **Default readiness statuses (UP/DOWN) for empty check responses**

Before MicroProfile 4.0, an empty response always had the status DOWN. We can now set the default status for empty responses:

``` properties
mp.health.default.readiness.empty.response=UP
```

- **The `@Health` annotation has been removed**

If you implemented a custom health check like this:

```java
@Health
@ApplicationScoped
public class GreetingHealthCheck implements HealthCheck {

    @Override
    public HealthCheckResponse call() {
        return HealthCheckResponse.builder().name("greeting").up().build();
    }
}
```

Change `@Health` to either `@Readiness` or `@Liveness`, depending on the purpose of the health check.

- **`HealthCheckResponse.state` has been renamed to `status`**

Before:

```java
@Produces
@Liveness
HealthCheck check() {
    return () -> HealthCheckResponse.named("heap-memory").state(getMemUsage() < 0.9).build();
}
```

After:

```java
@Produces
@Liveness
HealthCheck check() {
    return () -> HealthCheckResponse.named("heap-memory").status(getMemUsage() < 0.9).build();
}
```

## MicroProfile JWT Auth 1.2

- **Added a method to retrieve claims from `JsonWebToken`**

```java
JsonWebToken token = ...
long issuedAtTime = token.getClaim(Claims.iat);
Set<String> groups = token.getClaim(Claims.groups);
// ...
```

- **Added support for JWT cookies**

Previously, MicroProfile supported only the `Authorization` header for Bearer JWT tokens. We can now retrieve the token from cookies by setting:

```
mp.jwt.token.header=Cookie # where to find the token. Either `Authorization` or `Cookie`
mp.jwt.token.cookie=mycookiename # the cookie name where to get the JWT token. Default is `Bearer`.
```

## MicroProfile Metrics 3.0

- **Scopes: Base, Application, Vendor**

The following three sets of metrics (scopes) are exposed:
- `base`: Metrics that all MicroProfile vendors must provide, exposed under `/metrics/base`.
- `vendor`: Optional vendor-specific metrics, exposed under `/metrics/vendor`.
- `application`: Optional application-specific metrics, exposed under `/metrics/application`.

- **Timer now exposes total elapsed duration as a metric value**

Having this bean with the `@Timer` annotation:

```java
public class TimedMethodBean {

    @Timed(name = "timedMethod")
    public void timedMethod() {
        // do something
    }
}
```

Now, we can get the elapsed time this way:

```java
public class TimedMethodBeanLookupTest {

    private final static String TIMER_NAME = MetricRegistry.name(TimedMethodBean.class, "timedMethod");

    private static MetricID timerMID;

    @Inject
    private MetricRegistry registry;

    @Inject
    private TimedMethodBean bean;

    @Test
    @InSequence(2)
    public void getElapsedTime() {
        Timer timer = registry.getTimers().get(timerMID);

        // Call the timed method and assert it's been timed
        bean.timedMethod();

        // Make sure that the timer has been called
        assertNotNull(timer.getElapsedTime());
    }

```

- **Added a REST metric for unmapped endpoints**

This useful enhancement counts requests to unmapped REST endpoints. The metric `base_REST_request_unmappedException_total` records unmapped exceptions for each REST endpoint.

- **CDI producers annotated with `@Metric` no longer trigger metric registration**

Before, when having this producer:

```java
@Produces
@Metric(name = "hitPercentage")
@ApplicationScoped
protected Gauge<Double> createHitPercentage() {
    return // ...
}
```

The `hitPercentage` metric was registered automatically. Now we need to register it explicitly using `MetricRegistry`:

```java
@Inject
MeterRegistry registry;

@Inject
Gauge<Double> hitPercentageGauge;

// ...
registry.register("hitPercentage", hitPercentageGauge);
```

- **`MetricRegistry` changed from an abstract class to an interface.**
- **Changed `Timer.update(long duration, java.util.concurrent.TimeUnit)` to `Timer.update(java.time.Duration duration)`.**
- **Changes to the `MetadataBuilder` API.**

| Old Method | New Method | Accepts Null Values |
| -------- | ----------- | -------------------- |
| withOptionalDisplayName | withDisplayName | Yes |
| withOptionalDescription | withDescription | Yes |
| withOptionalType | withType | Yes | 
| withOptionalUnit | withUnit | Yes | 

- **Changes in the `Metadata` API**

The existing `getDescription()` and `getUnit()` methods now return `String` instead of `Optional<String>`.
New `description()` and `unit()` methods return `Optional<String>`.

## MicroProfile Rest Client 2.0

- **Added support for Server-Sent Events**

[Server-Sent Events](https://www.w3schools.com/html/html5_serversentevents.asp), part of the HTML5 specification, let a server push data asynchronously to a client over HTTP. They are now supported by MicroProfile Rest Client.

The MicroProfile Rest Client specification uses the [Reactive Streams APIs](http://www.reactive-streams.org/) to consume events:

```java
@RegisterRestClient
public interface EventsClient {
    @GET
    @Path("/events/sse")
    @Produces(MediaType.SERVER_SENT_EVENTS)
    Publisher<String> getEvents();
}
```

- **Added support for configuring HTTP proxy servers**

If a REST endpoint must be accessed through a proxy, we can configure MicroProfile Rest Client to use it through properties:

``` plain
com.sgitario.EventsClient/mp-rest/proxyAddress=myproxy.com:2000
```

Or configure it programmatically:

```java
EventsClient client = RestClientBuilder.newBuilder()
                                    .proxyAddress("myproxy.com", 2000)
                                    //...
                                    .build(EventsClient.class);
```

- **Added support for automatically following redirects**

If a REST endpoint has moved, it can return an HTTP 3xx status with the new location. We can configure the MicroProfile Rest Client to follow redirects automatically by setting this property:

``` plain
com.sgitario.EventsClient/mp-rest/followRedirects=true
```

Or configure it in Java:

```java
EventsClient client = RestClientBuilder.newBuilder()
                                    .followRedirects(true)
                                    //...
                                    .build(EventsClient.class);
```

## MicroProfile Fault Tolerance 3.0

- **Metric names and scopes changed**

There are two breaking changes: (1) MicroProfile Fault Tolerance metrics moved from the `application` scope to `base`; and (2) method names are now included in a `method` tag.

Old metric:
``` plain
application:ft.<name>.timeout.callsTimedOut.total
```

New metric:
``` plain
base:ft.timeout.calls.total{method="<name>", timedOut="true"}
```

- **Circuit breaker and bulkhead lifecycles are now singleton-scoped**

For example, even if we use:

```java
@ApplicationScoped // or @RequestScoped
public class MyService {

    @CircuitBreaker(requestVolumeThreshold=2, failureRatio=0.5)
    public void doSomething() {
        // ...
    }
}
```

The `MyService` bean uses the specified scope (Application, Request, or another scope), while the circuit breaker is a singleton.

## MicroProfile OpenAPI 2.0

- **Added the `@SchemaProperty` annotation**

Previously, we used the same `@Schema` annotation to define properties, for example:

```java
@Schema(name = "Car", description = "Car entity")
public class Car {
    @Schema(description = "The vendor")
    String vendor;
    Engine engine;
}

@Schema(name = "Engine", description = "Engine entity")
public class Engine {
    String type;
}
```

This generated the following OpenAPI definition:

```yaml
openapi: 3.0.3
info:
  title: Generated API
  version: "1.0"
paths:
components:
  schemas:
    Car:
      description: Car entity
      type: object
      properties:
        engine:
          $ref: '#/components/schemas/Engine'
        vendor:
          description: The vendor
          type: string
    Engine:
      description: Engine entity
      type: object
      properties:
        type:
          type: string
```

Now we can define this using the new `@SchemaProperty` annotation:

```java
@Schema(name = "Car", description = "Car entity", properties = {
        @SchemaProperty(name = "vendor", description = "The vendor"),
        @SchemaProperty(name = "engine", implementation = Engine.class)
})
public class Car {
    String vendor;
    Engine engine;
}
```

This can be useful with a complex class hierarchy.

- **Added the `@APIResponseSchema` annotation**

These annotations make it easier to add descriptions to requests and responses.

Previously, to define a list of objects in an operation, we had to:

```java
@GET
@Operation(summary = "Retrieve all Cars")
@APIResponse(responseCode = "200", content = @Content(schema = @Schema(type = SchemaType.ARRAY, implementation = Car.class)))
public Response getCars() {
    // ...
}
```

Now we can:

```java
@GET
@Operation(summary = "Retrieve all Cars")
@APIResponseSchema(responseCode = "200", value = Car[].class) // or @APIResponseSchema(Car[].class)
public Response getCars() {
    // ...
}
```

- **Added the `@RequestBodySchema` annotation**

We can now define the request body schema like this:

```java
@POST
@Operation(summary = "Add Car")
@Produces(MediaType.TEXT_PLAIN)
public void updateCar(@RequestBodySchema(Car.class) Car car) {
    // ...
}
```

- **Added the `mp.openapi.schema` MicroProfile Config property prefix**

What if we want to add a description to a type we cannot modify, such as `java.time.Instant`? We can do this using the `mp.openapi.schema` properties:

``` properties
mp.openapi.schema.java.time.Instant = { \
        "name": "EpochSeconds", \
        "type": "number", \
        "format": "int64", \
        "title": "Epoch Seconds", \
        "description": "Number of seconds from the epoch of 1970-01-01T00:00:00Z" \
    }
```

- **Many removals and updates to the OpenAPI API**

For the full list of breaking changes, see [the specification](https://download.eclipse.org/microprofile/microprofile-open-api-2.0/microprofile-openapi-spec-2.0.html#_incompatible_changes).

## MicroProfile OpenTracing 2.0

**API deletions:**

- `ScopeManager.active()`: No alternative is provided; keep a reference to the `Scope` when it is created.
- `ScopeManager.activate(Span, boolean)`: No alternative is provided; auto-finishing has been removed.
- `Scope.span()`: Use `ScopeManager.activeSpan()` or keep a reference to the `Span` after starting it.
- `SpanBuilder.startActive()`: Use `Tracer.activateSpan(Span)` instead.
- `Tracer.startManual()`: Use `Tracer.start()` instead.
- `AutoFinishScopeManager`: No alternative is provided; auto-finishing has been removed.
