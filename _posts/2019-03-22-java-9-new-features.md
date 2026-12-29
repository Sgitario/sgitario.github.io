---
layout: post
title: Java 9 New Features
date: 2019-03-22
tags: [ Java ]
---

This is another post about Java 9 features, even though many sites have already covered them. I like to use these posts as notebooks of useful tips and as a way to learn. No more excuses!

# Factory Methods

How often have I wanted to create an immutable list in a single call?

```java
// In Java 8:
List<Integer> list = Collections.unmodifiableList(Arrays.asList(1, 2, 3)); 

// In Java 9:
List<Integer> list = List.of(1, 2, 3); 
```

Looking at the implementation, there's nothing complicated:

```java
    static <E> List<E> of(E e1) {
        return new ImmutableCollections.List12<>(e1);
    }

    static <E> List<E> of(E e1, E e2) {
        return new ImmutableCollections.List12<>(e1, e2);
    }

    static <E> List<E> of(E e1, E e2, E e3) {
        return new ImmutableCollections.ListN<>(e1, e2, e3);
    }

    // ...
```

However, it's still an improvement. What about maps? This is where the new feature becomes especially useful:

```java
// In Java 8:
Map<String, String> auxMap = new HashMap<>();
auxMap.put("key1", "val1");
auxMap.put("key2", "val2");
Map<String, String> map = Collections.unmodifiableMap(auxMap);

// In Java 9:
Map<String, String> map = Map.of("k1", "val1", "k2", "val2"); // :)
```

The map factory methods use generics effectively to enforce the key and value types.

# Stream API Improvements

There are four new methods in the Stream API:

## - takeWhile()

The `takeWhile()` method returns elements as long as they match the predicate, then stops processing.

```java
Stream<Integer> stream = Stream.of(1,2,3,4,5);
stream.takeWhile(x -> x < 4).forEach(System.out::println);
1
2
3
```

It behaves differently for Ordered and Unordered Streams. **So, pay attention if the collection is not sorted:**

```java
Stream<Integer> stream = Stream.of(1,5,3,4,2);
stream.takeWhile(x -> x < 4).forEach(System.out::println);
1
```

## - dropWhile()

The `dropWhile()` method skips elements while they match the predicate, then returns the remaining elements.

```java
Stream<Integer> stream = Stream.of(1,2,3,4,5);
stream.dropWhile(x -> x < 3).forEach(System.out::println);
3
4
5
```

It behaves differently for Ordered and Unordered Streams. **So, pay attention if the collection is not sorted:**

```java
Stream<Integer> stream = Stream.of(1,5,3,4,2);
stream.dropWhile(x -> x < 3).forEach(System.out::println);
5
3
4
2
```

## - iterate()

This overload of `iterate()` can replace some *for* loops:

```java
IntStream.iterate(0, x -> x < 3, x -> x++).forEach(System.out::println);
0
1
2
```

## - ofNullable()

This method returns a sequential stream containing zero or one element:

```java
Stream<Integer> s = Stream.ofNullable(1);
s.forEach(System.out::println);
1
```

# Reactive Streams

