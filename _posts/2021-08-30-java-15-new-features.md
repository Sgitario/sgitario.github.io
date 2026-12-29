---
layout: post
title: Java 15 New Features
date: 2021-08-30
tags: [ Java ]
---

After reviewing [the new features in Java 14](https://sgitario.github.io/java-14-new-features/), let's continue the series with [Java 15](https://openjdk.java.net/projects/jdk/15/).

## [JEP 360: Sealed Classes (Preview)](https://openjdk.java.net/jeps/360)

> This is a preview feature. To use it, pass `--enable-preview` when running Java.

A sealed class or interface can be extended or implemented only by the types it explicitly permits:

```java
public abstract sealed class Shape permits Circle, Rectangle, Square {

    public int getCenter(Shape shape) {
        if (shape instanceof Circle) {
            return ... ((Circle)shape).center() ...
        } else if (shape instanceof Rectangle) {
            return ... ((Rectangle)shape).length() ...
        } else if (shape instanceof Square) {
            return ... ((Square)shape).side() ...
        }
    }
}
```

Previously, without a `permits` clause, we had to implement the `getCenter` method like this:

```java
int getCenter(Shape shape) {
    if (shape instanceof Circle) {
        return ... ((Circle)shape).center() ...
    } else if (shape instanceof Rectangle) {
        return ... ((Rectangle)shape).length() ...
    } else if (shape instanceof Square) {
        return ... ((Square)shape).side() ...
    }

    throw new RuntimeException("Unsupported!");
}
```

With a sealed type, we don't need to throw a runtime exception because only the three permitted shape types are allowed.

Each permitted subclass must declare a modifier:
- `sealed`: The class restricts which types can extend it.
- `final`: The class cannot be extended.
- `non-sealed`: The class remains open to extension.

Learn more about these changes at [Baeldung](https://www.baeldung.com/java-sealed-classes-interfaces).

## [JEP 384: Records (Second Preview)](https://openjdk.java.net/jeps/384)

> This is a preview feature. To use it, pass `--enable-preview` when running Java.

This feature was introduced as a preview in Java 14. In Java 15, it was enhanced to let us extend the generated class, for example, to redefine the canonical constructor:

```java
public record Person(String name, int age) { 
    Person {
        if (age < 18) {
            throw new IllegalArgumentException("Too young!");
        }
    }
};
```

## [JEP 375: Pattern Matching for instanceof (Second Preview)](https://openjdk.java.net/jeps/375)

> This is a preview feature. To use it, pass `--enable-preview` when running Java.

This feature was introduced as a preview in Java 14. Java 15 enhances it by allowing the pattern variable to be used in the combined expression:

```java
if (person instanceof Person person && person.getAge() > 23) {
    //...
}
```

## [JEP 378: Text Blocks](https://openjdk.java.net/jeps/378)

This feature was previewed in Java 13 and 14 and is now standard.
We can write multiline text like this:

```java
String text = """
{
    "name" : "Foo", \
    "surname" : "Buu" \s
}
""";
```

## [JEP 371: Hidden Classes](https://openjdk.java.net/jeps/371)

Hidden classes are intended for internal use by frameworks, for example, through reflection:

```java
import java.lang.invoke.MethodHandles;
import java.lang.reflect.Constructor;

import static java.lang.invoke.MethodHandles.Lookup.ClassOption.NESTMATE;

public class MyHiddenClass {
    public static void main(String[] args) throws Throwable {
        MethodHandles.Lookup lookup = MethodHandles.lookup();
        ClassWriter cw = GenerateClass.getClassWriter(MyHiddenClass.class);
        byte[] bytes = cw.toByteArray();

        Class<?> c = lookup.defineHiddenClass(bytes, true, NESTMATE).lookupClass();
        // ...
    }
}
```

## Garbage Collectors Promoted from Experimental to Production

- [JEP 377: ZGC: A Scalable Low-Latency Garbage Collector](https://openjdk.java.net/jeps/377).
- [JEP 379: Shenandoah: A Low-Pause-Time Garbage Collector](https://openjdk.java.net/jeps/379).
