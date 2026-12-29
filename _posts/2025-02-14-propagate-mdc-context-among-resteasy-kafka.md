---
layout: post
title: Propagating MDC Context Across REST Endpoints and Kafka Consumers/Producers
date: 2025-02-14
tags: [ Java ]
---

In this post, we'll explore how to propagate the MDC (Mapped Diagnostic Context) across REST endpoints and Kafka consumers and producers in Quarkus and Spring Boot services.

# Motivation

Why should we propagate MDC context across REST endpoints and Kafka?

There are several use cases, but troubleshooting is one of the most important. For example, integration tests may call multiple REST endpoints, and we may want to track which actions each test triggers. Propagating MDC context improves observability and debugging.

If your system already uses an observability framework such as OpenTelemetry, tracing context is automatically propagated across REST and Kafka in many frameworks, including Spring Boot and Quarkus. For SmallRye Reactive Messaging in Quarkus, see [these changes](https://github.com/smallrye/smallrye-reactive-messaging/pull/659) for more details.

# Scenario

Let's introduce the scenario we'll use in this post. It has the following components:
- **API service:** A REST API and Kafka producer.

```java
@Path("/api")
public class Resource {

    @Channel("out")
    Emitter<String> emitter;

    @POST
    public void submitAuthor(@RestPath String payload) {
        Log.info("API received message: " + payload);
        emitter.send(payload);
    }
}
```

- **Worker service:** A Kafka consumer.

```java
@ApplicationScoped
public class MessageConsumer {

    @Incoming("in")
    void consume(String message) {
        Log.infov("Received new message from topic with name `{0}`", message);
        // do something with the message
    }
}
```

Poorly designed integration tests can pollute data and cause random failures. Without proper tracking, finding the root cause is difficult. To improve troubleshooting, we need to know which test triggered each action.

## Creating a Test Context

To solve this, we'll use the test name as a unique identifier and pass it in an HTTP header (`x-it-test`).

## MDC Context

Instead of modifying every log statement, we'll propagate the `x-it-test` header through the MDC context. To include this header in logs, configure the logging format:

- For Quarkus:

``` properties
quarkus.log.console.format=[it-test=%X{x-it-test}] %d{yyyy-MM-dd HH:mm:ss,SSS} %-5p [%c{3.}] (%t) %s%e%n
```

See [the Quarkus logging guide](https://quarkus.io/guides/logging#use-mdc-to-add-contextual-log-information) for more information.

- For Spring Boot, in logback-spring.xml:

```xml
<appender name="ConsoleAppender" class="ch.qos.logback.core.ConsoleAppender">
    <encoder>
        <pattern>[it-test=%X{x-it-test}] %d{ISO8601} [thread=%thread] [%-5p] [%c] %X{user}- %m%n%ex</pattern>
    </encoder>
</appender>
```

## JAX-RS API Filters

The test must include the `x-it-test` header when calling the API service. The API service then uses a request filter to store the header in the MDC context:

```java
@Component // this annotation for Spring Boot only!
@Provider
public class MdcLoggingContainerRequestFilter implements ContainerRequestFilter {

  @Override
  public void filter(ContainerRequestContext requestContext) throws IOException {
    String iqeTest = requestContext.getHeaderString("x-it-test");
    MDC.put("x-it-test", iqeTest);
  }
}
```

See the [Quarkus REST guide](https://quarkus.io/guides/rest#the-jakarta-rest-way) for more information.

## Kafka Consumer/Producers interceptors

The implementation differs between frameworks:

### For Quarkus

Quarkus uses SmallRye Reactive Messaging for Kafka, so this implementation is specific to SmallRye Messaging rather than Quarkus itself.

We need an outgoing interceptor to copy the header from the MDC context to the Kafka message:

```java
@Default
@ApplicationScoped
public class MdcOutgoingInterceptor implements OutgoingInterceptor {
  @Override
  public Message<?> beforeMessageSend(Message<?> message) {
    String test = MDC.get("x-it-test");
    if (!StringUtil.isNullOrEmpty(test) && message instanceof KafkaMessage kafkaMessage) {
      kafkaMessage.getHeaders().put("x-it-test", test);
    }

    return message;
  }

  @Override
  public void onMessageAck(Message<?> message) {}

  @Override
  public void onMessageNack(Message<?> message, Throwable failure) {}
}
```

We also need an incoming interceptor to copy the header from the Kafka message back into the MDC context:

```java
@Default
@ApplicationScoped
public class MdcIncomingInterceptor implements IncomingInterceptor {

  @Override
  public Message<?> afterMessageReceive(Message<?> message) {
    if (message instanceof KafkaMessage kafkaMessage) {
      MDC.put("x-it-test", kafkaMessage.getHeaders().get("x-it-test"));
    }

    return message;
  }

  @Override
  public void onMessageAck(Message<?> message) {}

  @Override
  public void onMessageNack(Message<?> message, Throwable failure) {}
}
```

Important considerations:
- SmallRye Reactive Messaging supports only one `IncomingInterceptor` and one `OutgoingInterceptor`. If multiple implementations are registered, it uses the one with the highest priority.

- The `@Default` annotation applies these interceptors to all channels. Alternatively, use `@Identifier("channel-a")` to apply an interceptor only to the `channel-a` channel.

See [the SmallRye documentation](https://smallrye.io/smallrye-reactive-messaging/4.26.0-RC2/concepts/decorators/#intercepting-incoming-and-outgoing-messages) for more information.

- For Spring Boot

The approach is similar, but the interfaces are different.

We need a producer interceptor to copy the header from the MDC context to the Kafka message:

```java
public class MdcProducerInterceptor implements ProducerInterceptor<Object, Object> {
  @Override
  public ProducerRecord<Object, Object> onSend(ProducerRecord<Object, Object> record) {
    String test = MDC.get("x-it-test");
    if (!StringUtils.isNullOrEmpty(test)) {
      record.headers().add("x-it-test", test.getBytes(StandardCharsets.UTF_8));
    }

    return record;
  }

  @Override
  public void onAcknowledgement(RecordMetadata metadata, Exception exception) {}

  @Override
  public void close() {}

  @Override
  public void configure(Map<String, ?> configs) {}
}
```

Then configure the producer to use this interceptor:

```java
@NotNull
  public static Map<String, Object> getProducerProperties(KafkaProperties kafkaProperties) {
    Map<String, Object> properties = kafkaProperties.buildProducerProperties(null);
    // ...
    properties.put(ProducerConfig.INTERCEPTOR_CLASSES_CONFIG, MdcProducerInterceptor.class.getName());
    return properties;
  }
```

We also need a consumer interceptor to copy the header from the Kafka message back into the MDC context:

```java
public class MdcRecordInterceptor<K, V> implements RecordInterceptor<K, V> {
  @Override
  public ConsumerRecord<K, V> intercept(ConsumerRecord<K, V> record, Consumer<K, V> consumer) {
    var header = record.headers().lastHeader("x-it-test");
    if (header != null) {
      MDC.put("x-it-test", new String(header.value()));
    }

    return record;
  }
}
```

Then configure the consumer factory to use this interceptor:

```java
@Bean
ConcurrentKafkaListenerContainerFactory<String, String>kafkaContainerFactory() {
    var factory = new ConcurrentKafkaListenerContainerFactory<String, String>();
    // ...
    factory.setRecordInterceptor(new IqeTestMdcRecordInterceptor<>());
    return factory;
}
```

# Conclusion

Propagating MDC context across REST endpoints and Kafka consumers and producers improves observability and troubleshooting. It lets us track integration test execution and debug issues more efficiently. This approach provides a consistent tracing context across distributed services, whether we use Quarkus or Spring Boot.
