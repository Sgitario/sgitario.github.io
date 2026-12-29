---
layout: post
title: Spring Boot Admin 1.X Quick Guide
date: 2018-08-09
tags: [ Spring, Java Melody ]
---
This post explains how to set up Spring Boot Admin 1.x, based on my experience running it in a Dockerized environment.

# Context
We use several Spring Boot containers for different purposes. Each Spring Boot application connects to third-party systems. We also use [JavaMelody](https://github.com/javamelody/javamelody/wiki) to expose metrics for each service.

In test and production environments, we need to check each of these Spring Boot applications manually, and it is challenging for the support team to troubleshoot issues.

# Spring Boot Admin

Why Spring Boot Admin? It lets us monitor all our Spring Boot applications across all nodes in one place.
What can we monitor? A lot, including system and application metrics. In this article, we'll focus on *logs*, *health checks*, and *JavaMelody information*.

Let's first see how to set it up. Although Spring Boot Admin 2.x is available, we're still using Spring Boot 1.5.7, so we'll use Spring Boot Admin 1.x artifacts.

We'll also assume that all the Spring Boot applications are configured with Actuator. See the [Actuator documentation](https://docs.spring.io/spring-boot/docs/current/reference/html/production-ready-endpoints.html) for more information.

## How to Setup Spring Boot Admin Server

Let's create a new Spring Boot application using [Spring Initializr](https://start.spring.io/). Select Spring Boot 1.5.15 and the Spring Boot Admin Server dependency. The *pom.xml* file would look like this:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
	xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
	<modelVersion>4.0.0</modelVersion>

	<groupId>com.example</groupId>
	<artifactId>demo</artifactId>
	<version>0.0.1-SNAPSHOT</version>
	<packaging>jar</packaging>

	<description>Demo project for Spring Boot</description>

	<parent>
		<groupId>org.springframework.boot</groupId>
		<artifactId>spring-boot-starter-parent</artifactId>
		<version>1.5.15.RELEASE</version>
	</parent>

	<dependencies>
		<dependency>
			<groupId>de.codecentric</groupId>
			<artifactId>spring-boot-admin-starter-server</artifactId>
		</dependency>
	</dependencies>

	<dependencyManagement>
		<dependencies>
			<dependency>
				<groupId>de.codecentric</groupId>
				<artifactId>spring-boot-admin-dependencies</artifactId>
				<version>1.5.7</version>
				<type>pom</type>
				<scope>import</scope>
			</dependency>
		</dependencies>
	</dependencyManagement>

	<build>
		<plugins>
			<plugin>
				<groupId>org.springframework.boot</groupId>
				<artifactId>spring-boot-maven-plugin</artifactId>
			</plugin>
		</plugins>
	</build>
</project>
```

Enable the admin service by adding the `@EnableAdminServer` annotation to your main Java class:

```java
package com.example.demo;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

import de.codecentric.boot.admin.config.EnableAdminServer;

@SpringBootApplication
@EnableAdminServer
public class DemoApplication {

	public static void main(String[] args) {
		SpringApplication.run(DemoApplication.class, args);
	}
}
```

We can also specify a port in `application.properties`:

``` properties
server.port=8181
```

## How to Setup Spring Boot Admin Client

In your existing Spring Boot application, add the Spring Boot Admin Client dependency:

```xml
<dependency>
    <groupId>de.codecentric</groupId>
    <artifactId>spring-boot-admin-starter-client</artifactId>
    <version>1.5.7</version>
</dependency>
```

Also specify the Spring Boot Admin Server URL in the application properties:

``` properties
spring.application.name=hive-gw
spring.boot.admin.url=http://localhost:8181
```

Spring Boot Admin will group all the Spring Boot applications with the same *spring.application.name*.

## How to Set Up Spring Boot Admin in a Dockerized Environment

If your Docker containers run on the same network (for example, with `docker --net=XXX`), no additional configuration is needed. Otherwise, as in our setup, configure the Spring Boot Admin clients to use IP addresses instead of hostnames:

``` properties
spring.application.name=hive-gw
spring.boot.admin.url=http://localhost:8181

spring.boot.admin.client.prefer-ip=true
```

## How to Enable Security

There are many articles that already cover this. For example: https://codecentric.github.io/spring-boot-admin/current/#securing-spring-boot-admin

# Configuration

At this point, the Spring Boot Admin Server is running and the clients are connected. The dashboard shows only basic information, so let's customize it.

## Info Actuator

The */info* endpoint provides basic information about our application.

### How to Extend the Info Actuator

We can extend the information exposed by */info* by adding an *InfoContributor* configuration class:

```java
@Component
public class MyCustomConfiguration implements InfoContributor {

    @Override
    public void contribute(Builder builder) {
        builder.withDetail("key", "value");
    }

}
```

The */info* endpoint will then return:

```json
{
	key: "value"
}
```

### Build Info

All Spring Boot applications should include the *spring-boot-maven-plugin*. This plugin lets us expose build information:

```xml
<plugin>
	<groupId>org.springframework.boot</groupId>
	<artifactId>spring-boot-maven-plugin</artifactId>
	<executions>
		<execution>
            <id>build-info</id>
            <goals>
                <goal>build-info</goal>
            </goals>
        </execution>
	</executions>
</plugin>
```
The */info* endpoint will then return:

```json
{
	build: {
		version: "0.0.1-SNAPSHOT",
		artifact: "demo",
		name: "demo",
		group: "com.example",
		time: 1533796864000
	},
	key: "value"
}
```

## Log and LogFile Actuator

These actuators have been very helpful when troubleshooting issues because they let us enable or disable loggers at runtime to see *debug* information. However, we still had to look up logger names and send requests to the log actuator manually. Spring Boot Admin makes this easier: we can search for logger names, change log levels, and view logs in the UI.

You don't need to configure the Log actuator. To use the LogFile actuator, configure your Spring Boot client with the location of your application's log files:

``` properties
spring.application.name=hive-gw
spring.boot.admin.url=http://localhost:8181

spring.boot.admin.client.prefer-ip=true

logging.file=/opt/spring-boot/logs/hiveGateway.log
```

## Health Actuator

In real-world environments, complaints that an application isn't working are often caused by a third-party system being unavailable.

To address this, we started adding as many health checks as we needed and exposing them through the */health* actuator using the *AbstractHealthIndicator*:

```java
@Configuration
public class MyHealthCheck extends AbstractHealthIndicator {

    private final String address = "my third party address"

    @Override
    protected void doHealthCheck(Builder builder) throws Exception {
        builder.withDetail("address", address);

        URL url = new URL(address);
        HttpURLConnection connection = (HttpURLConnection) url.openConnection();
        connection.setRequestMethod("GET");
        connection.connect();

        int httpCode = connection.getResponseCode();
        builder.withDetail("response", httpCode);

        if (HttpResponseCodes.SC_OK == httpCode) {
            builder.up();
        } else {
            builder.down();
        }

    }

}
```

Spring Boot Admin reports whether a client is up or down based on the health actuator's response. This helps us monitor service health and identify where circuit breakers may be needed.

## JavaMelody

JavaMelody is a great tool. It provides many metrics about your services, including request durations and the queries your application runs. You can even view the SQL execution plan for each query, and it provides a UI for browsing this information.

The JavaMelody team developed a plugin for Spring Boot Admin 1.x that adds a custom tab for each client. To enable it, add these dependencies to the Spring Boot Admin server application:

```xml
<!-- Enable Java Melody -->
<dependency>
    <groupId>net.bull.javamelody</groupId>
    <artifactId>spring-boot-admin-server-ui-javamelody</artifactId>
    <version>1.5.7.1</version>
</dependency>
<dependency>
    <groupId>net.bull.javamelody</groupId>
    <artifactId>javamelody-core</artifactId>
    <version>1.73.1</version>
</dependency>
```

Also enable the collection server in the properties:

``` properties
server.port=8181

javamelody.collectserver.enabled=true
javamelody.init-parameters.storage-directory=/tmp/javamelody
```

# Conclusion

We configured a Spring Boot Admin application with multiple clients and demonstrated how to use actuators to extend the information displayed in the UI. We also configured JavaMelody.

Other options, such as notifications or clustering Spring Boot Admin applications, are out of scope for now.
