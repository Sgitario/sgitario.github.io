---
layout: post
title: Golang Basics
date: 2020-02-13
tags: [ Golang ]
---

This is a basic introduction to some of Go's main concepts.

[Go](https://golang.org/) is an open-source programming language designed by Google. Its core concepts include:

- **Developer experience:** Go aims for simple structure and syntax, centered around functions. It uses static types and avoids implicit conversions, helping with performance and clear compiler errors (for example, when a variable is unused).
- **Types:** Integers, strings, booleans, pointers, complex numbers, and more.
- **Concurrency:** Go supports concurrency through goroutines and channels.
- **Cross-platform:** Compiled programs can run on supported operating systems.
- **Garbage collection.**
- **Naming conventions:** Exported identifiers start with a capital letter; unexported identifiers start with a lowercase letter.

## First example

*main.go:*
```go
package main

import "fmt" // printf, ... format utils

/**
* functions: func
**/ 
func main() {
	fmt.Println("Hello world")
}

```

Run:

```bash
go run main.go
```

## Eclipse integration

- Install the Go extension.
- Configure the Go preferences.

**Preferences > Go**

Directory: /usr
Eclipse GOPATH: /home/your-username/go

- Create a Go project.
- Move the file above to `src/main` (where `main` is the package name declared in the Go file).

## Build and run the binaries

```bash
go fmt main.go -- format the code
go build main.go -- build the binaries
./main -- run the binaries
```

## Functions

```go
func foo() string {
    return "word"
}

func main() { // if we don't specify a type, then it's void.
    fmt.Println(foo())
}
```

Functions can also return more than one value:

```go
func foo() string, string {
    return "hello", "world"
}
```

## Variables

Variables are declared with `var`:

```go
var Glob string // global variable

func main() { 
    var s string // local variable
    s = foo() // ... or directly: var s = foo()
    // ...  or s := foo()
}
```

## Time package

```go
import "time"
func foo() string {
	time.Sleep(time.Second) // sleep one second
	return "faa"
}
```

## Threads

```go
import "fmt"
import "time"

func f1(s string) {
    time.Sleep(time.Second)
    fmt.Println("async: " + s)
}

func main() {
    go f1("1") // 
    go f1("2") // these two calls are done in parallel
    time.Sleep(3 * time.Second)
	fmt.Println("done")
}
```

- Channels let goroutines communicate and share data.

```go
package main

import "fmt" // printf, ... format utils

func main() {
	c := make(chan string)
	go fromChannels(c)
	c <- "One" // send the data to the channel
	c <- "Two" 
    c <- "Three" 
    close(c) // close the channel: won't be more data
	fmt.Println("main function")
}

func fromChannels(c chan string) {
	for {
		local, ok := <- c // wait for the data in the channel
		if !ok { // check whether the channel is closed
			return
		}
		fmt.Println("Received from channel: " + local)
	}
}
```

Or just:

```go
func fromChannels(c chan string) {
	for local := range(c) { // wait for the data in the channel
		fmt.Println("Received from channel: " + local)
	}
	
	fmt.Println("Channel closed")
}
```
