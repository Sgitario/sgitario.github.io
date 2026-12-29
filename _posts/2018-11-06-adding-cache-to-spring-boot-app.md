---
layout: post
title: Adding Cache Support to Spring Boot Application
date: 2018-11-06
tags: [ Spring ]
---

There are many tutorials about enabling caching in a Spring Boot application. Here are a couple of examples:
- [Spring Docs](https://docs.spring.io/spring/docs/current/spring-framework-reference/integration.html#cache)
- [Baeldung](https://www.baeldung.com/spring-cache-tutorial)

I wanted to collect the information that was useful to me and show how to enable or disable caching through configuration.

# Dependencies

Add the [Spring Boot Cache dependency](https://mvnrepository.com/artifact/org.springframework.boot/spring-boot-starter-cache) to `pom.xml`:
```xml
<dependency>
   <groupId>org.springframework.boot</groupId>
   <artifactId>spring-boot-starter-cache</artifactId>
   <version>2.1.0.RELEASE</version>
</dependency>
```

# Configuration

Now let's configure the cache:

```java
@Configuration
@ConditionalOnProperty(name = "spring.cache.names")
@EnableCaching
public class CacheConfiguration {

    @Value("${spring.cache.names}")
    public String[] cacheNames;

    @Inject
    public CacheManager cacheManager;

    @Bean
    public CacheManager cacheManager() {
        return new ConcurrentMapCacheManager(cacheNames); // Cache Vendor
    }

    @ConditionalOnProperty(name = "spring.cache.autoexpiry", value = "true")
    @Scheduled(fixedDelayString = "${spring.cache.expire.delay:500000}")
    public void cacheEvict() {
        cacheManager.getCacheNames().stream()
                .map(cacheManager::getCache)
                .forEach(Cache::clear);
    }
}
```
The *@EnableCaching* annotation enables Spring's caching support, including *@Cacheable*.
We use a simple `ConcurrentMapCacheManager`. To use Ehcache or Hazelcast, we only need to replace the `CacheManager` bean.

This configuration provides the following benefits:
- Enable/Disable Cache by Configuration

The cache is enabled only when the `spring.cache.names` property is present in the application configuration, for example:

``` properties
spring.cache.names=cache1,cache2,cache3
```

We can achieve the same result with Spring's built-in configuration:
``` properties
spring.cache.type=none
```

- Evict All Cache Entries Every X Seconds

Some cache providers offer this feature out of the box. However, this approach works with any cache provider.

We'll schedule cache eviction when the `spring.cache.autoexpiry` property is set to `true`. By default, all entries are evicted every 500 seconds. We can change the interval with the `spring.cache.expire.delay` property:

``` properties
spring.cache.expire.delay=750000
spring.cache.autoexpiry=true
```

# Usage

Annotate the methods you want to cache using the *@Cacheable* annotation:
```java
@Service
public class MyServiceImpl implements MyService {

    @Override
    @Cacheable(cacheNames = "languages", key = "#request.country")
    public Languages getLanguages(Request request) {
        // ...
    }
}
```

The `key` attribute defines how cache entries are keyed for efficient lookup.

**When using Jersey, we cannot use the *@Cacheable* annotation on controllers because Jersey does not manage them in Spring's bean context.**

This annotation can be used only on beans annotated with *@Service*, *@Component*, and similar annotations.

Configure the application as follows:
``` properties
spring.cache.expire.delay=500000
spring.cache.autoexpiry=true
spring.cache.names=languages
```
**And that's it!**

# Metrics
We can view cache sizes through the metrics actuator. For example, `http://myapp/metrics` returns:

```json
{
mem: 527435,
mem.free: 220078,
// ...
cache.languages.size: 1,
// ...
}
```
