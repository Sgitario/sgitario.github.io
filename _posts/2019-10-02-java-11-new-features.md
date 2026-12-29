---
layout: post
title: Java 11 New Features
date: 2019-10-02
tags: [ Java ]
---

After reviewing [the new features in Java 10](https://sgitario.github.io/java-10-new-features/), I wanted to continue my series with [Java 11](https://openjdk.java.net/projects/jdk/11/).

## New String Methods

| New Method | Example |
| ------------- | ------------- |
| isBlank() | "".isBlank() == true // " ".isBlank() == true // "something".isBlank() == false |
| lines() | "Hello\nWorld".lines().collect(Collectors.toList()) == ["Hello", "World"] |
| repeat(times) | "a".repeat(4) == "aaaa" |
| stripLeading() | "    str".stripLeading() == "str" |
| stripTrailing() | `"str    ".stripTrailing().equals("str")` |
| strip() | `"    str    ".strip().equals("str")` |

## New File Methods

| New Method | Example |
| ------------- | ------------- |
| Files.writeString(path, str) | Files.writeString(Path.of("my.txt"), "Hello World") |
| Files.readString(path) | `Files.readString(Path.of("my.txt")).equals("Hello World")` |
| Files.isSameFile(path, path) | Files.isSameFile(Path.of("my.txt"), Path.of("my.txt")) == true |

## Pattern Methods

- `asMatchPredicate()`: Creates a predicate that checks whether an input sequence matches the pattern.

```java
var str = Pattern.compile("myPattern").asMatchPredicate();
str.test("myPattern"); // returns true
str.test("aba"); // returns false
```

## [JEP 181: Nest-Based Access Control](https://openjdk.java.net/jeps/181)

This feature lets nested classes access private members of their enclosing classes without relying on synthetic accessor methods:

```java
public class Main {
 
    public void myPublic() {
    }
 
    private void myPrivate() {
    }
 
    class Nested {
 
        public void nestedPublic() {
            myPrivate();
        }
    }
}
```

Before Java 11, the compiler generated synthetic accessors to support this kind of access. Java 11 introduced nest-based access control, allowing classes in the same nest to access one another's private members directly.

## [JEP 315: Improve Aarch64 Intrinsics](https://openjdk.java.net/jeps/315)

Specialized CPU-specific code patterns can improve application and benchmark performance on AArch64 processors. These include operations such as `String::compareTo`, `String::indexOf`, `StringCoding::hasNegatives`, `Arrays::equals`, `StringUTF16::compress`, `StringLatin1::inflate`, and various checksum calculations.

## [JEP 318: Epsilon: A No-Op Garbage Collector](https://openjdk.java.net/jeps/318)

This garbage collector handles memory allocation but does not reclaim memory. Once the Java heap is exhausted, the JVM shuts down.

Epsilon is intended for performance testing, memory-pressure testing, and measuring latency without garbage-collection pauses. It can help us identify performance issues caused by memory reclamation and determine whether increasing the heap size at startup would help.

## [JEP 320: Remove the Java EE and CORBA Modules](https://openjdk.java.net/jeps/320)

Java 11 removed the Java EE and CORBA modules from the Java SE Platform and the JDK. They had been deprecated in Java SE 9 with the intention of removing them in a future release. The removed modules include `java.xml.ws`, `java.xml.ws.annotation`, `jdk.xml.ws`, `java.xml.bind`, and `jdk.xml.bind`. Removed tools include `wsgen`, `wsimport`, `schemagen`, `xjc`, and `servertool`.

## [JEP 321: HTTP Client (Standard)](https://openjdk.java.net/jeps/321)

The HTTP Client API, incubated in Java 9 and 10, became a standard API in the `java.net.http` module. It supports HTTP/1.1, HTTP/2, and WebSocket through the `HttpClient`, `HttpRequest`, `HttpResponse`, and `WebSocket` types, with both synchronous and asynchronous operations.

We already introduced this API in [the Java 9 new features post](https://sgitario.github.io/java-9-new-features/).

## [JEP 323: Local-Variable Syntax for Lambda Parameters](https://openjdk.java.net/jeps/323)

We can use `var` to declare lambda parameters. This syntax was available in Java 8 but was removed in Java 10.

```java
BiFunction<Integer, Integer, Integer> sum = (var s1, var s2) -> s1 + s2;
System.out.println(sum.apply(1, 2));
```

We can use `var` in a lambda expression to add annotations such as `@NotNull` or `@Nullable`. Note that we must either declare the type for every parameter or use `var` for all of them.

## [JEP 330: Launch Single-File Source-Code Programs](https://openjdk.java.net/jeps/330)

We can now launch Java programs directly from their source files:

```bash
java Program.java
```

For example, `Program.java` could contain:

```java
public class Program {
	public static void main(String args[]) {
		System.out.println("Hello 330: Launch Single-File Source-Code Programs");
	}
}
```

## [JEP 328: Flight Recorder (JFR)](https://openjdk.java.net/jeps/328)

Java includes a mechanism for producing and consuming events to collect diagnostic and profiling data. Here's an example with a producer that records messages and a consumer that listens for them:

```java
@Label("Number of messages")
@Description("Track the number of messages sent")
public class FlightRecorderProducerMain extends Event {
	@Label("message")
	String message;

	public static void main(String[] args) throws Exception {
		for (int i = 0; i < 10; i++) {
			final FlightRecorderProducerMain j = new FlightRecorderProducerMain();
			j.message = String.valueOf(i);
			j.commit();
		}
	}
}
```

Here's the producer and how to run the application:

```bash
java -XX:StartFlightRecording=filename=recording.jfr FlightRecorderProducerMain.java
```

Here's the consumer:

```java
public class FlightRecorderConsumerMain {

	public static void main(String[] args) throws Exception {
		Path p = Paths.get("recording.jfr");
		for (RecordedEvent e : RecordingFile.readAllEvents(p)) {
			final List<ValueDescriptor> lvd = e.getFields();
			for (ValueDescriptor vd : lvd) {
				System.out.println(vd.getLabel() + "=" + e.getValue(vd.getName()));
			}
		}

	}
}
```

When we run the consumer, we'll see the messages:

```java
java FlightRecorderConsumerMain.java
```

There's much more to this feature. For more information, see [this Baeldung post](https://www.baeldung.com/java-flight-recorder-monitoring), which, as usual, provides helpful information.

## [JEP 332: Transport Layer Security (TLS) 1.3](https://openjdk.java.net/jeps/332)

TLS 1.3 is now supported, but 0-RTT data, post-handshake authentication, and Signed Certificate Timestamps (SCT, RFC 6962) are not supported.

## [JEP 333: ZGC: A Scalable Low-Latency Garbage Collector (Experimental)](https://openjdk.java.net/jeps/333)

The Z Garbage Collector (ZGC) is a scalable, low-latency garbage collector.

- GC pause times should not exceed 10 ms.
- Handle heaps ranging from a few hundred megabytes to many terabytes.
- Reduce application throughput by no more than 15% compared with G1.
- Provide a foundation for future GC features and optimizations using colored pointers and load barriers.
- **Initial supported platform:** Linux/x64.
