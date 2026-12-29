---
layout: post
title: Request-Response pattern with Spring Cloud
date: 2019-10-03
tags: [ Spring, RabbitMQ ]
---

Let's write a hands-on tutorial about implementing the request-response messaging pattern with Spring Cloud. This tutorial uses RabbitMQ, but Kafka is also supported.

## RabbitMQ installation with Docker

Create the *docker-compose.yml* file:

```yml
version: '3.5'
services:
  rabbitq:
    image: "rabbitmq"
    container_name: rabbit
    environment:
      RABBITMQ_ERLANG_COOKIE: "SWQOKODSQALRPCLNMEQG"
      RABBITMQ_DEFAULT_USER: "guest"
      RABBITMQ_DEFAULT_PASS: "guest"
      RABBITMQ_DEFAULT_VHOST: "/"
    ports:
      - "15672:15672"
      - "5672:5672"
```

Then start RabbitMQ:

```bash
> docker-compose up
```

Our RabbitMQ instance is now running on port 5672.

## Spring Cloud Application

Let's create a basic Spring Cloud application using the following *pom.xml*:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <groupId>com.crud.springboot</groupId>
    <artifactId>architecture-test-performance</artifactId>

    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>2.1.5.RELEASE</version>
    </parent>

    <properties>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
        <java.version>1.8</java.version>
        <spring.cloud.version>2.1.2.RELEASE</spring.cloud.version>
    </properties>

    <dependencies>

        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>
        <dependency>
			<groupId>org.springframework.cloud</groupId>
			<artifactId>spring-cloud-stream</artifactId>
			<version>${spring.cloud.version}</version>
		</dependency>
        <dependency>
		    <groupId>org.springframework.cloud</groupId>
		    <artifactId>spring-cloud-starter-stream-rabbit</artifactId>
		    <version>${spring.cloud.version}</version>
		</dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-amqp</artifactId>
        </dependency>
        <dependency>
            <groupId>org.projectlombok</groupId>
            <artifactId>lombok</artifactId>
            <scope>provided</scope>
        </dependency>

    </dependencies>
</project>
```

And the main application:

```java
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.stream.annotation.EnableBinding;
import org.springframework.cloud.stream.messaging.Processor;

@SpringBootApplication
@EnableBinding(Processor.class)
public class Application {
	public static void main(String[] args) {
		SpringApplication.run(Application.class, args);
	}
}
```

The `@EnableBinding` annotation binds messaging channels so that the application can receive and send messages.

### Consumer

```java
@Slf4j
@Component
public class Consumer {

	@StreamListener(Processor.INPUT)
	@SendTo(Processor.OUTPUT)
	public String load(int messageIndex) {
		log.info("Received load message index {}", messageIndex);
		return "Message " + messageIndex;
	}
}
```

The simpler, the better. This consumer listens for messages from the INPUT queue and replies to the OUTPUT queue. It receives an integer and returns a string containing that value.

Internally, Spring Cloud Stream adds a `replyTo` header to the message so that the response is routed to the originating producer.

The processor is configured as follows:

```
spring.rabbitmq.host=localhost
spring.rabbitmq.username=guest
spring.rabbitmq.password=guest
spring.rabbitmq.automaticRecoveryEnabled=true
spring.rabbitmq.virtual-host=/
spring.rabbitmq.port=5672

spring.cloud.stream.bindings.input.destination=requests
spring.cloud.stream.bindings.input.group=requestsGroup
spring.cloud.stream.bindings.output.destination=responses
```

### Producer using barrier locking

```java
@Slf4j
@Service
@RequiredArgsConstructor
public class RequestAndResponseProducer {

	private final Processor queue;
	private final ThreadLocal<CountDownLatch> barrier = new ThreadLocal<>();
	private final ThreadLocal<List<String>> messages = new ThreadLocal<>();

	public List<String> getMessages(int num) throws InterruptedException {
		messages.set(new ArrayList<>());
		barrier.set(new CountDownLatch(num));

		for (int index = 0; index < num; index++) {
			queue.input().send(MessageBuilder.withPayload(index).build());
		}

		barrier.get().await();

		return messages.get();
	}

	@StreamListener(Processor.OUTPUT)
	public void getMessage1(String msg) {
		log.info("Received message {}", msg);
		messages.get().add(msg);
		barrier.get().countDown(); // This should NOT go to production ever! See conclusions.
	}

}
```

The producer sends *num* messages and waits until all of them have been processed by the consumers.

By design, the service blocks the current request until all responses have been fetched.

### Producer using Gateway

Recently, I found an easier way to implement the request-reply pattern: [Spring Cloud Gateway](https://spring.io/projects/spring-cloud-gateway).

The consumer remains unchanged. For the producer, we need to define:

- The gateway channel:

This is not strictly necessary, but it makes the code clearer:

```java
public interface GatewayChannels {
	String REQUEST = "request";
	String REPLY = "reply";

