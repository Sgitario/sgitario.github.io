---
layout: post
title: Kotlin For Java Developers
date: 2018-10-23
tags: [ Kotlin, Java ]
---

[Kotlin](https://kotlinlang.org/), created by JetBrains, addresses some of Java's pain points, such as verbosity and exception handling, while aiming to be simpler than Scala.

Kotlin is a statically typed, object-oriented language for the JVM, like Java. The two languages are interoperable, so Java code can be used from Kotlin and vice versa. Kotlin is licensed under Apache 2.0.

This tutorial compares Kotlin with Java. We'll use Java 11 and Kotlin 1.2.31.

# Basics

## Hello World!

Let's start with the basics.

Kotlin:
```kotlin
package examples.kotlin

fun main(args: Array<String>) {
    println("Hello World!")
}
```
Java:
```java
package examples.java;

public class HelloWorld {
    public static void main(String[] args) {
        System.out.println("Hello World!");
    }
}
```

## Null Safety

In Kotlin, we don't need to check for null values in every case (unless we're using a Java library). Kotlin uses the `?` character to mark nullable types.

Kotlin:
```kotlin
var file = File("myFile")
println(file?.size())
```

Java:
```java
File file = new File("myFile");
if (file != null) {
    System.out.println(file.size());
}
```

## Smart Casts

Another Kotlin feature I really like is smart casts.

Kotlin:
```kotlin
class Service {
    public fun callService() {
        // ..
    }
}

public fun myFunction(obj: Any) {
    if (obj is Service) {
        obj.callService() 
    }
}
```

Java:
```java
class Service {
    public void callService() {
        // ..
    }
}

public void myFunction(Object obj) {
    if (obj instanceof Service) {
        ((Service) obj).callService();
    }
}
```

## Singletons

Here's an implementation of the Singleton pattern in Java:

```java
public class MySingleton {
    private static MySingleton INSTANCE = null;

    private MySingleton(){}

    private synchronized static void createInstance() {
        if (INSTANCE == null) {
            INSTANCE = new MySingleton();
        }
    }

    public static MySingleton getInstance() {
        if (INSTANCE == null) createInstance();
        return INSTANCE;
    }
}
```

However, in Kotlin, we have a new type of class called *object* which is a singleton by nature:

```kotlin
object MySingleton {
    val property = 10
}

// MySingleton.property
```

## Unit vs Void

In Kotlin, `Unit` is similar to Java's `void`.

## Strings

As in Groovy, Kotlin supports string templates that interpolate variables directly.

Kotlin:
```kotlin
var name = "Jose"
var helloName = "Hello $name!"
```

Java:
```java
String name = "Jose";
String helloName = String.format("Hello %s!", name);
```

## Delegation Properties

