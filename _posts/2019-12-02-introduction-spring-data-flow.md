---
layout: post
title: Introduction to Spring Cloud Data Flow
date: 2019-12-02
tags: [ Spring, DataFlow ]
---

This tutorial introduces [Spring Cloud Data Flow](https://dataflow.spring.io/), which lets us orchestrate **streaming** and **batch** data pipelines.

- What is a data pipeline?

A data pipeline is a flow that receives an event from an input, performs one or more actions, and sends the result to an output. We can combine these steps to design more sophisticated pipelines. Spring Cloud Data Flow integrates with [Spring Integration](https://spring.io/projects/spring-integration), so we can implement any [message pattern](https://www.enterpriseintegrationpatterns.com/patterns/messaging/) supported by Spring Integration.

- What is an input/output?

The input is the **Source**, the output is the **Sink**, and the **Processor** consumes the data and passes it to the output.
These components can use a RabbitMQ queue, Kafka, Amazon Kinesis, Google Pub/Sub, Azure Event Hubs, a database, or another component in the pipeline.

## Quick Overview

Let's get straight to the point. Spring Cloud Data Flow is a platform for building streaming or batch data pipelines and deploying them.

![Spring Data Flow Architecture]({{ site.url }}{{ site.baseurl }}/images/spring_data_flow_1.png)

- **Data Flow Server:** Backend for the web interface and CLI. It validates pipelines, registers JARs and Docker images, deploys batch jobs, and more.
- **Skipper Server:** Manages stream deployments, upgrades, and history.

Both servers use an RDBMS database. If none is configured, they use an in-memory H2 instance.

For more details about the architecture, see the [documentation](https://dataflow.spring.io/docs/concepts/architecture/).

## Start up

Let's start a new Spring Cloud Data Flow instance using Docker Compose. [The documentation](https://dataflow.spring.io/docs/installation/local/docker/) explains how to deploy the system with Docker. However, it uses Kafka and MySQL, while I prefer RabbitMQ and PostgreSQL. Why? Because I want to try them!

```yml
version: '3'

services:
  db:
    image: "postgres:alpine"
    container_name: "postgres"
    environment:
      - POSTGRES_USER=root
      - POSTGRES_PASSWORD=rootpw
      - POSTGRES_DB=dataflow
    ports:
      - "5432:5432"
    volumes:
      - ./dataflow-data:/var/lib/postgresql/data

  message_broker:
    image: "rabbitmq"
    container_name: "rabbitmq"
    environment:
      RABBITMQ_DEFAULT_USER: "guest"
      RABBITMQ_DEFAULT_PASS: "guest"
      RABBITMQ_DEFAULT_VHOST: "/"
    ports:
      - "15672:15672"
      - "5672:5672"
    volumes:
      - "./enabled_plugins:/etc/rabbitmq/enabled_plugins"

  dataflow-server:
    image: springcloud/spring-cloud-dataflow-server:${DATAFLOW_VERSION:?DATAFLOW_VERSION is not set!}
    container_name: dataflow-server
    ports:
      - "9393:9393"
    environment:
      - spring.cloud.dataflow.applicationProperties.stream.spring.rabbitmq.host=rabbitmq
      - spring.cloud.dataflow.applicationProperties.stream.spring.rabbitmq.port=5672
      - spring.cloud.dataflow.applicationProperties.stream.spring.rabbitmq.username=guest
      - spring.cloud.dataflow.applicationProperties.stream.spring.rabbitmq.password=guest
      - spring.cloud.skipper.client.serverUri=http://skipper-server:7577/api
      - spring.cloud.dataflow.applicationProperties.stream.management.metrics.export.prometheus.enabled=true
      - spring.cloud.dataflow.applicationProperties.stream.spring.cloud.streamapp.security.enabled=false
      - spring.cloud.dataflow.applicationProperties.stream.management.endpoints.web.exposure.include=prometheus,info,health
      - spring.cloud.dataflow.grafana-info.url=http://localhost:3000
      - SPRING_DATASOURCE_URL=jdbc:postgresql://db:5432/dataflow
      - SPRING_DATASOURCE_USERNAME=root
      - SPRING_DATASOURCE_PASSWORD=rootpw
      - SPRING_DATASOURCE_DRIVER_CLASS_NAME=org.postgresql.Driver
    depends_on:
      - message_broker
    volumes:
      - ~/.m2/repository:/root/.m2/repository
    entrypoint: "./wait-for-it.sh db:5432 -- java -jar /maven/spring-cloud-dataflow-server.jar"

  skipper-server:
    image: springcloud/spring-cloud-skipper-server:${SKIPPER_VERSION:?SKIPPER_VERSION is not set!}
    container_name: skipper
    ports:
      - "7577:7577"
      - "9000-9010:9000-9010"
      - "20000-20105:20000-20105"
    environment:
      - SPRING_CLOUD_SKIPPER_SERVER_PLATFORM_LOCAL_ACCOUNTS_DEFAULT_PORTRANGE_LOW=20000
      - SPRING_CLOUD_SKIPPER_SERVER_PLATFORM_LOCAL_ACCOUNTS_DEFAULT_PORTRANGE_HIGH=20100
      - SPRING_DATASOURCE_URL=jdbc:postgresql://db:5432/dataflow
      - SPRING_DATASOURCE_USERNAME=root
      - SPRING_DATASOURCE_PASSWORD=rootpw
      - SPRING_DATASOURCE_DRIVER_CLASS_NAME=org.postgresql.Driver
    volumes:
        - ~/.m2/repository:/root/.m2/repository
    entrypoint: "./wait-for-it.sh db:5432 -- java -Djava.security.egd=file:/dev/./urandom -jar /spring-cloud-skipper-server.jar"

  # Grafana is configured with the Prometheus datasource.
  # Use `docker exec -it prometheus /bin/sh` to logging in the container
  prometheus:
    image: springcloud/spring-cloud-dataflow-prometheus-local:${DATAFLOW_VERSION:?DATAFLOW_VERSION is not set! Use 'export DATAFLOW_VERSION=local-server-image-tag'}
    container_name: prometheus
    volumes:
      - 'scdf-targets:/etc/prometheus/'
    ports:
      - '9090:9090'
    depends_on:
      - service-discovery

  # The service-discovery container. Required for Prometheus setup only
  # Use `docker exec -it service-discovery /bin/sh` to logging the container
  service-discovery:
    image: springcloud/spring-cloud-dataflow-prometheus-service-discovery:0.0.4.RELEASE
    container_name: service-discovery
    volumes:
      - 'scdf-targets:/tmp/scdf-targets/'
    expose:
      - '8181'
    ports:
      - '8181:8181'
    environment:
      - metrics.prometheus.target.cron=0/20 * * * * *
      - metrics.prometheus.target.filePath=/tmp/scdf-targets/targets.json
      - metrics.prometheus.target.discoveryUrl=http://dataflow-server:9393/runtime/apps
      - metrics.prometheus.target.overrideIp=skipper-server
      - server.port=8181
    depends_on:
      - dataflow-server

  # Grafana SCDF Prometheus pre-built image:
  grafana:
    image: springcloud/spring-cloud-dataflow-grafana-prometheus:${DATAFLOW_VERSION:?DATAFLOW_VERSION is not set! Use 'export DATAFLOW_VERSION=local-server-image-tag'}
    container_name: grafana
    ports:
      - '3000:3000'

volumes:
  scdf-targets:
```

> **Note:** To let the local Data Flow server access our Maven repository, add the line `~/.m2/repository:/root/.m2/repository`.

This configuration uses the common *[wait-for-it.sh](https://github.com/Sgitario/springclouddataflow/blob/master/wait-for-it.sh)* script and the RabbitMQ *[enabled_plugins](https://github.com/Sgitario/springclouddataflow/blob/master/enabled_plugins)* file.
To run the Compose file, first specify the Spring Cloud Data Flow version:

```sh
export DATAFLOW_VERSION=2.2.1.RELEASE
export SKIPPER_VERSION=2.1.2.RELEASE
docker-compose up
```

Which services start when we run Docker Compose?

- Spring Data Flow Dashboard: http://localhost:9393/dashboard/#/apps
- [Grafana](https://grafana.com/): http://localhost:3000/ (the default username and password is admin/admin)
- RabbitMQ: http://localhost:15672/

## Our First Data Pipeline

Let's create an application with an HTTP POST endpoint that processes requests. Each request is sent to a queue and processed by another component. That component takes 15 to 30 seconds to process each request, then inserts a row into our database. Alternatively, we can add requests directly to the queue, for example, through the RabbitMQ dashboard.

### Create a New Spring Boot Application

Our application is a web application with Spring Cloud Stream capabilities.

- *pom.xml*:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
	xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
	xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
	<modelVersion>4.0.0</modelVersion>

	<groupId>com.sgitario.dataflow</groupId>
	<artifactId>app</artifactId>
	<version>0.0.1-SNAPSHOT</version>

	<parent>
		<groupId>org.springframework.boot</groupId>
		<artifactId>spring-boot-starter-parent</artifactId>
		<version>2.1.5.RELEASE</version>
	</parent>

	<!-- ... -->

	<dependencies>
		<dependency>
			<groupId>org.springframework.cloud</groupId>
			<artifactId>spring-cloud-starter-stream-rabbit</artifactId>
			<version>${spring.cloud.version}</version>
		</dependency>
		<dependency>
			<groupId>org.springframework.boot</groupId>
			<artifactId>spring-boot-starter-web</artifactId>
		</dependency>
		<dependency>
			<groupId>org.projectlombok</groupId>
			<artifactId>lombok</artifactId>
			<scope>provided</scope>
		</dependency>

	</dependencies>

	<!-- ... -->
</project>
```

- Source Application:

```java
@SpringBootApplication
@EnableBinding(Source.class)
public class SourceApplication {

	public static void main(String[] args) {
		SpringApplication.run(SourceApplication.class, args);
	}
}

@Validated
@RestController
@RequiredArgsConstructor
public class RestService {
	private final Source queue;

	@PostMapping("/requests/{requestId}")
	public void handleRequest(@NotNull @PathVariable("requestId") String requestId) throws InterruptedException {
		queue.output().send(MessageBuilder.withPayload(requestId).build());
	}
}
```

- Processor Application:

```java
@SpringBootApplication
@EnableBinding(Source.class)
@Slf4j
public class ProcessorApplication {

	private static final long MILLIS = 1_000l;

	@StreamListener(Processor.INPUT)
	@SendTo(Processor.OUTPUT)
	public String handleMessage(String msg) throws InterruptedException {
		log.info("Consumer {}", msg);
		ThreadLocalRandom random = ThreadLocalRandom.current();
		Thread.sleep(random.nextLong(25, 30) * MILLIS);
		log.info("Done! {}", msg);
		return msg;
	}

	public static void main(String[] args) {
		SpringApplication.run(SourceApplication.class, args);
	}
}
```

- Sink Application:

```java
@SpringBootApplication
@EnableBinding(Processor.class)
@Slf4j
public class SinkApplication {

	@StreamListener(Processor.OUTPUT)
	public void handleMessage(String msg) throws InterruptedException {
		log.info("Sink {}", msg);
	}

	public static void main(String[] args) {
		SpringApplication.run(SinkApplication.class, args);
	}
}
```

- Configure Maven to build a JAR for each component:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
	xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
	xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
	<modelVersion>4.0.0</modelVersion>

	<!-- ... -->

	<profiles>
		<profile>
			<id>source</id>
			<properties>
				<main.class>com.api.sample.restful.source.SourceApplication</main.class>
				<scope>source</scope>
			</properties>
		</profile>
		<profile>
			<id>processor</id>
			<properties>
				<main.class>com.api.sample.restful.processor.ProcessorApplication</main.class>
				<scope>processor</scope>
			</properties>
		</profile>
		<profile>
			<id>sink</id>
			<properties>
				<main.class>com.api.sample.restful.sink.SinkApplication</main.class>
				<scope>sink</scope>
			</properties>
		</profile>
	</profiles>

	<!-- ... -->

	<build>
		<plugins>
			<plugin>
				<groupId>org.springframework.boot</groupId>
				<artifactId>spring-boot-maven-plugin</artifactId>
				<executions>
					<execution>
						<id>repackage</id>
						<goals>
							<goal>repackage</goal>
						</goals>
						<configuration>
							<classifier>${scope}</classifier>
						</configuration>
					</execution>
				</executions>
			</plugin>
			<plugin>
				<groupId>org.apache.maven.plugins</groupId>
				<artifactId>maven-jar-plugin</artifactId>
				<configuration>
					<archive>
						<index>true</index>
						<manifest>
							<mainClass>${main.class}</mainClass>
						</manifest>
					</archive>
				</configuration>
			</plugin>
		</plugins>
	</build>
</project>
```

- Build the JARs:

```bash
mvn clean install -Psource
mvn clean install -Pprocessor
mvn clean install -Psink
```

The JARs are now in our Maven repository.

- Deploy the JARs to the Data Flow server.

Go to **Apps > Add Application(s)** and register each application:

| Name  | Type | Uri |
| ----- | ----- | ----- |
| source | Source | maven://com.sgitario.dataflow:app:jar:source:0.0.1-SNAPSHOT | 
| processor | Processor | maven://com.sgitario.dataflow:app:jar:processor:0.0.1-SNAPSHOT | 
| sink | Sink | maven://com.sgitario.dataflow:app:jar:sink:0.0.1-SNAPSHOT | 

- Create the stream.

Go to **Streams > Create Stream**, select the source, processor, and sink, and connect them in order.

- Deploy the stream.

![Spring Data Flow Stream]({{ site.url }}{{ site.baseurl }}/images/spring_data_flow_2.png)

We're using global properties for RabbitMQ and CPU/memory settings, along with one application property for our source.

After deployment, our stream is running.

### Command Line

We've used the Data Flow Dashboard, but we can also accomplish the same tasks with the CLI.

First, download the CLI [here](http://repo.spring.io/milestone/org/springframework/cloud/spring-cloud-dataflow-shell/1.3.0.M1/spring-cloud-dataflow-shell-1.3.0.M1.jar) and run it:

```bash
java -jar spring-cloud-dataflow-shell-1.3.0.M1.jar --dataflow.uri=localhost:9393
```

Then register the applications and create the stream:

```bash
dataflow:> app register --name source --type source --uri maven://com.sgitario.dataflow:app:jar:source:0.0.1-SNAPSHOT
dataflow:> app register --name processor --type processor --uri maven://com.sgitario.dataflow:app:jar:processor:0.0.1-SNAPSHOT
dataflow:> app register --name sink --type sink --uri maven://com.sgitario.dataflow:app:jar:sink:0.0.1-SNAPSHOT
dataflow:> stream create --name log-data --definition 'source | processor | sink'
dataflow:> stream deploy --name log-data
```

## Refactor Our Application using Data Flow capabilities

Wait, is that all? So far, we've created up to three applications to do something we previously handled in one. Is this what Spring Cloud Data Flow is for? Not really. It is designed to build streaming applications with zero code. For example, to implement the application above, we only need to import the basic components for an HTTP-to-RabbitMQ application from [here](https://dataflow.spring.io/rabbitmq-maven-latest).

![Spring Data Flow Stream]({{ site.url }}{{ site.baseurl }}/images/spring_data_flow_3.png)

When we create a stream, we'll see many new components of different types:

![Spring Data Flow Stream]({{ site.url }}{{ site.baseurl }}/images/spring_data_flow_4.png)

From here, we only need to connect two streams: (1) HTTP as the source and RabbitMQ as the sink; and (2) RabbitMQ as the source, Groovy as a processor that waits for a while, and a log as the sink. Then configure the properties accordingly.

## Conclusion

Honestly, I'm not a big fan of applications that aim to let non-technical people perform technical tasks. In the real world, and in my experience, technical people end up using these applications.

Spring Cloud Data Flow is well designed and easy to use. However, like other solutions of this kind, it may make troubleshooting more difficult in the medium to long term because it can obscure what the application is doing. Grafana can help, but it may still be harder to investigate an issue than to inspect logs or traces from an application whose behavior and location are familiar.

Another topic I haven't covered is that, besides enabling application development without code, Data Flow can deploy applications to cluster environments. I would still prefer Rancher if we need an easy-to-use dashboard, or Kubernetes.

All in all, I liked Spring Cloud Data Flow. Like other Spring solutions, it is well built and works well.
