---
layout: post
title: Java 14 New Features
date: 2021-08-29
tags: [ Java ]
---

After reviewing [the new features in Java 13](https://sgitario.github.io/java-13-new-features/), let's continue the series with [Java 14](https://openjdk.java.net/projects/jdk/14/).

## [JEP 361: Switch Expressions](https://openjdk.java.net/jeps/361)

Switch expressions, introduced as previews in Java 12 and 13, are now standard. In summary, we can write:

```java
int numLetters = switch (day) {
    case MONDAY, FRIDAY, SUNDAY -> 6;
    case TUESDAY                -> 7;
    case THURSDAY, SATURDAY     -> 8;
    case WEDNESDAY              -> 9;
    default      -> {
        int result = foo(day); // some function
        yield result;
    }
};
```

## [JEP 368: Text Blocks (Second Preview)](https://openjdk.java.net/jeps/368)

> This is a preview feature. To use it, pass `--enable-preview` when running Java.

Java 14 extends text blocks with two new escape sequences:

- `\`: Marks the end of a line without adding a newline character.
- `\s`: Represents a single space. It can also be used in regular strings.

Example:

```java
String text = """
{
    "name" : "Foo", \
    "surname" : "Buu" \s
}
""";
```

Additional methods:
- `String::stripIndent()`: Removes incidental whitespace from text block content.
- `String::translateEscapes()`: Translates escape sequences.
- `String::formatted(Object... args)`: Simplifies value substitution in a text block.

## [JEP 305: Pattern Matching for instanceof (Preview)](https://openjdk.java.net/jeps/305)

> This is a preview feature. To use it, pass `--enable-preview` when running Java.

Another useful improvement to the developer experience is pattern matching with `instanceof`. Previously, we had to write:

```java
if (obj instanceof String) {
    String s = (String) obj;
    // use s
}
```

Now we can write:

```java
if (obj instanceof String s) {
    // can use s here
} else {
    // can't use s here
}
```

## [JEP 359: Records (Preview)](https://openjdk.java.net/jeps/359)

> This is a preview feature. To use it, pass `--enable-preview` when running Java.

Are you tired of defining fields, getters, and setters every time you create a POJO? For example:

```java
public class Person {
    private String name;
    private int age;

    public Person(String name, int age) { 
        this.name = name;
        this.age = age;
    }

    public String getName() {
        return name;
    }

    public int getAge() {
        return age;
    }
}
```

Java 14 introduces the `record` construct to simplify this:

```java
public record Person(String name, int age) { };
```

A very nice addition, similar to a feature in Kotlin!

## [JEP 358: Helpful NullPointerExceptions](https://openjdk.java.net/jeps/358)

Suppose we have this code in production:

```java
a.b.c.i = 99;
```

When a `NullPointerException` is thrown, we might see a message like this:

``` plain
Exception in thread "main" java.lang.NullPointerException
    at Prog.main(Prog.java:5)
```

But which field is null: `a`, `b`, or `c`? The JVM now includes more helpful details. The message looks like this:

``` plain
Exception in thread "main" java.lang.NullPointerException: 
        Cannot assign field "i" because "b" is null
    at Prog.main(Prog.java:5)
```

## [JEP 349: JFR Event Streaming](https://openjdk.java.net/jeps/349)

Previously, to inspect JFR events, we had to dump the entire JFR file. Now we can read events asynchronously:

```java
try (var rs = new RecordingStream()) {
  rs.enable("jdk.CPULoad").withPeriod(Duration.ofSeconds(1));
  rs.enable("jdk.JavaMonitorEnter").withThreshold(Duration.ofMillis(10));
  rs.onEvent("jdk.CPULoad", event -> {
    System.out.println(event.getFloat("machineTotal"));
  });
  rs.onEvent("jdk.JavaMonitorEnter", event -> {
    System.out.println(event.getClass("monitorClass"));
  });
  rs.start();
}
```

## [JEP 370: Foreign-Memory Access API (Incubator)](https://openjdk.java.net/jeps/370)

Introduces an API that lets Java programs safely and efficiently access memory outside the Java heap.

This feature is really well described in [Baeldung](https://www.baeldung.com/java-foreign-memory-access).

## [JEP 345: NUMA-Aware Memory Allocation for G1](https://openjdk.java.net/jeps/345)

Improve G1 performance on large machines by implementing NUMA-aware memory allocation.

## ZGC garbage collector is now supported on [Windows](https://openjdk.java.net/jeps/365) and [macOS](https://openjdk.java.net/jeps/364)

The Z Garbage Collector (ZGC), a scalable, low-latency collector, was introduced as an experimental feature in Java 11. It initially supported only Linux/x64 and is now also supported on Windows and macOS.
