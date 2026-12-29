---
layout: post
title: RSocket Messaging with Spring
date: 2019-12-09
tags: [ Spring, RSocket ]
---

Recently, I discovered the [RSocket](http://rsocket.io/) messaging framework. I was surprised that it was already being used by many well-known companies, including Netflix, Facebook, and Pivotal. Let's explore what RSocket is and what problem it addresses.

## Introduction

RSocket is a high-performance messaging framework that uses a **binary** protocol to provide Reactive Streams between applications. It can run over transports such as TCP or WebSocket and sends and receives binary data:

![Layers of OSI Model]({{ site.url }}{{ site.baseurl }}/images/rsocket-network-layers-1.png)

As shown in the diagram from [this source](https://www.geeksforgeeks.org/layers-of-osi-model/), RSocket works over the transport layer, while **HTTP** works at the application layer. This is an important difference that we'll revisit later.

RSocket has implementations for many languages, including Java, JavaScript, and .NET.

### Interaction Models

RSocket supports multiplexed communication through four interaction models. This means we can make multiple requests over a single connection.

- **Request-response** (`IN <-> OUT`): Send a request and wait for a response.
- **Request-stream** (`IN <-> OUT, OUT, OUT, ...`): Send a request and receive a stream of responses asynchronously.
- **Request-channel** (`IN, IN, IN, ... <-> OUT, OUT, OUT, ...`): Use a bidirectional connection where both the server and requester can send multiple messages.
- **Fire-and-forget** (`IN ->`): Send a request without waiting for a response.

### More Features

- Message format

Each request contains a frame (the message type), data, and metadata (such as routing, security, and tracing information). The protocol is more complex internally; see the well-documented [specification](http://rsocket.io/docs/Protocol#data-and-metadata) for more details.

- Session resumption

RSocket is able to resume a session after connection failures.

- Backpressure per stream

The requester can specify how much data it can handle. It will not receive more until it notifies the server that it is ready to process additional data.

- Leasing

This is similar to backpressure, but it is controlled by the server. If the server detects queuing on the requester side, it can reduce the request rate. The requester does not need to know about this mechanism.

- [Fragmentation and reassembly](https://github.com/rsocket/rsocket/blob/master/Protocol.md#fragmentation-and-reassembly)

Because RSocket operates below some network layers, what happens when we need to send a large amount of data? RSocket supports fragmentation, splitting a request into smaller pieces. This process is transparent to us.

## Using RSocket without Spring

To understand how RSocket works, it's useful to set up a server and client from scratch. Let's avoid Spring for now and start with the basics. I recommend following [this Baeldung tutorial](https://www.baeldung.com/rsocket). In brief, the steps are:

### Server

1.- Add the RSocket dependencies in the *pom.xml*:

```xml
<dependency>
	<groupId>io.rsocket</groupId>
	<artifactId>rsocket-transport-netty</artifactId>
	<version>0.12.1</version>
</dependency>
```

We'll use the Netty transport over TCP.

2.- Create the server application:

```java
public class ServerApp {

	public static final int TCP_PORT = 8091;

	private final Disposable server;

	public ServerApp() {
		this.server = RSocketFactory.receive().acceptor(acceptor())
				.transport(TcpServerTransport.create("localhost", TCP_PORT)).start().subscribe();
	}

	private SocketAcceptor acceptor() {
		return (setupPayload, reactiveSocket) -> Mono.just(new AbstractRSocket() {
			@Override
			public Mono<Payload> requestResponse(Payload p) {
				try {
					return Mono.just(p);
				} catch (Exception x) {
					return Mono.error(x);
				}
			}

		});
	}

	public void dispose() {
		this.server.dispose();
	}

	public static void main(String[] args) throws IOException {
		ServerApp server = new ServerApp();
		System.out.println("\nPress any key to exit.\n");
		System.in.read();
		server.dispose();
	}
}
```

As shown in the *acceptor()* method, we're implementing only the request-response interaction model. To implement the others, see the *AbstractRSocket* class.

After we run the application, it accepts TCP connections on port 8091.

3.- Create the client application:

```java
public class ClientApp {

	public static void main(String[] args) throws IOException {
		RSocket socket = RSocketFactory.connect().transport(TcpClientTransport.create("localhost", ServerApp.TCP_PORT))
				.start().block();

		socket.requestResponse(DefaultPayload.create("Hello")).map(Payload::getDataUtf8).onErrorReturn("error")
				.doOnNext(System.out::println).block();
	}
}
```

When we run the client application, the server should log the message:

```plain
12:31:32.498 [reactor-tcp-nio-2] DEBUG io.rsocket.FrameLogger - sending -> 
Frame => Stream ID: 1 Type: NEXT_COMPLETE Flags: 0b101100000 Length: 14
Metadata:

Data:
         +-------------------------------------------------+
         |  0  1  2  3  4  5  6  7  8  9  a  b  c  d  e  f |
+--------+-------------------------------------------------+----------------+
|00000000| 48 65 6c 6c 6f                                  |Hello           |
+--------+-------------------------------------------------+----------------+
```

Great! We now have an application using the request-response interaction model.

## Using RSocket with Spring

Spring has supported [Reactive Streams](https://docs.spring.io/spring-framework/docs/5.0.0.M1/spring-framework-reference/html/web-reactive.html) since Spring Framework 5.0. To use RSocket, we just need to configure our Spring application properly.

1. Add the Spring Boot RSocket starter dependency to *pom.xml*:

```xml
<dependency>
	<groupId>org.springframework.boot</groupId>
	<artifactId>spring-boot-starter-rsocket</artifactId>
	<version>2.2.2.RELEASE</version>
</dependency>
```

2. Configure the RSocket server in *application.properties*:

```properties
spring.rsocket.server.port=8091
```

Spring will auto-configure the server for us. See the full list of properties [here](https://docs.spring.io/spring-boot/docs/2.2.0.M2/reference/html/appendix.html#rsocket-properties).

3. Add the controller:

```java
@Controller
public class EchoController {
	@MessageMapping("/requestresponse")
	public Mono<String> service(String request) {
		return Mono.just(request);
	}
}

@SpringBootApplication
public class ServerApp {

	public static void main(String[] args) throws IOException {
		SpringApplication.run(ServerApp.class, args);
	}
}
```

This is a Spring controller that implements the request-response messaging pattern. The *@MessageMapping* annotation lets us write reactive controllers in Spring.

After we run the server application, the RSocket server starts.

4. Configure the client to use our Spring RSocket server:

To do this, we'll create a REST application that uses an RSocket client internally:

```java
@RestController
public class RestEchoController {
	@Autowired
	private RSocketRequester rSocket;

	@GetMapping(value = "/echo/{message}")
	public Publisher<String> echo(@PathVariable("message") String message) {
		return rSocket.route("requestresponse").data(message).retrieveMono(String.class);
	}
}
```

Configure *RSocketRequester.java* as follows:

```java
@Configuration
public class ClientConfiguration {
	@Bean
	public RSocket rSocket(@Value("${app.rsocket.server.port}") Integer serverPort) {
		return RSocketFactory.connect()
				.mimeType(MimeTypeUtils.APPLICATION_JSON_VALUE, MimeTypeUtils.APPLICATION_JSON_VALUE)
				.frameDecoder(PayloadDecoder.ZERO_COPY).transport(TcpClientTransport.create(serverPort)).start()
				.block();
	}

	@Bean
	RSocketRequester rSocketRequester(RSocket rSocket, RSocketStrategies rSocketStrategies) {
		return RSocketRequester.wrap(rSocket, MimeTypeUtils.APPLICATION_JSON, MimeTypeUtils.APPLICATION_JSON,
				rSocketStrategies);
	}
}
```

And that's all! We have an RSocket server using Spring WebFlux and a REST application that calls it internally.

Our application uses the request-response messaging pattern. Let's implement the others:

- Fire And Forget:

*Server:*

```java
@Controller
public class EchoController {
	@MessageMapping("/fireandforget")
	public Mono<Vood> service(String request) {
		// Do something with the request and then:
		return Mono.empty();
	}
}
```

*Client:*

```java
@RestController
public class RestEchoController {
	@Autowired
	private RSocketRequester rSocket;

	@GetMapping(value = "/echo/{message}")
	public Publisher<Void> echo(@PathVariable("message") String message) {
		return rSocket.route("requestresponse").data(message).send();
	}
}
```

- Request Stream

*Server:*
```java
@Controller
public class EchoController {
	@MessageMapping("/requeststream")
	public Flux<String> service(String request) {
		return repository.getAllByRequest(request);
	}
}
```

*Client:*
```java
@RestController
public class RestEchoController {
	@Autowired
	private RSocketRequester rSocket;

	@GetMapping(value = "/echo/{message}")
	public Publisher<String> echo(@PathVariable("message") String message) {
		return rSocket.route("requestresponse").data(message).retrieveFlux(String.class);
	}
}
```

## Conclusions

We've introduced some of RSocket's main features and shown how easy it is to implement its messaging patterns with Spring.

While writing this post, I asked myself how RSocket differs from [gRPC](https://sgitario.github.io/grpc-getting-started-for-java-developers/), since both appear to solve the same problem: enabling bidirectional communication. However, they solve it in very different ways. gRPC uses HTTP/2 and a Protocol Buffers contract to connect applications, while RSocket can operate over transports such as TCP or WebSocket. This distinction has significant implications, so we need to consider our requirements carefully.

What about integration testing and security? See [this video](https://www.youtube.com/watch?v=iSSrZoGtoSE) from Spring for more information. Testing and security still need improvement, but Spring and the wider community are making progress.

Check out the source code in [my GitHub repository](https://github.com/Sgitario/rsocket_tutorial). I also recommend [the Spring Flights RSocket project](https://github.com/bclozel/spring-flights), which includes integration tests and security.
