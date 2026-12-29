---
layout: post
title: Using Exponential Backoff Retry strategy in Quarkus
date: 2024-05-03
tags: [ Java, Quarkus ]
---

An important part of implementing a microservice architecture is choosing resilience strategies. How should a service behave after a failure? Common patterns include circuit breakers, fallbacks, timeouts, and retries. In this post, we'll focus on the Exponential Backoff Retry pattern in Quarkus.

# Introduction

What is the Exponential Backoff Retry pattern? A basic retry strategy attempts an operation again after a fixed delay when an exception occurs. For example, we might retry a service call up to three times, waiting one second between attempts. But what if the service is unstable, can handle only a few requests, or needs time to start? Exponential backoff increases the delay between attempts up to a maximum. For example, with seven attempts, a backoff factor of two, an initial delay of three seconds, and a maximum delay of 30 seconds:

1. Attempt after 3 seconds (the initial delay).
2. Attempt after 6 seconds (2 × 3 seconds).
3. Attempt after 12 seconds.
4. Attempt after 24 seconds.
5. Attempt after 30 seconds (the maximum delay).
6. Attempt after 30 seconds.
7. Attempt after 30 seconds.

No further retries are made because the maximum number of attempts is seven.

I hope that makes the concept clear. There are many more explanations and examples available online.

# Quarkus service

Now let's see how to use exponential backoff in Quarkus. Our use case is simple: we'll implement two REST services. One GET resource returns "Hello, <name>"; another uses a REST Client to call it. We'll use these Quarkus extensions:

