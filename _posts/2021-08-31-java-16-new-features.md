---
layout: post
title: Java 16 New Features
date: 2021-08-31
tags: [ Java ]
---

After reviewing [the new features in Java 15](https://sgitario.github.io/java-15-new-features/), let's continue the series with [Java 16](https://openjdk.java.net/projects/jdk/16/).

## OpenJDK Has Moved to GitHub

The source code is now available at https://github.com/openjdk/.

## [JEP 394: Pattern Matching for instanceof](https://openjdk.java.net/jeps/394)

This feature was previewed in Java 14 and 15 and is now fully supported.
In summary, we can write:

```java
if (obj instanceof String s) {
    // can use s here
} else {
    // can't use s here
}
```

## [JEP 395: Records](https://openjdk.java.net/jeps/395)

This feature was previewed in Java 14 and 15 and is now fully supported.
We can write POJO classes like this:

```java
public record Person(String name, int age) { 
    Person {
        if (age < 18) {
            throw new IllegalArgumentException("Too young!");
        }
    }
};
```

## [JEP 390: Warnings for Value-Based Classes](https://openjdk.java.net/jeps/390)

Java can issue warnings for questionable operations on value-based classes. For example, it can warn about synchronization on such objects at compile time when the type is known, or at runtime when synchronizing on non-value-based class or interface types such as `Object`.

``` plain
Double d = 20.0;
synchronized (d) { ... } // javac warning & HotSpot warning
Object o = d;
synchronized (o) { ... } // HotSpot warning
```

## [JEP 397: Sealed Classes (Second Preview)](https://openjdk.java.net/jeps/397)

> This is a preview feature. To use it, pass `--enable-preview` when running Java.

This feature was previewed in Java 15 and has been refined in the following ways:

- Define contextual keywords, replacing the previous concepts of restricted identifiers and restricted keywords in the JLS. The sequences `sealed`, `non-sealed`, and `permits` are contextual keywords.
- As with anonymous classes and lambda expressions, local classes are not considered permitted subclasses when determining the implicit subclasses of a sealed class or interface.
- Apply stricter checks to narrowing reference conversions and casts involving sealed type hierarchies.

## Garbage Collector enhancements

- [JEP 376: ZGC: Concurrent Thread-Stack Processing](https://openjdk.java.net/jeps/376): Moves ZGC thread-stack processing from safepoints to a concurrent phase.
- [JEP 387: Elastic Metaspace](https://openjdk.java.net/jeps/387).