Another important Java 9 feature is native support for reactive streams. Previously, we needed libraries such as [RxJava](https://github.com/ReactiveX/RxJava) or [Akka](https://doc.akka.io/docs/akka/2.5.3/scala/stream/stream-flows-and-basics.html).

This is a natural evolution of the Java 8 Stream API. Previously, streams were tied to the place where they were used; now, we can publish and subscribe to streams in a decoupled way:

```java
// Create Publisher
SubmissionPublisher<Person> publisher = new SubmissionPublisher<>();

// Register Subscriber
MySubscriber subs = new MySubscriber();
publisher.subscribe(subs);

publisher.submit(new Person()); // subs is invoked here asynced

// close the Publisher
publisher.close();
```

For a clear explanation of the topic, see [this article](https://www.journaldev.com/20723/java-9-reactive-streams).

# New HTTP 2 Client

Java 9 finally embraces the [HTTP/2 protocol](https://es.wikipedia.org/wiki/HTTP/2) which supports:
- Multiple requests over a single TCP connection
- Data compression of HTTP headers
- WebSockets: Server Push
- ... and more

Here's an example:

```java
HttpClient httpClient = HttpClient.newHttpClient(); //Create a HttpClient
HttpRequest request = HttpRequest.newBuilder()
    .uri(new URI("https://www.google.com"))
    .version(HttpClient.Version.HTTP_2)
    .GET()
    .build();
HttpResponse<String> response = httpClient
    .send(request, HttpResponse.BodyHandler.asString()); // sync

CompletableFuture<String> httpResponse = httpClient
    .sendAsync(request, HttpResponse.BodyHandler.asString()); // async
```

Find more examples [here](https://www.baeldung.com/java-9-http-client).

# Private Methods in Interfaces

We can now declare private methods in interfaces. I wouldn't call this Java 9's most useful feature, and the following example may not be a best practice. Still, let's see how Java 8 default methods and Java 9 private methods can work together:

```java
public interface Person {
		
		Eye buildEye();
		
		private int getNumberOfEyes() {
			return 2;
		}
		
		public default List<Eye> buildEyes() {
			return IntStream.range(0, getNumberOfEyes()).mapToObj(i -> buildEye()).collect(Collectors.toList());
		}
	}
	
	public class SpanishPerson implements Person {

		//getNumberOfEyes();  -> not found here as expected
		
		@Override
		public Eye buildEye() {
			
			return new Eye();
		}
		
	}
```

I'm not sure whether this is a good example, but I couldn't find a better one.

# Process API Improvements

Java 9 introduced a new API for managing processes in an OS-agnostic way. Here's an example of starting a new Java process:

```java
ProcessBuilder pb = new ProcessBuilder("java");
Process p = pb.start();
System.out.printf("Process ID : %s%n", p.pid());
```

On Windows, we could start Notepad like this:

```java
ProcessBuilder pb = new ProcessBuilder("notepad.exe");
Process p = pb.start();
System.out.printf("Process ID : %s%n", p.pid());
```

What information can we get about the process above?

```java
ProcessHandle.Info info = p.info();
```

How can we get information about the current process?

```java
ProcessHandle.Info info = ProcessHandle.current();
```

What about another running process?

```java
ProcessHandle.allProcesses().filter(aFilter()).findOne();
```

And this is the information we can display or use:

| Info Field  | Description |
| ------------- | ------------- |
| info.command() | The executable path |
| info.commandLine() | The process's command line |
| info.startInstant() | The process start time |
| info.totalCpuDuration() | The process's accumulated CPU time |
| info.arguments() | An array of the process's arguments |
| info.user() | The process owner |

# New Default Garbage Collector: G1GC

The default garbage collector changed from [ParallelGC](https://docs.oracle.com/javase/8/docs/technotes/guides/vm/gctuning/parallel.html) to [G1GC](https://www.oracle.com/technetwork/articles/java/g1gc-1984535.html). What is the difference between them?

In summary, ParallelGC aims to maximize throughput by doing less work while the application is running. When garbage collection is triggered—because memory is exhausted or usage crosses a configured threshold—the collector scans memory and may pause application threads for longer periods (a "stop-the-world" pause). G1GC performs shorter, incremental collection and management tasks, organizing objects into regions. When collection is needed, it can focus on selected regions to reduce the time application threads are paused.

# Try With Resources Improvement

In Java 7, we can automatically close any instance that implements `Closeable` in a try-with-resources statement:

```java
try (BufferedReader reader = new BufferedReader(...)) {
    // ...
}

// ready will be automatically closed outside of the try.
```

However, this didn't work if the instance was created before the `try` statement:

```java
BufferedReader reader = new BufferedReader(...);
try (reader) {
    // ... This only works in Java 9!
}
```

# CompletableFuture API Improvements

The `CompletableFuture` API now includes methods for delaying execution and setting timeouts. Here's an example:

```java
Executor exe = CompletableFuture.delayedExecutor(50L, TimeUnit.SECONDS);
```

This executor submits a task after a 50-second delay.

Learn more about this topic [here](https://www.baeldung.com/java-9-completablefuture).

# Stack Walking API

This API lets us inspect the callers on a thread's stack:

```java
StackWalker walker = StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
System.out.println(walker.getCallerClass()); // single caller class
walker.walk(...); // loop through the stack frames
```

# Java 9 Module System

Here we are: the module system. It has not been widely adopted by the community. Why would a Java developer need it? In my opinion, most application developers don't need to work directly with modules. However, it provides a low-level feature that can help tools such as Maven and Gradle build smaller, more compact Java applications.

Learn more about this feature [here](https://www.journaldev.com/13106/java-9-modules).

# Extra

There are many more features, such as JShell and changes to Strings, that we haven't covered. As I said in the introduction, I use these posts as a notebook. I'll write about the other features if I use them in the future.