Kotlin has a convenient feature for implementing the [delegation pattern](https://en.wikipedia.org/wiki/Delegation_pattern):

```kotlin
interface Engine {
    fun printEngine()
}

class Diesel(val power: Int) : Engine {
    override fun printEngine() { println("Diesel $power") }
}

class Car(e: Engine) : Engine by e

fun main(args: Array<String>) {
    val engine = Diesel(10)
    Car(engine).printEngine()
}
```

The `Car` class delegates the `Engine` implementation to its `e` property using `Engine by e`.

However, I think the most interesting feature is [**delegated properties**](https://kotlinlang.org/docs/reference/delegated-properties.html). We can configure a property to use a delegate:

```kotlin
import kotlin.reflect.KProperty

class EngineDelegate {
    private val speedLimit : Int = 5

    operator fun getValue(thisRef: Any?, property: KProperty<*>): String {
        return if (thisRef is HybridCar && thisRef.speed < speedLimit) "Electric" else "Gas"
    }

    operator fun setValue(thisRef: Any?, property: KProperty<*>, value: String) {
        println("$value has been manually set to '${property.name}' in $thisRef.")
    }
}

class HybridCar(var speed : Int) {
    var engine: String by EngineDelegate()
}

fun main(args: Array<String>) {
    val car = HybridCar(10)
    println(car.engine) // output: Gas
    car.speed = 2
    println(car.engine) // output: Electric
}
```

In the example above, the delegated property changes the engine's behavior based on the `speed` field of the `HybridCar` instance.

Kotlin provides three built-in delegates:

**- Lazy:**

The value is computed only on first access:

```kotlin
import kotlin.lazy

class LazyCar {
    val engine: String by lazy {
        println("computed!")
        "Gas"
    }
}
```

**- Observable:**

This delegate lets us observe changes to a property:

```kotlin
import kotlin.properties.Delegates

class SmartCar {
    var speed : Int by Delegates.observable(10, {
        prop, old, new -> println("Changed from $old to $new")
    })
}

fun main(args: Array<String>) {
    val smartCar = SmartCar()
    smartCar.speed = 10 // Output: Changed from 10 to 10
    smartCar.speed++ // Output: Changed from 10 to 11
}
```

**- Storing Properties in a Map:**

```kotlin
class SerializedCar (val map: Map<String, Any?>) {
    val speed : Int by map
    val engine : String by map
}

fun main(args: Array<String>) {
    val map = HashMap<String, Any?>()
    map.put("speed", 10)
    map.put("engine", "Gas")
    var serializedCar = SerializedCar(map)
    println("Car with engine ${serializedCar.engine} and speed ${serializedCar.speed}") // Output: Car with engine Gas and speed 10
}
```

# Functions

In Kotlin, functions can be declared at the top level and are available in their scope. In Java, methods belong to a class.

Kotlin:
```kotlin
fun sayHello(name: String) {
    println("Hello $name!")
}

fun main(args: Array<String>) {
    sayHello("Jose")
}
```

Java:
```java
public class Functions {
    public static void sayHello(String name) {
        System.out.println(String.format("Hello %s!", name));
    }

    public static void main(String[] args) {
        Functions.sayHello("Jose");
    }
}
```

## Overloading

Kotlin lets us assign default values to function parameters. This is something I had been missing in Java for a while, and it reduces the need to overload methods.

Kotlin:
```kotlin
fun doSomething(name: String, number: Int = 0, address: String = "") {
    // ..
}
```

Java:
```java
public void doSometrhing(String name) {
    doSomething(name, 0);
}

public void doSomething(String name, int number) {
    doSomething(name, number, "");
}

public void doSomething(String name, int number, String address) {
    // ..
}
```

Both code snippets are equivalent.

# Classes

In Java, classes have fields and getters and setters for those fields. In Kotlin, classes have mutable or immutable properties.

Kotlin:
```kotlin
class User(val name: String, var age: Int)

fun main(args: Array<String>) {
    var user = User("Jose", age = 32)
    user.age = 33 // This is ok, age property is a var and then mutable.
    // user.name = "Ana" This is wrong! name property is a val and then immutable.
}
```

We declare an immutable property with *val* and a mutable property with *var*. This Kotlin class is equivalent to:

Java:
```java
public class User {

    private final String name;
    private int age;

    public User(String name, int age) {
        this.name = name;
        this.age = age;
    }

    public String getName() {
        return name;
    }

    public int getAge() {
        return age;
    }

    public void setAge(int age) {
        this.age = age;
    }

    public static void main(String[] args) {
        User user = new User("Jose", 32);
        user.setAge(33);
        // user.setName() does not exist
    }
}
```

## ToString and Equals/HashCode

In Java, we often need to implement `toString`, `equals`, and `hashCode`. In Kotlin, we can use the [*data*](https://kotlinlang.org/docs/reference/data-classes.html) keyword to generate these methods.

Kotlin:
```kotlin
data class User(val name: String, var age: Int)
```

In Java, the equivalent looks like this (with `hashCode` and some other methods omitted):

```java
public class User {

    // ...

    @Override
    public boolean equals(Object o) {
        if (this == o)
            return true;
        if (o == null)
            return false;
        if (getClass() != o.getClass())
            return false;
        User user = (User) o;
        return Objects.equals(name, user.name)
                && Objects.equals(age, user.age);
    }

    @Override
    public String toString() {
        return String.format("User(name='%s', age=%s)", name, age);
    }
}
```

We can also use [Lombok](https://projectlombok.org/) in Java to generate these methods:

```java
@Data
public class User {
    // ...
}
```

## Inheritance

In Java, classes can be extended by default unless they are marked `final`. Kotlin is the opposite: classes are final by default, and we must mark a class as *open* to allow inheritance:

```kotlin
open class Car(var engine: String)

public class Ferrari: Car("diesel")
```

## Extensions

[Extensions](https://kotlinlang.org/docs/reference/extensions.html) in Kotlin work similarly to those in C# and JavaScript. They let us add custom extensions to classes or properties and group those extensions into a package.

```kotlin
package examples.kotlin

open class Office

fun Office.hasTable() = true

fun main(args: Array<String>) {
    val myOffice = Office()
    println("Office has table ${myOffice.hasTable()}") // output: Office has table yes
}
```

If we move `hasTable` into another package, we can import that package and call the extension.

# Conclusion

There are many more Kotlin topics to cover, so this post will remain a work in progress for a while. I'll add new sections as I continue learning Kotlin.

See [my GitHub repository](https://github.com/Sgitario/kotlin-for-java-developers) for a complete example.
