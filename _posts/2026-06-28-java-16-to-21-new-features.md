---
layout: post
title: Java 16 to 21 New Features
date: 2026-06-28
tags: [ Java ]
---

After reviewing [the new features in Java 16](https://sgitario.github.io/java-16-new-features/), let's jump to the next LTS release, [Java 21](https://openjdk.org/projects/jdk/21/). Instead of covering every intermediate release, this post focuses on the major features introduced between Java 16 and Java 21.

## [JEP 409: Sealed Classes](https://openjdk.org/jeps/409)

This feature was previewed in Java 15 and 16 and became fully supported in Java 17.

A sealed class or interface can be extended or implemented only by the types it explicitly permits:

```java
public abstract sealed class Shape permits Circle, Rectangle, Square { }

public final class Circle extends Shape { }
public final class Rectangle extends Shape { }
public final class Square extends Shape { }
```

Previously, without `permits`, any type could extend `Shape`, so exhaustive handling usually required a fallback:

```java
int area(Shape shape) {
    if (shape instanceof Circle c) {
        return ...;
    } else if (shape instanceof Rectangle r) {
        return ...;
    } else if (shape instanceof Square s) {
        return ...;
    }
    throw new IllegalArgumentException("Unknown shape: " + shape);
}
```

With sealed hierarchies, the compiler knows the full set of subtypes. This works especially well with pattern matching for `switch` (see below).

## [JEP 441: Pattern Matching for switch](https://openjdk.org/jeps/441)

Another useful improvement for everyday Java! Before Java 21, checks for multiple types usually required a chain of `if` / `else if` statements:

```java
static String formatter(Object obj) {
    String formatted = "unknown";
    if (obj instanceof Integer i) {
        formatted = String.format("int %d", i);
    } else if (obj instanceof Long l) {
        formatted = String.format("long %d", l);
    } else if (obj instanceof Double d) {
        formatted = String.format("double %f", d);
    } else if (obj instanceof String s) {
        formatted = String.format("String %s", s);
    }
    return formatted;
}
```

Now we can use patterns directly in `switch`:

```java
static String formatter(Object obj) {
    return switch (obj) {
        case Integer i -> String.format("int %d", i);
        case Long l    -> String.format("long %d", l);
        case Double d  -> String.format("double %f", d);
        case String s  -> String.format("String %s", s);
        default        -> obj.toString();
    };
}
```

We can also handle `null` inside `switch` and add guards with `when`:

```java
static void test(Object obj) {
    switch (obj) {
        case String s when s.length() > 5 -> System.out.println("Long string: " + s);
        case String s                     -> System.out.println("Short string: " + s);
        case null                         -> System.out.println("Oops, null!");
        default                           -> System.out.println("Something else");
    }
}
```

## [JEP 440: Record Patterns](https://openjdk.org/jeps/440)

Records became final in Java 16. Java 21 builds on them by letting us deconstruct records in `instanceof` and `switch`.

Previously, we had to extract components manually:

```java
record Point(int x, int y) { }

static void printSum(Object obj) {
    if (obj instanceof Point p) {
        int x = p.x();
        int y = p.y();
        System.out.println(x + y);
    }
}
```

Now we can write:

```java
static void printSum(Object obj) {
    if (obj instanceof Point(int x, int y)) {
        System.out.println(x + y);
    }
}
```

Nested deconstruction also works well with `switch`:

```java
record Point(int x, int y) { }
enum Color { RED, GREEN, BLUE }
record ColoredPoint(Point p, Color c) { }

static void printColor(Object obj) {
    if (obj instanceof ColoredPoint(Point(int x, int y), Color c)) {
        System.out.println(c + " at " + x + "," + y);
    }
}
```

## [JEP 444: Virtual Threads](https://openjdk.org/jeps/444)

This is probably the biggest runtime change in the move to Java 21.

Previously, for high concurrency with blocking I/O, we usually relied on a limited thread pool:

```java
try (var executor = Executors.newFixedThreadPool(200)) {
    for (int i = 0; i < 10_000; i++) {
        executor.submit(() -> {
            // blocking I/O
            Thread.sleep(Duration.ofSeconds(1));
            return "done";
        });
    }
}
```

Scaling further meant more platform threads, more memory, and more operational overhead.

Now we can use lightweight virtual threads:

```java
try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
    for (int i = 0; i < 10_000; i++) {
        executor.submit(() -> {
            Thread.sleep(Duration.ofSeconds(1));
            return "done";
        });
    }
}
```

We can also create one directly:

```java
Thread.startVirtualThread(() -> {
    System.out.println("Running on " + Thread.currentThread());
});
```

Virtual threads are still `Thread` instances from the API's point of view, so existing code often continues to work. The main benefit is that simple, blocking-style code can scale much better.

## [JEP 431: Sequenced Collections](https://openjdk.org/jeps/431)

Collections now share a common API for accessing the "first" and "last" elements.

Previously, the approach depended on the collection type:

```java
List<String> list = List.of("a", "b", "c");
String first = list.get(0);
String last = list.get(list.size() - 1);

Deque<String> deque = new ArrayDeque<>(list);
String firstFromDeque = deque.getFirst();
String lastFromDeque = deque.getLast();

LinkedHashSet<String> set = new LinkedHashSet<>(list);
String firstFromSet = set.iterator().next(); // no clean "last"
```

Sequenced collections provide a unified API:

```java
SequencedCollection<String> list = new ArrayList<>(List.of("a", "b", "c"));
list.getFirst(); // "a"
list.getLast();  // "c"
list.addFirst("z");
list.addLast("y");
list.reversed(); // view in reverse order
```

`SequencedSet` and `SequencedMap` provide the same functionality while preserving encounter order.

## [JEP 439: Generational ZGC](https://openjdk.org/jeps/439)

ZGC became generational in Java 21. Young objects are collected more frequently, which can reduce allocation pressure and improve throughput while preserving ZGC's low-pause behavior.

Enable it with:

``` plain
-XX:+UseZGC -XX:+ZGenerational
```

## [JEP 403: Strongly Encapsulate JDK Internals](https://openjdk.org/jeps/403)

Since Java 17, strong encapsulation of JDK internals is enabled by default. Accessing internal APIs such as `sun.misc.Unsafe` (outside supported use cases) or other `jdk.internal.*` packages is more difficult without explicit `--add-opens` flags.

If you're migrating from Java 16, check this early: dependencies that rely on deep reflection into JDK internals may need to be upgraded or run with additional JVM flags.
