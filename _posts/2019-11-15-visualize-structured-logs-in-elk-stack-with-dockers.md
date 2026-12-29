---
layout: post
title: Visualize structured logs in ELK stack
date: 2019-11-15
tags: [ Design Patterns, ELK ]
---

By default, logging frameworks output traces as plain text, which tools like ELK cannot fully process. We could work around this by adapting messages with Logstash, but other tools, such as Prometheus, would need a similar workaround. If we send structured logs directly in JSON format, all these tools can benefit.

In this tutorial, we'll visualize structured logs in Kibana using the ELK stack.

## Start ELK stack

We'll use Docker Compose to start the ELK stack.

First, configure the Logstash pipeline:

- *logstash.conf*: let's listen the file system as input; and send the logs to elasticsearch as only output.

```conf
input {
    file {
        path => "/tmp/logs/*.log"
    }
}

output {
    elasticsearch {
        hosts => [ "elasticsearch:9200" ]
        index => "logback"
    }
}
```

- *docker-compose.yml*:

```yaml
version: "3"

services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:7.1.1
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
    networks:
      - logging-network

  logstash:
    image: docker.elastic.co/logstash/logstash:7.1.1
    depends_on:
      - elasticsearch
    ports:
      - 12201:12201/udp
    volumes:
      - ./logstash.conf:/usr/share/logstash/pipeline/logstash.conf:ro
      - /tmp/logs:/tmp/logs
    networks:
      - logging-network

  kibana:
    image: docker.elastic.co/kibana/kibana:7.1.1
    depends_on:
      - logstash
    ports:
      - 5601:5601
    networks:
      - logging-network

networks:
  logging-network:
    driver: bridge
```

- Run docker compose:

```bash
> docker-compose up
```