	@Output(REQUEST)
	MessageChannel request();

	@Input(REPLY)
	SubscribableChannel reply();
}
```

Then configure the properties:

``` properties
spring.cloud.stream.bindings.request.destination=requests
spring.cloud.stream.bindings.reply.destination=responses
```

The request queue is the consumer's input, and the reply queue is its output.

- The gateway definition:

```java
@MessagingGateway
public interface QueueGateway {
	@Gateway(requestChannel = IntegrationFlowDefinitions.HANDLER_FLOW, replyChannel = GatewayChannels.REPLY)
	byte[] handle(@Payload Request payload);
}
```

This is the producer's entry point. We'll use this gateway to send a payload to the *requestChannel*. Note that the response is a **byte[]**. I couldn't find an elegant way to have the gateway convert the response to a class, so the producer needs to do this conversion manually, as we'll see later.

The gateway then waits for a response on the *replyChannel*. But what is the *requestChannel*? Read on:

- The integration flow:

```java
@Configuration
public class IntegrationFlowDefinitions {

	public static final String HANDLER_FLOW = "handlerFlow";

	@Bean
	public IntegrationFlow requestsFlow() {
		return IntegrationFlows.from(HANDLER_FLOW).enrichHeaders(HeaderEnricherSpec::headerChannelsToString)
				.transform(new ObjectToJsonTransformer()).channel(GatewayChannels.REQUEST).get();
	}
}
```

This integration flow sends a message to the RabbitMQ request channel. Here, we can add headers and transform the message to integrate with the consumer.

- Our producer:

```java
@Service
@RequiredArgsConstructor
public class RequestAndResponseGateway {

	private final QueueGateway gateway;
	private final ObjectMapper mapper;
	private final ExecutorService threadPool = Executors.newCachedThreadPool();

	public List<String> getMessages(int num) {
		List<Future<byte[]>> responses = new ArrayList<>();
		for (int index = 0; index < num; index++) {
			responses.add(threadPool.submit(submitRequest(index)));
		}

		return responses.stream().map(this::getResponse).collect(Collectors.toList());
	}

	private Callable<byte[]> submitRequest(int index) {
		return () -> {
			Request request = Request.builder().origin(1).messageIndex(index).build();
			return gateway.handle(request);
		};
	}

	private String getResponse(Future<byte[]> future) {
		try {
			return mapper.readValue(future.get(), Response.class).getMessage();
		} catch (IOException | InterruptedException | ExecutionException e) {
			throw new RuntimeException("Error getting message", e);
		}
	}

}
```

Our producer uses the *QueueGateway* class to send a request. This synchronous call waits until a consumer processes it.

## Conclusions

What happens if the producer shuts down? No message will be sent, and no response will be received. Spring raises the following exceptions:

``` plain
2019-10-03 09:36:33.261  INFO 80288 --- [o-auto-1-exec-1] o.s.a.r.c.CachingConnectionFactory       : Attempting to connect to: [localhost:5672]
2019-10-03 09:36:33.273  INFO 80288 --- [o-auto-1-exec-1] o.s.a.r.c.CachingConnectionFactory       : Created new connection: rabbitConnectionFactory.publisher#16a3c8d8:0/SimpleConnection@6469658e [delegate=amqp://admin@127.0.0.1:5672/, localPort= 62283]
2019-10-03 09:36:33.275  INFO 80288 --- [o-auto-1-exec-1] o.s.amqp.rabbit.core.RabbitAdmin         : Auto-declaring a non-durable, auto-delete, or exclusive Queue (input.anonymous.5HvFyAvXQSCgkP2qqe6mIg) durable:false, auto-delete:true, exclusive:true. It will be redeclared if the broker stops and is restarted while the connection factory is alive, but all messages will be lost.
```

What if something goes wrong with the consumer and the message is lost? If something can go wrong, it will. The producer should not wait indefinitely.

Do I recommend this kind of integration for handling user requests? **No.** I think it breaks the synchronous nature of queues. I'm also a big fan of the [Saga pattern](https://microservices.io/patterns/data/saga.html), where services, consumers, and producers should be independent of one another. In this guide, we coupled the producer and consumer, which opens the door to many failure scenarios.

Find the source code [here](https://github.com/Sgitario/spring-request-response-pattern).
