---
layout: post
title: gRPC Getting Started for Java Developers 
date: 2018-10-17
tags: [ gRPC, Spring, Java ]
---

[gRPC](https://grpc.io) is a high-performance RPC framework that runs over HTTP/2. It is designed to address some of the limitations of REST APIs and provide several useful features.

From my point of view, these are the major features:
- A simple interface definition language: [Proto3](https://developers.google.com/protocol-buffers/docs/proto3)
- Bidirectional streaming between clients and servers
- Automatically generated client libraries for more than 10 languages

It isn't perfect, though:
- Goodbye, JSON. The client libraries hide the binary streams, but I'll miss my simple `curl` commands.
- It isn't ready for use in web browsers yet.

# Getting Started

We'll use Maven for this project. First, add the [gRPC Maven dependencies](https://mvnrepository.com/artifact/io.grpc):

```xml
<dependencies>
    <dependency>
        <groupId>io.grpc</groupId>
        <artifactId>grpc-netty-shaded</artifactId>
        <version>1.15.1</version>
    </dependency>
    <dependency>
        <groupId>io.grpc</groupId>
        <artifactId>grpc-protobuf</artifactId>
        <version>1.15.1</version>
    </dependency>
    <dependency>
        <groupId>io.grpc</groupId>
        <artifactId>grpc-stub</artifactId>
        <version>1.15.1</version>
    </dependency>
</dependencies>
```

Then add the Protocol Buffers plugin:

```xml
<build>
    <extensions>
        <extension>
            <groupId>kr.motd.maven</groupId>
            <artifactId>os-maven-plugin</artifactId>
            <version>1.5.0.Final</version>
        </extension>
    </extensions>
    <plugins>
        <plugin>
            <groupId>org.xolstice.maven.plugins</groupId>
            <artifactId>protobuf-maven-plugin</artifactId>
            <version>0.5.1</version>
            <configuration>
                <protocArtifact>com.google.protobuf:protoc:${protoc.version}:exe:${os.detected.classifier}</protocArtifact>
                <pluginId>grpc-java</pluginId>
                <pluginArtifact>io.grpc:protoc-gen-grpc-java:${grpc.version}:exe:${os.detected.classifier}</pluginArtifact>
            </configuration>
            <executions>
                <execution>
                    <goals>
                        <goal>compile</goal>
                        <goal>compile-custom</goal>
                    </goals>
                </execution>
            </executions>
        </plugin>
    </plugins>
</build>
```

The [extension](https://github.com/trustin/os-maven-plugin) generates useful platform-specific properties for the build. The [protobuf plugin](https://www.xolstice.org/protobuf-maven-plugin/) generates Java source files from the `.proto` files.

# Lottery Service

We'll build a simple lottery service that lets anyone enter and view the list of players in real time.

## Service Definition

This is the service definition, written in [Proto3](https://developers.google.com/protocol-buffers/docs/proto3). The language is simple, but it makes the purpose of our service clear.

```java
syntax = "proto3";

option java_package = "com.sgitario.grpc.lottery";

message Empty {
}

message Player {
    string name = 1;
}

message ListPlayers {
    repeated Player players = 1;
}

service LotteryService {
    // Sign Up in the lottery
    rpc enter(Player) returns (Empty);

    // See the players joining to the lottery in live
    rpc seePlayers(Empty) returns (stream Player);

    // See the list of total players
    rpc listPlayers(Empty) returns (ListPlayers);

    // Pick a winner and end all the streaming connections
    rpc pickWinner(Empty) returns (Player);
}
```

The number next to each field in a message is its position in the final binary object. We should not change these numbers after our services are in production.

We set the Java package with the `java_package` option.

## Generating sources

Once the definition is complete, generate the source files by running:

```bash
> mvn clean verify
```

The generated sources will be in the `com.sgitario.grpc.lottery` package. The key class is `com.sgitario.grpc.lottery.LotteryServiceGrpc.LotteryServiceImplBase`, following the `{package}.{service-name}Grpc.{service-name}ImplBase` naming pattern.

## Service Implementation

We only need to extend the `LotteryServiceImplBase` class:

```java
public class LotteryService extends LotteryServiceImplBase {
    // ...
}
```

Let's implement the services in our definition. Their names are mostly self-explanatory.

- Stream players

```java
    private static Set<StreamObserver<Player>> observers = ConcurrentHashMap.newKeySet();

    @Override
    public void seePlayers(Empty request, StreamObserver<Player> responseObserver) {
        players.forEach(responseObserver::onNext);
        observers.add(responseObserver);
    }
```

This service adds the input stream to a list of observers.

- Enter

```java
    private final Set<Player> players = new HashSet<>();

    @Override
    public void enter(Player request, StreamObserver<Empty> responseObserver) {
        LOG.info("New player: " + request.getName());
        players.add(request);
        observers.forEach(o -> o.onNext(request));
        responseObserver.onNext(Empty.getDefaultInstance());
        responseObserver.onCompleted();
	}
```

This service adds the new player to a list and notifies the observer streams.

- pickWinner

```java
    @Override
    public void pickWinner(Empty request, StreamObserver<Player> responseObserver) {
        observers.forEach(o -> o.onCompleted());
        observers.clear();

        Random rnd = new Random(new Date().getTime());
        int winner = rnd.nextInt(players.size());
        Iterator<Player> it = players.iterator();
        Stream.iterate(0, i -> i + 1).limit(winner).forEach(i -> it.next());
        players.clear();
        responseObserver.onNext(it.next());
        responseObserver.onCompleted();
	}
```

This service closes the observer streams and picks a random winner.

- listPlayers

```java
    @Override
    public void listPlayers(Empty request, StreamObserver<ListPlayers> responseObserver) {
        responseObserver.onNext(ListPlayers.newBuilder().addAllPlayers(players).build());
        responseObserver.onCompleted();
	}
```

I was curious about how to represent a list in a message and what the generated source would look like. The example below shows it. I only had to add the *repeated* keyword to the definition, and the generated message and builder support a list. Easy!

### Start The Server

You can run this as a regular Java application in several ways. As a Spring user, I recommend the [Spring Boot ecosystem](https://github.com/LogNet/grpc-spring-boot-starter). For this proof of concept, the simplest option is:

```java
import io.grpc.Server;
import io.grpc.ServerBuilder;

public class LotteryServer {
    public static final int PORT = 9090;

    public static void main(String[] args) throws InterruptedException, IOException {
        Server server = ServerBuilder.forPort(PORT).addService(new LotteryService()).build();
        server.start();
        System.out.println("Lottery server at localhost:9090");
        server.awaitTermination();
    }
}
```

This is a new class that you can run as a Java application.

## Client Side

The server is up and running, but we still need a client. gRPC also generates stubs to make client development easier:

```java
public class LotteryClient {

    private final ManagedChannel channel;

    public LotteryClient() {
        channel = ManagedChannelBuilder.forAddress("localhost", LotteryServer.PORT).usePlaintext().build();
    }

    // ...
}
```

We only need the `ManagedChannelBuilder` from gRPC. Calling `usePlaintext()` tells gRPC not to encrypt messages with TLS. **Note that this disables transport security and must not be used in production.** See the [gRPC security documentation](https://github.com/grpc/grpc-java/blob/master/SECURITY.md) for more information. This is the simplest approach.

gRPC provides both blocking and asynchronous ways to invoke methods:

```java
    public LotteryServiceStub async() {
        return LotteryServiceGrpc.newStub(channel);
    }

    public LotteryServiceBlockingStub blocking() {
        return LotteryServiceGrpc.newBlockingStub(channel);
    }
```

Finally, we can start using the services:

- Stream Players

```java
LotteryClient client = new LotteryClient();
client.async().seePlayers(Empty.getDefaultInstance(), new StreamObserver<Player>() {

    @Override
    public void onCompleted() {
        System.out.println("Lottery is completed");
    }

    @Override
    public void onError(Throwable t) {
        System.out.println("Error: " + t);
    }

    @Override
    public void onNext(Player value) {
        System.out.println("New player: " + value.getName());

    }
});
```

This client uses the asynchronous API to listen for new players.

- enter

```java
LotteryClient client = new LotteryClient();
String clientName = UUID.randomUUID().toString();
client.blocking().enter(Player.newBuilder().setName(clientName).build());
```

On the other hand, this client uses the blocking API to add a player to the lottery.

# Conclusion

gRPC is straightforward to use once you understand the core concepts. It also has a large community that provides support, ideas, and tools.

One of my main concerns is troubleshooting production issues. I'm used to using `curl` and inspecting responses. Fortunately, the community provides workarounds, such as [returning JSON responses or exposing a REST-like API](https://github.com/grpc-ecosystem/grpc-gateway).

See the source code in [my GitHub project](https://github.com/Sgitario/grpc-getting-started).