We can now view the logs in our local [Kibana instance](http://localhost:5601/app/kibana#/home?_g=()).

## Start-Up our app

The only change we need is to write the logs to the folder that Logstash is monitoring (see above).

*logback.xml*:

```xml
<appender name="FILE" class="ch.qos.logback.core.rolling.RollingFileAppender">
    <file>/tmp/logs/app.log</file>
    <encoder>
        <pattern>%d{dd MMM yyyy HH:mm:ss,SSS} %-5p [%t] %c %logger{36} - %msg%n</pattern>
    </encoder>
    <rollingPolicy class="ch.qos.logback.core.rolling.SizeAndTimeBasedRollingPolicy">
        <fileNamePattern>/tmp/logs/app.%d{yyyy-MM-dd}_%i.log</fileNamePattern>
    </rollingPolicy>
</appender>

<root level="INFO">
    <appender-ref ref="STDOUT" />
    <appender-ref ref="FILE" />
</root>
```

## Configure Kibana to visualize logs

- First, create a new index by following the [instructions here](https://www.elastic.co/guide/en/kibana/current/tutorial-define-index.html).
- Then view the logs on Kibana's **Discover** page. It should look like this:

![Kibana Logs]({{ site.url }}{{ site.baseurl }}/images/elk-json-logback-1.png)

As we can see, the logs are still plain messages rather than structured data. Let's fix that.

## Structure the Logs

With Logback and Spring, this is straightforward:

1. Add the Logstash Maven dependency to `pom.xml`:

```xml
<dependency> 
    <groupId>net.logstash.logback</groupId>
    <artifactId>logstash-logback-encoder</artifactId>
    <version>4.11</version>
</dependency>
```

2. Configure the appender to use the new Logstash encoder:

```xml
<appender name="FILE" class="ch.qos.logback.core.rolling.RollingFileAppender">
    <file>/tmp/logs/app.log</file>
    <encoder class="net.logstash.logback.encoder.LogstashEncoder"/> <!-- New encoder! -->
    <rollingPolicy
        class="ch.qos.logback.core.rolling.SizeAndTimeBasedRollingPolicy">
        <fileNamePattern>/tmp/logs/app.%d{yyyy-MM-dd}_%i.log</fileNamePattern>
    </rollingPolicy>
</appender>
```

Now we're writing logs in JSON format, and Logstash is reading them from the output file.

## Mastering Logs

If we're building a service, another well-designed framework is Zalando's [Logbook](https://github.com/zalando/logbook). It logs request and response details for both inbound calls and calls our application makes to third parties. Logbook integrates well with Spring Boot and HTTP clients such as [RestTemplate](https://docs.spring.io/spring-framework/docs/current/javadoc-api/org/springframework/web/client/RestTemplate.html), [HttpClient](https://hc.apache.org/httpcomponents-client-4.5.x/index.html), and [OkHttp](https://square.github.io/okhttp/) with minimal configuration.

```xml
<dependency>
    <groupId>org.zalando</groupId>
    <artifactId>logbook-spring-boot-starter</artifactId>
    <version>${logbook.version}</version>
</dependency>
```

The dependency above lets us trace **inbound** and **outbound** calls from our Spring Boot application. To correlate these calls, we can add [Spring Cloud Sleuth](https://spring.io/projects/spring-cloud-sleuth). Enable it by adding the dependency to `pom.xml`:

```xml
<dependency>
    <groupId>org.springframework.cloud</groupId>
    <artifactId>spring-cloud-starter-sleuth</artifactId>
</dependency>
```

This dependency adds `traceId` and correlation fields to each trace.

We can also use Logstash to add more structure to Logbook traces:

*logstash.conf*:

```conf
input {
    ...
}

filter {
    if [logger_name] == "org.zalando.logbook.Logbook" {
        json {
            source => "message"
        }
    }
}

output {
    ...
}
```

Now Kibana shows additional fields such as `http.origin`, `http.method`, and `http.request`, which are useful for troubleshooting.

## StructuredArguments: Adding new fields when logging traces

The Logstash encoder dependency provides a simple way to add fields:

```java
import static net.logstash.logback.argument.StructuredArguments.keyValue;

int size = 10;
log.info("Listing messages {}", keyValue("size", size));
```

However, this is not the only way to add custom fields. The standard approach is to use the MDC (Mapped Diagnostic Context):

```java
MDC.put("size", size);
log.info("Listing messages ");
MDC.remove("size");
```

```java
try (var ignored = MDC.putCloseable("size", size)) {
  log.info("Listing messages ");
}
```

Finally, tell the Logstash encoder to include the structured arguments in *logback.xml*:

```xml
<appender name="FILE" class="ch.qos.logback.core.rolling.RollingFileAppender">
    <file>/tmp/logs/app.log</file>
    <encoder class="net.logstash.logback.encoder.LogstashEncoder"> 
        <provider class="net.logstash.logback.composite.loggingevent.ArgumentsJsonProvider"/><!-- New! -->
    </encoder>
    <rollingPolicy
        class="ch.qos.logback.core.rolling.SizeAndTimeBasedRollingPolicy">
        <fileNamePattern>/tmp/logs/app.%d{yyyy-MM-dd}_%i.log</fileNamePattern>
    </rollingPolicy>
</appender>
```

We can now see the new field in Kibana:

![New Field]({{ site.url }}{{ site.baseurl }}/images/elk-json-logback-2.png)

**Update:** In the latest version of the Logstash encoder, you don't need to provide the provider to see MDC attributes; all fields are output by default.

## Conclusion

In this tutorial, we learned how to structure logs so they can be processed by the ELK stack and other analytics tools. However, JSON has limitations, such as message-size limits and a lack of types. [GELF](https://docs.graylog.org/en/3.1/pages/gelf.html) can help address these issues. I haven't used GELF yet, but it could be a good topic for a future post.

For the Docker files and configuration, I followed the instructions in [this repository](https://github.com/lvthillo/docker-elk). This post was also very helpful while preparing the tutorial.
