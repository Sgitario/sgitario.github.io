---
layout: post
title: Java 21 to 25 New Features
date: 2026-07-28
tags: [ Java ]
---

After reviewing [the jump from Java 16 to 21](https://sgitario.github.io/java-16-to-21-new-features/), let's continue with the next LTS release: [Java 25](https://openjdk.org/projects/jdk/25/). As in the previous post, we'll cover the major features introduced between Java 21 and Java 25, along with some runtime context.

## [JEP 456: Unnamed Variables & Patterns](https://openjdk.org/jeps/456)

This small change can improve readability. When a variable must be declared but is never used, we can name it `_`.

Previously, unused variables could make the code noisy:

```java
int count = 0;
for (Order order : orders) {
    count++; // order is unused
}

try {
    int number = Integer.parseInt(s);
} catch (NumberFormatException ex) {
    return -1; // ex is unused
}

if (obj instanceof Point p) {
    // only care that it is a Point
}
```

Now we can write:

```java
int count = 0;
for (Order _ : orders) {
    count++;
}

try {
    int number = Integer.parseInt(s);
} catch (NumberFormatException _) {
    return -1;
}

if (obj instanceof Point(_)) {
    // only care that it is a Point
}
```

This also works well with record patterns when we care about only some components:

```java
if (obj instanceof Point(_, int y)) {
    System.out.println("y = " + y);
}
```

## [JEP 454: Foreign Function & Memory API](https://openjdk.org/jeps/454)

The Foreign Function & Memory API is now out of preview and incubator status; it was finalized in Java 22.

Previously, interoperating with native code usually meant JNI boilerplate or unsafe off-heap techniques. Now we can allocate off-heap memory and call native functions through a safer Java API.

Example allocating and writing off-heap memory:

```java
try (Arena arena = Arena.ofConfined()) {
    MemorySegment segment = arena.allocate(100);
    segment.set(ValueLayout.JAVA_INT, 0, 42);
    int value = segment.get(ValueLayout.JAVA_INT, 0);
    System.out.println(value); // 42
}
```

Calling a native function (simplified):

```java
Linker linker = Linker.nativeLinker();
SymbolLookup stdlib = linker.defaultLookup();
MethodHandle strlen = linker.downcallHandle(
        stdlib.find("strlen").orElseThrow(),
        FunctionDescriptor.of(ValueLayout.JAVA_LONG, ValueLayout.ADDRESS)
);

try (Arena arena = Arena.ofConfined()) {
    MemorySegment cString = arena.allocateFrom("Hello");
    long len = (long) strlen.invokeExact(cString);
    System.out.println(len); // 5
}
```

Frameworks will likely use this feature extensively, but it is also useful when you need precise native interop without writing extensive JNI code.

## [JEP 485: Stream Gatherers](https://openjdk.org/jeps/485)

Collectors provide extensible *terminal* operations. Gatherers bring the same idea to *intermediate* operations.

Previously, some transformations were awkward with the fixed Stream API. For example, grouping elements into fixed-size windows required manual loops or custom collectors that felt unnatural as intermediate operations.

Now we can write:

```java
List<List<Integer>> windows =
    Stream.of(1, 2, 3, 4, 5, 6, 7, 8, 9)
          .gather(Gatherers.windowFixed(3))
          .toList();
// [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
```

For sliding windows:

```java
List<List<Integer>> sliding =
    Stream.of(1, 2, 3, 4, 5)
          .gather(Gatherers.windowSliding(2))
          .toList();
// [[1, 2], [2, 3], [3, 4], [4, 5]]
```

Built-in gatherers include `fold`, `scan`, `windowFixed`, and `windowSliding`. We can also implement custom gatherers.

## [JEP 513: Flexible Constructor Bodies](https://openjdk.org/jeps/513)

For years, the first statement in a constructor had to be `super(...)` or `this(...)`. This often forced us to perform validation after an expensive superclass constructor.

Previously:

```java
class Employee extends Person {
    String officeID;

    Employee(String name, int age, String officeID) {
        super(name, age); // may do unnecessary work
        if (age < 18 || age > 67) {
            throw new IllegalArgumentException("invalid age");
        }
        this.officeID = officeID;
    }
}
```

Now we can validate and even initialize fields before calling `super`:

```java
class Employee extends Person {
    String officeID;

    Employee(String name, int age, String officeID) {
        if (age < 18 || age > 67) {
            throw new IllegalArgumentException("invalid age");
        }
        this.officeID = officeID;
        super(name, age);
    }
}
```

I really like this feature: constructors can now read in the order we naturally think about them.

## [JEP 511: Module Import Declarations](https://openjdk.org/jeps/511)

Tired of importing many `java.util` classes at the top of every file?

Previously:

```java
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;
import java.util.stream.Stream;

Map<String, String> m =
    Stream.of("apple", "berry", "citrus")
          .collect(Collectors.toMap(
                  s -> s.substring(0, 1).toUpperCase(),
                  Function.identity()));
```

Now we can import an entire module:

```java
import module java.base;

Map<String, String> m =
    Stream.of("apple", "berry", "citrus")
          .collect(Collectors.toMap(
                  s -> s.substring(0, 1).toUpperCase(),
                  Function.identity()));
```

`import module java.base;` makes the module's exported packages available on demand. If names conflict (such as `Date` or `List`), resolve them with a regular single-type import.

## [JEP 512: Compact Source Files and Instance Main Methods](https://openjdk.org/jeps/512)

Java now offers a simpler starting point for small programs.

Previously, even a Hello World program required some boilerplate:

```java
public class HelloWorld {
    public static void main(String[] args) {
        System.out.println("Hello, World!");
    }
}
```

Now we can simply write:

```java
void main() {
    IO.println("Hello, World!");
}
```

Or keep an explicit class with a simpler `main` method:

```java
class HelloWorld {
    void main() {
        IO.println("Hello, World!");
    }
}
```

Compact source files also automatically import useful APIs from `java.base`, making prototyping simpler.

## [JEP 506: Scoped Values](https://openjdk.org/jeps/506)

Scoped values are a modern alternative to many `ThreadLocal` use cases, especially when using virtual threads.

Previously, sharing mostly immutable context per request often looked like this:

```java
static final ThreadLocal<String> USER = new ThreadLocal<>();

static void handle(String user) {
    USER.set(user);
    try {
        process();
    } finally {
        USER.remove(); // easy to forget!
    }
}

static void process() {
    System.out.println(USER.get());
}
```

With scoped values:

```java
static final ScopedValue<String> USER = ScopedValue.newInstance();

static void handle(String user) {
    ScopedValue.where(USER, user).run(() -> process());
}

static void process() {
    System.out.println(USER.get());
}
```

The binding is immutable for the call's dynamic scope and is cleaned up automatically. Scoped values also work well with structured concurrency and virtual threads.

## [JEP 505: Structured Concurrency (Fifth Preview)](https://openjdk.org/jeps/505)

> This is a preview feature. To use it, pass `--enable-preview` when running Java.

Structured concurrency is still evolving, but the core idea is useful: treat related concurrent tasks as a single unit of work.

Previously, it was easy to mishandle cancellation and errors when using executors for fan-out/fan-in:

```java
Future<String> user = executor.submit(() -> findUser());
Future<Integer> order = executor.submit(() -> fetchOrder());
String result = user.get() + ":" + order.get();
```

With structured concurrency, child tasks run within a clearly defined scope:

```java
try (var scope = StructuredTaskScope.open()) {
    Subtask<String> user = scope.fork(() -> findUser());
    Subtask<Integer> order = scope.fork(() -> fetchOrder());

    scope.join();

    return user.get() + ":" + order.get();
}
```

The API may change while it remains in preview, but this programming model is worth watching alongside virtual threads and scoped values.

## Runtime and JVM highlights

### [JEP 491: Synchronize Virtual Threads without Pinning](https://openjdk.org/jeps/491)

In Java 24, virtual threads blocked inside `synchronized` no longer pin their carrier platform thread in most cases. This removes one of the biggest practical pitfalls when adopting virtual threads in codebases that still use intrinsic locks.

### [JEP 519: Compact Object Headers](https://openjdk.org/jeps/519)

Object headers become smaller, which can noticeably reduce heap usage (often by 10–20%, depending on the workload) and reduce GC pressure. Enable this feature when it's available for your build and platform:

``` plain
-XX:+UseCompactObjectHeaders
```

### [JEP 521: Generational Shenandoah](https://openjdk.org/jeps/521)

Shenandoah also gains a generational mode as a final feature in Java 25. It improves throughput for many allocation-heavy workloads while maintaining short pauses.

``` plain
-XX:+UseShenandoahGC -XX:ShenandoahGCMode=generational
```