- [RESTEasy Reactive](https://quarkus.io/guides/resteasy-reactive): REST support.
- [REST Client Reactive](https://quarkus.io/guides/rest-client): REST client support.

First, create the Quarkus application from scratch using the Quarkus Maven plugin:

```s
mvn io.quarkus.platform:quarkus-maven-plugin:3.10.0:create -Dextensions=resteasy-reactive,rest-client-reactive
```

After providing the group ID and artifact name, move into the generated directory.

If everything is set up correctly, run the application in dev mode:

```s
mvn quarkus:dev
```

## Add the Hello Resource

Let's add the Hello resource:

```java
@Path("/hello")
public class GreetingResource {

    @GET
    @Path("/{name}")
    @Produces(MediaType.TEXT_PLAIN)
    public String hello(@RestPath String name) {
        return "Hello, " + name;
    }
}
```

When we call this resource, we should see:

```s
curl localhost:8080/hello/Jose
> Hello, Jose
```

## Add the REST Client Service

Next, create a client to call the Hello resource:

```java
@RegisterRestClient(configKey = "greeting-client")
public interface GreetingClient {
    @Path("/hello/{name}")
    @GET
    @Produces(MediaType.TEXT_PLAIN)
    String hello(String name);
}
```

Then configure the client to use the same service:

``` plain
quarkus.rest-client."greeting-client".url=http://localhost:8080
```

Expose the client through another resource:

```java
@Path("/client")
public class RestClientResource {

    @RestClient
    GreetingClient client;

    @GET
    @Path("/{name}")
    @Produces(MediaType.TEXT_PLAIN)
    public String helloViaClient(@RestPath String name) {
        return "From client: " + client.hello(name);
    }
}
```

Now, if we call the new `/client` resource, we should see:

```s
curl localhost:8080/client/Jose
> From client: Hello, Jose
```

## Make the Hello Service Fail

Let's simulate a failure by throwing an exception from the Hello resource:

```java
@Path("/hello")
public class GreetingResource {

    @GET
    @Path("/{name}")
    @Produces(MediaType.TEXT_PLAIN)
    public String hello(@RestPath String name) {
        Log.info("Handling hello request: " + name);
        if ("jose".equalsIgnoreCase(name)) {
            throw new InternalServerErrorException("Wrong!");
        }

        return "Hello, " + name;
    }
}
```

If we call the resource again, the request fails with "HTTP/1.1 500 Internal Server Error." The service logs should show:

``` plain
2024-05-03 10:13:03,191 INFO  [io.sgi.GreetingResource] (executor-thread-1) Handling hello request: Jose
```

## Add Retries

Let's configure the application to retry up to five times. To do this, add the [SmallRye Fault Tolerance](https://quarkus.io/guides/smallrye-fault-tolerance) Quarkus extension:

```s
mvn quarkus:add-extension -Dextensions='smallrye-fault-tolerance'
```

Then add the `@Retry` annotation to the REST Client interface:

```java
@RegisterRestClient(configKey = "greeting-client")
public interface GreetingClient {
    @Path("/hello/{name}")
    @GET
    @Produces(MediaType.TEXT_PLAIN)
    @Retry(maxRetries = 5) // from the smallrye fault tolerance quarkus extension
    String hello(String name);
}
```

When we call the client resource again with `curl -v localhost:8080/client/Jose`, we should see several attempts in the service logs:

``` plain
2024-05-03 10:17:02,367 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose
2024-05-03 10:17:02,381 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose
2024-05-03 10:17:02,442 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose
2024-05-03 10:17:02,449 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose
2024-05-03 10:17:02,455 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose
2024-05-03 10:17:02,463 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose
```

This is the basic retry strategy. To use exponential backoff, add the `@ExponentialBackoff` annotation alongside `@Retry`:

```java
@RegisterRestClient(configKey = "greeting-client")
public interface GreetingClient {
    @Path("/hello/{name}")
    @GET
    @Produces(MediaType.TEXT_PLAIN)
    @Retry(maxRetries = 7, delay = 1000) // this is 1 second since the default unit is milliseconds
    @ExponentialBackoff(factor = 2, maxDelay = 60000) // use the exponential backoff retry strategy
    String hello(String name);
}
```

When we call the client resource again, the service logs should show attempts at the expected intervals:

``` plain
2024-05-03 10:37:09,335 INFO  [io.sgi.GreetingResource] (executor-thread-1) Handling hello request: Jose // first call
2024-05-03 10:37:18,643 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose // 1 second of delay
2024-05-03 10:37:21,834 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose // factor x previous delay = 3 seconds
2024-05-03 10:37:27,828 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose // factor x previous delay = 6 seconds
2024-05-03 10:37:39,971 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose // factor x previous delay = 12 seconds
2024-05-03 10:38:04,154 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose // factor x previous delay = 24 seconds
2024-05-03 10:38:52,047 INFO  [io.sgi.GreetingResource] (executor-thread-3) Handling hello request: Jose // max delay is 60 seconds
2024-05-03 10:39:52,062 INFO  [io.sgi.GreetingResource] (executor-thread-4) Handling hello request: Jose // max delay is 60 seconds
2024-05-03 10:40:52,067 ERROR [io.qua.ver.htt.run.QuarkusErrorHandler] (executor-thread-1) HTTP Request to /client/Jose failed, error id: 1061e587-8ca9-4cbe-bf94-bf36d3e6bb07-2: org.jboss.resteasy.reactive.ClientWebApplicationException: Received: 'Internal Server Error, status code 500' when invoking: Rest Client method: 'io.sgitario.GreetingClient#hello'
```

**Note:** The times are not exact because we're looking at log timestamps, not a CPU timer.

## Limitations of the SmallRye Fault Tolerance API for Runtime Retry Configuration

The previous example used fixed retry settings, so we couldn't change the maximum number of retries at runtime through a property.

Unfortunately, the SmallRye Fault Tolerance Quarkus extension does not support property binding directly in `@Retry` annotations as some other frameworks do. Therefore, we can't write:

```java
@RegisterRestClient(configKey = "greeting-client")
public interface GreetingClient {
    @Path("/hello/{name}")
    @GET
    @Produces(MediaType.TEXT_PLAIN)
    @Retry(maxRetries = "${my.custom.property.max-retries:10}") // compilation failure since maxRetries must be an integer
    String hello(String name);
}
```

The [SmallRye Fault Tolerance guide](https://quarkus.io/guides/smallrye-fault-tolerance#runtime-configuration) explains how to configure this using a fully qualified class and method name:

``` plain
io.sgitario.GreetingClient/hello/Retry/maxRetries=3
```

The REST Client uses an auto-generated resource internally, so this approach does not work for REST Clients or other frameworks that generate code, which is common in Quarkus.

To make this work, move `@Retry` and `@ExponentialBackoff` from the `GreetingClient` interface to the `RestClientResource`:

```java
@Path("/client")
public class RestClientResource {

    @RestClient
    GreetingClient client;

    @Retry
    @ExponentialBackoff
    @GET
    @Path("/{name}")
    @Produces(MediaType.TEXT_PLAIN)
    public String helloViaClient(@RestPath String name) {
        return "From client: " + client.hello(name);
    }
}
```

Then add the following properties:

``` plain
io.sgitario.RestClientResource/helloViaClient/Retry/maxRetries=8
io.sgitario.RestClientResource/helloViaClient/ExponentialBackoff/maxDelay=10000
```

Then, after calling the client resource again, we should see the following service logs:

``` plain
2024-05-03 10:59:22,536 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose
2024-05-03 10:59:28,688 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose
2024-05-03 10:59:40,577 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose
2024-05-03 11:00:04,586 INFO  [io.sgi.GreetingResource] (executor-thread-2) Handling hello request: Jose
2024-05-03 11:00:52,406 INFO  [io.sgi.GreetingResource] (executor-thread-3) Handling hello request: Jose
...
```

However, `Retry/maxRetries=8` works, but `ExponentialBackoff/maxDelay=10000` does not; it uses the default of 60 seconds.

This is another limitation when configuring retries at runtime.

## Solution to configure the retry settings at runtime

As we saw in the previous section, the API currently has several limitations for runtime retry configuration:
- It does not work for REST Clients.
- It does not support direct property binding; using fully qualified class names is cumbersome and error-prone.
- It cannot configure `ExponentialBackoff` properties.

Let's address these limitations by creating a custom annotation and using the programmatic API from the SmallRye Fault Tolerance extension.

First, define the annotation we want to use:

```java
@InterceptorBinding
@Retention(RUNTIME)
@Target({TYPE, METHOD})
public @interface ReplyWith {
    @Nonbinding String maxRetries() default "";
    @Nonbinding String delay() default "";
    @Nonbinding ExponentialBackoff exponentialBackoff() default @ExponentialBackoff;
}

@Retention(RUNTIME)
@Target({TYPE, METHOD})
public @interface ExponentialBackoff {
    @Nonbinding String enabled() default "";
    @Nonbinding String factor() default "";
    @Nonbinding String maxDelay() default "";
}
```

**Note:** The `@Nonbinding` annotation is required to trigger the interceptor. All properties are strings so we can use property binding.

Next, implement the interceptor binding for the `@ReplyWith` annotation:

```java
@Interceptor
@ReplyWith
@Priority(jakarta.interceptor.Interceptor.Priority.PLATFORM_BEFORE + 1)
public class ReplyWithInterceptor {

    // ...

    @AroundInvoke
    public Object intercept(InvocationContext context) throws Exception {
        Optional<ReplyWith> interceptionContext = getArcCacheInterceptionContext(context);
        if (interceptionContext.isEmpty()) {
            return context.proceed();
        }

        var binding = interceptionContext.get();
        var retry = FaultTolerance.create().withRetry();
        getOptionalValue(binding.maxRetries(), Integer.class)
                .ifPresent(retry::maxRetries);
        var duration = getOptionalValue(binding.delay(), Duration.class);
        if (duration.isPresent()) {
            retry.delay(duration.get().toMillis(), ChronoUnit.MILLIS);
        }

        if (isExponentialBackoffStrategySet(binding)) {
            var exponentialBackoff = retry.withExponentialBackoff();
            getOptionalValue(binding.exponentialBackoff().factor(), Integer.class)
                    .ifPresent(exponentialBackoff::factor);
            getOptionalValue(binding.exponentialBackoff().maxDelay(), Duration.class)
                    .ifPresent(maxDelay -> exponentialBackoff.maxDelay(maxDelay.toMillis(), ChronoUnit.MILLIS));
            retry = exponentialBackoff.done();
        }

        return retry.done().build().call(context::proceed);
    }

    // ...
}
```

Find the full interceptor implementation [here](https://github.com/Sgitario/quarkus-exponential-backoff-retry-example/blob/main/src/main/java/io/sgitario/custom/ReplyWithInterceptor.java).

Next, use the new `@ReplyWith` annotation in the REST Client interface:

```java
@RegisterRestClient(configKey = "greeting-client")
public interface GreetingClient {
    @Path("/hello/{name}")
    @GET
    @Produces(MediaType.TEXT_PLAIN)
    @ReplyWith(maxRetries = "my.custom.max-retries",
            delay = "my.custom.delay",
            exponentialBackoff = @ExponentialBackoff(
                    factor = "my.custom.factor",
                    maxDelay = "my.custom.max-delay"
            ))
    String hello(String name);
}
```

Then provide the properties. If they are not set, the defaults are used:

``` properties
my.custom.max-retries=7
my.custom.delay=1s
my.custom.factor=2
my.custom.max-delay=60s
```

The retry settings now use this configuration, so we can customize them at runtime by providing different property values.

# Conclusion

We've seen how easy it is to implement the Exponential Backoff Retry resilience pattern in Quarkus with the SmallRye Fault Tolerance extension, along with the limitations of its annotation API. I proposed a solution using a custom annotation, an interceptor, and SmallRye Config to bind properties.

The full source code is available [here](https://github.com/Sgitario/quarkus-exponential-backoff-retry-example).
