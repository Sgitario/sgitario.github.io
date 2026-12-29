---
layout: post
title: Update Custom Properties in Quarkus at Runtime
date: 2021-02-18
tags: [ Quarkus ]
---

Recently, I wanted to update custom properties at runtime to change my application's behavior dynamically. Here's a simple example:

```java
@Path("/request-api")
public class GreetingResource {

    @ConfigProperty(name = "my.property")
    String property;

    @GET
    @Produces(MediaType.TEXT_PLAIN)
    public String hello() {
        return "Hello " + property;
    }
}
```

At startup, the Quarkus application reads the value of `my.property` from `application.properties`:

```yaml
my.property=Default
```

The Quarkus CDI framework (`Arc`) then injects the value into the `GreetingResource` endpoint. By default, the first request returns `Hello default`.

What if I want to change `my.property` at runtime without restarting the application—for example, from `default` to `Jose`?

First, let's look at how to detect configuration changes, then how to update configuration dynamically.

# Watch Configuration Changes

We can do this either by using the `@RequestScope` annotation or by watching for configuration-change events.

## Using `@RequestScope` annotation

By default, beans have application scope, so CDI instantiates each bean only once during the application's lifetime. We can instead mark a bean as request-scoped so CDI refreshes it each time the endpoint is invoked:

```java
@RequestScoped // important!
@Path("/request-api")
public class GreetingResource {

    @ConfigProperty(name = "my.property")
    String property;

    @GET
    @Produces(MediaType.TEXT_PLAIN)
    public String hello() {
        return "Hello " + property;
    }
}
```

With the resource marked `@RequestScoped`, CDI evaluates `my.property` and injects its latest value each time the `GreetingResource` bean is created.

## Watching Configuration-Change Events

If we cannot make our beans request-scoped, we can watch for configuration-change events instead:

```java
@Path("/request-api")
public class GreetingResource {

    private static final String PROPERTY = "my.property";

    @ConfigProperty(name = PROPERTY)
    String property;

    @GET
    @Produces(MediaType.TEXT_PLAIN)
    public String hello() {
        return "Hello " + property;
    }

    public void all(@Observes ChangeEvent changeEvent) {
        if (PROPERTY.equals(changeEvent.getKey()) && Type.UPDATE == changeEvent.getType()) {
            property = changeEvent.getNewValue();
        }
    }
}
```

# Update Configuration at Runtime

Quarkus uses the `microprofile-config` module, which supports different configuration sources through a custom [`ConfigSource`](https://github.com/eclipse/microprofile-config/blob/master/api/src/main/java/org/eclipse/microprofile/config/spi/ConfigSource.java) implementation. This interface supports use cases such as loading properties from GitHub, NFS, or another source.

For this post, we need an in-memory source with REST endpoints for reading and updating properties. The [configsource-memory MicroProfile extension](https://github.com/microprofile-extensions/config-ext/blob/master/configsource-memory) provides exactly that, so we only need to configure it in our Quarkus application.

## Use the `configsource-memory` MicroProfile Extension

First, add this extension to `pom.xml`:

```xml
<dependency>
    <groupId>org.microprofile-ext.config-ext</groupId>
    <artifactId>configsource-memory</artifactId>
    <version>1.0.11</version>
</dependency>
```

We also need to configure CDI to use this `ConfigSource` implementation. Add a file named `org.eclipse.microprofile.config.spi.ConfigSource` under `src/main/resources/META-INF/services` with the following content:

``` plain
org.microprofileext.config.source.memory.MemoryConfigSource
```

Next, if we haven't already, add a Quarkus REST extension. In this post, we'll use `resteasy`; add it to `pom.xml`:

```xml
<dependency>
    <groupId>io.quarkus</groupId>
    <artifactId>quarkus-resteasy-jackson</artifactId>
</dependency>
```

> We could also use `quarkus-resteasy` without JSON support or `quarkus-resteasy-jsonb`.

To simplify configuration, we can also add Swagger and update the properties through its UI:

```xml
<dependency>
    <groupId>io.quarkus</groupId>
    <artifactId>quarkus-smallrye-openapi</artifactId>
</dependency>
```

Now we can try the new endpoints.

``` bash
mvn compile quarkus:dev
```

The first time we call `http://localhost:8081/request-api`, we get `Hello Default`.
To update the property through Swagger, open `http://localhost:8081/q/swagger-ui` and select the appropriate endpoint:

![Swagger]({{ site.url }}{{ site.baseurl }}/images/quarkus_custom_config_source.png)

Finally, if we call the endpoint again, we'll get `Hello Jose`!

# Conclusions

We've seen how to update custom properties dynamically using either `@RequestScope` or configuration-change events. To update the configuration source at runtime, we used an existing MicroProfile extension.

I also tried the Quarkus [Consul extension](https://quarkus.io/guides/consul-config) for dynamic configuration. Unfortunately, Quarkus does not watch for changes in Consul, so it is not notified when a property changes. This may not be supported; see [issue 10287](https://github.com/quarkusio/quarkus/issues/10287).

What about Quarkus properties? In short, we cannot dynamically update Quarkus properties at runtime. Quarkus is focused on cloud-native applications and performs substantial work at build time to improve performance, so this feature is not supported.

Source code: [Sgitario/quarkus-examples/quarkus-custom-config-source](https://github.com/Sgitario/quarkus-examples/tree/main/quarkus-custom-config-source)
