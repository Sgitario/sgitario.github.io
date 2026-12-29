---
layout: post
title: Java 10 New Features
date: 2019-05-20
tags: [ Java ]
---

After reviewing [the new features in Java 9](https://sgitario.github.io/java-9-new-features/), I wanted to continue my series with Java 10.

# Local-Variable Type Inference

Let's briefly recap this topic. Before Java 7, we had to declare types explicitly:

```java
Map<String, String> map = new HashMap<String, String>();
```

Then Java 7 introduced [the diamond operator](https://www.javaworld.com/article/2074080/core-java-jdk-7-the-diamond-operator.html), so we no longer had to provide the type on the right-hand side:

```java
Map<String, String> map = new HashMap<>();
```

What if we don't need to specify the type on the left-hand side? We can use [local-variable type inference](http://openjdk.java.net/jeps/286). JavaScript has supported this feature natively, and C# has had it for a long time.

```java
var map = new HashMap<String, String>();
```

It might seem unnecessary, but when working with streams, inferring the type yourself can sometimes be frustrating:

```java
var list = stream.collect(Collectors.toList());
```

# APIs for Creating Unmodifiable Collections

The Collections API added `List.copyOf`, `Set.copyOf`, and `Map.copyOf` to create unmodifiable copies:

```java
var origin = new ArrayList<Integer>();
origin.add(1);
origin.add(2);
var copy = List.copyOf(origin);
copy.add(3); // unsopported operation exception
```

The `Collectors` API was also updated to create unmodifiable collections:

```java
var list = stream.collect(Collectors.toUnmodifiableList());
```

# Parallel Full GC for G1

We already discussed G1GC, the default garbage collector since Java 9. In Java 10, it was refactored to improve worst-case latency. Read more [here](http://openjdk.java.net/jeps/307).

# Minor Changes
- New `Optional.orElseThrow()` method.
- Removal of deprecated methods.
- Removal of the `Runtime.getLocalizedInputStream` and `getLocalizedOutputStream` methods.
- Removal of `javah`.
