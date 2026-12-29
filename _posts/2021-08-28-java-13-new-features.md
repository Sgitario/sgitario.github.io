---
layout: post
title: Java 13 New Features
date: 2021-08-28
tags: [ Java ]
---

After reviewing [the new features in Java 12](https://sgitario.github.io/java-12-new-features/), let's continue the series with [Java 13](https://openjdk.java.net/projects/jdk/13/).

## [JEP 354: Switch Expressions (Second Preview)](https://openjdk.java.net/jeps/354)

> This is a preview feature. To use it, pass `--enable-preview` when running Java.

This enhancement lets us use `switch` statements as expressions. Before this, to return a value, we had to write the `switch` like this:

```java
int numLetters;
switch (day) {
    case MONDAY:
    case FRIDAY:
    case SUNDAY:
        numLetters = 6;
        break;
    case TUESDAY:
        numLetters = 7;
        break;
    case THURSDAY:
    case SATURDAY:
        numLetters = 8;
        break;
    case WEDNESDAY:
        numLetters = 9;
        break;
    default:
        throw new IllegalStateException("Wat: " + day);
}
```

Now we can write:

```java
int numLetters = switch (day) {
    case MONDAY, FRIDAY, SUNDAY -> 6;
    case TUESDAY                -> 7;
    case THURSDAY, SATURDAY     -> 8;
    case WEDNESDAY              -> 9;
};
```

What if calculating the return value requires more than one line? Then we can use the `yield` statement:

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

## [JEP 355: Text Blocks (Preview)](https://openjdk.java.net/jeps/355)

> This is a preview feature. To use it, pass `--enable-preview` when running Java.

This is another useful improvement to the developer experience. Previously, to write a multiline string containing special characters, we had to:

```java
String text = "{\r\n" + "\"name\" : \"Foo\"" + "}";
```

Now we can write text blocks using `"""`:

```java
String text = """
{
    "name" : "Foo"
}
""";
```

This is easier to read and less error-prone.

## [JEP 351: ZGC: Uncommit Unused Memory (Experimental)](https://openjdk.java.net/jeps/351)

ZGC can now return unused heap memory to the operating system.
It also supports a maximum heap size of 16 TB, up from the previous limit of 4 TB.
