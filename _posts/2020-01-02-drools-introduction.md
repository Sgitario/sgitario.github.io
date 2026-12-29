---
layout: post
title: Drools Introduction
date: 2020-01-02
tags: [ jBPM ]
---

This post introduces the basic installation and usage of [Drools](https://docs.jboss.org/drools/release/6.5.0.Final/drools-docs/html_single/).

> Drools is a Business Rules Management System (BRMS). It provides a core Business Rules Engine (BRE), a web-based authoring and rules management application (Drools Workbench), and runtime support for Decision Model and Notation (DMN) models.

— [Drools documentation](https://www.drools.org/)

## Concepts

Drools lets us write business rules in the following format:

```drl
rule R when
        $r : Result()
        $p1 : Person(name == "Jose")
        $p2 : Person(name != "Jose", age > $p1.age)
    then
        $r.setValue($p2.getName() + "is older than " + $p1.getName());
end
```

After we register business rules in Drools Workbench or a Drools server and fire an event, the [RETE](https://en.wikipedia.org/wiki/Rete_algorithm) engine selects and executes the matching rules.

## Learn by example

1. Configure the Maven dependencies in *pom.xml*:

- *drools-core*: The core runtime engine, which also contains the RETE engine. This is the only runtime dependency if you precompile rules and deploy them using `Package` or `RuleBase` objects.

```xml
<dependency>
    <groupId>org.drools</groupId>
    <artifactId>drools-core</artifactId>
    <version>7.31.0.Final</version>
</dependency>
```

- *drools-compiler*: Contains the compiler and builder components that turn rule source into executable rule bases. This is often a runtime dependency, but it is not required if you precompile your rules.

```xml
<dependency>
    <groupId>org.drools</groupId>
    <artifactId>drools-compiler</artifactId>
    <version>7.31.0.Final</version>
</dependency>
```

- *kie-ci* and *kie-api*: Let us run Drools locally and use Maven to resolve rule files and other artifacts outside the classpath.

```xml
<dependency>
    <groupId>org.kie</groupId>
    <artifactId>kie-api</artifactId>
    <version>7.31.0.Final</version>
</dependency>

<dependency>
    <groupId>org.kie</groupId>
    <artifactId>kie-ci</artifactId>
    <version>7.31.0.Final</version>
</dependency>
```

2. Create the resource folders for your rules:

```plain
src/main/resources
    | META-INF
    | rules
```

3. Create the rule and module descriptor:

- *resources/rules/older.drl*:

```drl
package rules

import com.sgitario.drools.model.Person

rule "Older" when
        $p1 : Person(name == "Jose")
        $p2 : Person(name != "Jose", age > $p1.age)
    then
        System.out.println($p2.getName() + " is older than " + $p1.getName());
end
```

- *resources/META-INF/kmodule.xml*:

```xml
<kmodule xmlns="http://www.drools.org/xsd/kmodule">
    <kbase name="rules" packages="rules">
        <ksession name="ksession-rules"/>
    </kbase>
</kmodule>
```

4. Run the application:

```java
public class App {
    public static void main(String[] args) {
        try {
            // load up the knowledge base
            KieServices ks = KieServices.Factory.get();
            KieContainer kContainer = ks.getKieClasspathContainer();
            KieSession kSession = kContainer.newKieSession("ksession-rules");

            // go !
            kSession.insert(new Person("Jose", 20));
            kSession.insert(new Person("Irene", 19));
            kSession.insert(new Person("Victor", 21));
            kSession.fireAllRules();
        } catch (Throwable t) {
            t.printStackTrace();
        }
    }
}
```

Configure the manifest in *pom.xml*:

```xml
<build>
    <plugins>
        <plugin>
            <groupId>org.apache.maven.plugins</groupId>
            <artifactId>maven-compiler-plugin</artifactId>
            <configuration>
                <source>1.8</source>
                <target>1.8</target>
            </configuration>
        </plugin>
        <plugin>
            <groupId>org.codehaus.mojo</groupId>
            <artifactId>exec-maven-plugin</artifactId>
            <version>1.4.0</version>
            <configuration>
                <mainClass>com.sgitario.drools.App</mainClass>
            </configuration>
        </plugin>
    </plugins>
</build>
```

Output:

``` bash
mvn clean package exec:java
> Victor is older than Jose
```

## Conclusions

This post is based on [this tutorial](http://www.mastertheboss.com/jboss-jbpm/drools/drools-and-maven-example-project), so thanks to its authors. We used the *Kie* dependencies for testing. To take full advantage of Drools, however, the rules should be integrated with the [Business Central Workbench](https://docs.jboss.org/drools/release/6.2.0.CR3/drools-docs/html/wb.Workbench.html). More on that in the [next post](https://sgitario.github.io/jbpm-introduction/).

The source code is available [here](https://github.com/Sgitario/drools_tutorial).
