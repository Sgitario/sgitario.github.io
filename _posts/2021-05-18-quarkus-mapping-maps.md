---
layout: post
title: How to bind properties into a Map in Quarkus
date: 2021-05-18
tags: [ Quarkus ]
---

As a Spring developer, I've occasionally needed to bind properties to a Java `Map`. For example, given these properties:

``` properties
custom.map.A=Value 1
custom.map.B=Value 2
```

I want to map the values with the `custom.map` prefix into a map containing `A=Value 1` and `B=Value 2`.

In Spring, binding these properties is straightforward:

```java
@Configuration
public class Config {

    @Bean
    @ConfigurationProperties(prefix = "custom.map")
    public Map<String, String> customMap() {
        return new HashMap<>();
    }
}
```

But how do we do this in Quarkus?

First, [Quarkus Config](https://quarkus.io/guides/config) is based on [SmallRye Config](https://smallrye.io/docs/smallrye-config/index.html), which in turn is based on [MicroProfile Config](https://github.com/eclipse/microprofile-config). I couldn't find an example of this use case in the Quarkus, SmallRye, or MicroProfile documentation. But there is a way, and I wanted to document it.

## The `@ConfigMapping` Annotation

In Quarkus, we can inject configuration values with `@ConfigProperty`. Another annotation, `@ConfigMapping`, supports more complex structures such as maps.

To bind maps, we create an interface:

```java
import java.util.Map;

import io.smallrye.config.ConfigMapping;

@ConfigMapping(prefix = "custom")
public interface ConfigMapInterface {
    Map<String, String> map();
}
```

Then we can inject it into a bean:

```java
@Path("/config-mapping")
public class ConfigMappingResource {

    @Inject
    ConfigMapInterface configMapInterface;

    @GET
    public String getKeyA() {
        return configMapInterface.get("A");
    }
}
```

We can also override the prefix by annotating a field with `@ConfigMapping`:

```java
@Path("/config-mapping")
public class ConfigMappingResource {

    @Inject
    @ConfigMapping(prefix = "another.custom")
    ConfigMapInterface configMapInterface;

    @GET
    public String getKeyA() {
        return configMapInterface.get("A");
    }
}
```

## Conclusion

Quarkus is moving in the right direction, supporting many use cases while providing a good developer experience. There are still areas to improve, and this is one example. Because Quarkus is open source, we can contribute and help make it better. We should report issues whenever we find something that needs improvement. For binding maps in Quarkus, I opened [this feature request](https://github.com/quarkusio/quarkus/issues/17269).

My suggestion is to make binding easier by allowing:

```java
@ConfigProperty("custom.map")
Map<String, String> myMap;
```

This should be feasible in Quarkus and would provide a better user experience.
