---
layout: post
title: Migration Guide from Guice to Spring
date: 2018-08-16
tags: [ Spring, Guice ]
---

[Guice](https://github.com/google/guice) and [Spring DI](https://docs.spring.io/spring-boot/docs/current/reference/html/using-boot-spring-beans-and-dependency-injection.html) are among the most widely used dependency-injection frameworks in Java. I don't mean to claim that one is better than the other, but I particularly like Spring's ecosystem and its benefits.

This post is a practical guide to migrating from Guice to Spring DI.

# How to Bind Components

Both Guice and Spring DI support Java's `@Inject` annotation. However, they register components differently. By default, Guice scans the classpath and injects dependencies wherever possible. In Spring, we can configure component scanning for classes annotated with `@Component`, `@Controller`, `@Repository`, or `@Service`, and we can achieve behavior similar to Guice in these ways:

- Via configuration:

```xml
<context:component-scan base-package="my.package" use-default-filters="true">
	<context:include-filter type="regex" expression="my\.package\..*"/>
</context:component-scan> 
```

- Via Spring Boot:

```java
@SpringBootApplication
@ComponentScan(basePackages = "my.package", includeFilters = @Filter(type = FilterType.REGEX, pattern="my\\.package\\..*"))
public class Application {
}
```

We can also configure Spring to scan for annotations other than the defaults:

```java
@SpringBootApplication
@ComponentScan(basePackages = "my.package", includeFilters = @Filter(type = FilterType.ANNOTATION, classes=MyCustomAnnotation.class))
public class Application {
}
```

We can also exclude components using the `excludeFilters` attribute on the component-scan element.

# Pluggable Configuration

In Guice, we can split our application into modules. This is similar to Spring's pluggable configuration. In Spring, we use the `@Configuration` annotation to declare configuration classes:

- Guice:

```java
public class MyModule extends AbstractModule {
    @Override
    protected void configure() {
		bind(MyInterface.class).to(MyImplementation.class);
    }

	@Provides
	@Inject
	public MyAnotherInterface providesAnotherInterface(MyInterface dependency) {
		return new MyAnotherImplementation();
	}
}
```

In Guice, we use the `bind()` method to register components and the `@Provides` annotation when dependencies need to be provided. In Spring, we use the `@Bean` annotation.

- Spring:

```java
@Configuration
public class MyModule {
	@Bean
	public MyInterface myInterface() {
		return new MyImplementation();
	}

	@Bean
	@Inject
	public MyAnotherInterface providesAnotherInterface(MyInterface dependency) {
		return new MyAnotherImplementation();
	}
}
```

Spring also provides many ways to configure a module so that it is automatically registered only when certain conditions are met:

```java
@Configuration
@ConditionalOnProperty(prefix = "my.config", name = "enabled", matchIfMissing = false)
public class MyModule {
    @Bean
    public MyInterface myInterface() {
		return new MyImplementation();
    }
}
```

Here, we configure the module to be registered only when the `my.config.enabled` property is set to `true`.

# Bind Properties

As far as I know, Spring does not support Java's `@Named` annotation in the same way Guice does. To inject properties, we use the `@Value` annotation with SpEL.

- Guice:

```java
public class MyComponent {
    @Inject
    public MyComponent(@Named("my.property") String value) {
		// ...
    }
}
```

- Spring:

```java
@Component
public class MyComponent {
    @Inject
    public MyComponent(@Value("${my.property}") String value) {
		// ...
    }
}
```

# Interceptors

Interceptors are a useful Guice feature: you can bind aspect interceptors to methods using AspectJ:

```java
public class MyModule extends AbstractModule {
    @Override
    protected void configure() {
		binder().bindInterceptor(Matchers.any(), Matchers.annotatedWith(Transactional.class), new MethodInterceptor() {

            @Override
            public Object invoke(MethodInvocation invocation) throws Throwable {
                // ...
            }
            
        });
    }
}
```

The Spring alternative is to use the `@Aspect` annotation:

```java
@Component
@Aspect
public class MyMethodInterceptor {

    @Pointcut("@annotation(my.package.Transactional)")
    public void methods() {
    };

    @Around("readOnlyTxMethods()")
    public void methods(ProceedingJoinPoint pjp) throws Throwable {
	    // ...
	}
}
```

# Working with Proxy classes
Another important difference to consider during migration is that Guice works well with proxy classes. A proxy class is generated at runtime by AspectJ or CGLIB, including for methods annotated with `@Transactional`, `@Cache`, or `@Async`.

This issue occurs when we inject implementation classes rather than interfaces. Spring does not allow this because we should work with interfaces instead, which is the correct approach. However, we can configure Spring to work with proxy classes as Guice does:

```java
@SpringBootApplication
@ComponentScan(basePackages = "my.package", /* ... */)
@EnableAspectJAutoProxy(proxyTargetClass = true) // If we use @Aspect
@EnableTransactionManagement(mode = AdviceMode.ASPECTJ, proxyTargetClass = true) // If we use @Transactional
@EnableAsync(proxyTargetClass = true) // If we use @Async
@EnableCaching(proxyTargetClass = true) // If we use @Cache
public class Application {
}
```

# @ImplementedBy to @Primary
Guice also provides an annotation to specify a default implementation for an interface:

```java
@ImplmementedBy(MyImplementation.class)
public interface MyInterface {
    // ...
}
```

In Spring, we use the `@Primary` annotation on an implementation. When multiple implementations of the same interface are available, Spring uses the one marked with `@Primary`:

```java
@Component
@Primary
public MyImplementation implements MyInterface {
    // ...
}
```

I personally do not recommend using either `@ImplementedBy` or `@Primary`. If we need one of them, it may indicate a configuration code smell that should be refactored.
