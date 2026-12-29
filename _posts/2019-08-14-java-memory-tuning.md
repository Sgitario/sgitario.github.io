---
layout: post
title: Java Application Performance and Memory Management
date: 2019-08-14
tags: [ Java ]
---

Performance considerations include:
- Memory constraints
- Application speed

`-XX` denotes an advanced option. A `+` enables a feature, and a `-` disables it. Feature names are capitalized.

-XX:+PrintCompilation: Shows compilation details.

The higher the compilation level, the more optimized the code will be.

-XX:+UnlockDiagnosticVMOptions -XX:+LogCompilation: Writes detailed compilation information to a file.

-XX:+PrintCodeCache: Shows the size of the code cache.
To configure the code cache, use:
	-XX:InitialCodeCacheSize
	-XX:ReservedCodeCacheSize
	-XX:CodeCacheExpansionSize

-XX:CompileThreshold: Number of times a method must be invoked before it is compiled.
-XX:CICompilerCount: Number of threads used for native compilation.

## 32 bit vs 64 bit

If an application needs more than 4 GB of memory or uses many `long` or `double` values, use a 64-bit JVM.

What does the `-client` flag do? Other flags include `-server` and `-d64`.

## Useful commands

- jps

Lists running Java commands and their process IDs.

- jinfo -flag [A FLAG] [ID]

Shows the value of a flag for a running Java process.

# Memory

The JVM uses three main memory areas:
- **Stacks:** Each thread has a stack, an efficient last-in, first-out data structure managed by the JVM. Stacks hold local primitive values and references.
- **Heap:** Stores objects and other complex data types.
- **Method area:** Stores class-level data.

## Memory Leaks

A memory leak occurs when an application no longer uses an object, but the garbage collector cannot remove it because it is still referenced. As a result, the application consumes more and more resources, which can eventually lead to an `OutOfMemoryError`.

- **Soft leaks:** Objects remain referenced after they are no longer needed.

## Generate Heap Dump

```bash
-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=somepath
```

# JVM Tuning - Flags

## String pool tuning
- -XX:+PrintStringTableStatistics
- -XX:StringTableSize=120121 (a prime number)

# Garbage Collection

- **Mark-and-sweep algorithm:** Stops the world while it collects garbage.
- **Generational garbage collection:** Most objects are short-lived; objects that survive are more likely to live longer. The heap is divided into young and old generations.
