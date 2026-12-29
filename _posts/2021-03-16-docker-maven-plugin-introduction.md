---
layout: post
title: Docker Maven Plugin Introduction
date: 2021-03-16
tags: [ Maven ]
---

Most services need to integrate with other services or third-party components such as databases. For example, a service might need a database to store or retrieve books. How can we verify the service logic? In this post, we'll use the [Docker Maven plugin](https://github.com/fabric8io/docker-maven-plugin) to start third-party services and integrate them with our tests.

We want to avoid manual verification and testing. Instead, we want test coverage that verifies our logic and helps prevent regressions.

## Why Integration Tests?

There are several testing strategies, including unit and integration testing:
- **Unit testing:** Verifies behavior at the method level. These tests are typically named `*Test.java` and run with the [Maven Surefire plugin](https://maven.apache.org/surefire/maven-surefire-plugin/).
- **Integration testing:** Verifies behavior at the service level, including interactions with third-party systems. These tests are typically named `*IT.java` and run with the [Maven Failsafe plugin](https://maven.apache.org/surefire/maven-failsafe-plugin/).

The difference is straightforward: unit tests verify behavior at the method level, and we can use mocks. Integration tests verify services, so we should make them realistic enough to ensure that our services work correctly with third-party systems.

Why is this distinction important? Separating concerns is good testing practice, and the Surefire and Failsafe Maven plugins are designed for different purposes, as we'll see next.

## Docker Maven Plugin

If `pom.xml` does not already include the Failsafe plugin, let's add it:

```xml
<build>
    <plugins>
        <plugin>
            <artifactId>maven-failsafe-plugin</artifactId>
            <executions>
                <execution>
                    <goals>
                        <goal>integration-test</goal>
                        <goal>verify</goal>
                    </goals>
                </execution>
            </executions>
        </plugin>
    </plugins>
</build>
```

Now add the Docker Maven plugin to `pom.xml`:

```xml
<build>
    <plugins>
        <plugin> <!-- maven-failsafe-plugin --> </plugin>
        <plugin>
            <groupId>io.fabric8</groupId>
            <artifactId>docker-maven-plugin</artifactId>
            <configuration>
                <images>
                    <!-- ... -->
                </images>
            </configuration>
            <executions>
                <execution>
                    <id>docker-start</id>
                    <phase>pre-integration-test</phase>
                    <goals>
                        <goal>start</goal>
                    </goals>
                </execution>
                <execution>
                    <id>docker-stop</id>
                    <phase>post-integration-test</phase>
                    <goals>
                        <goal>stop</goal>
                    </goals>
                </execution>
            </executions>
        </plugin>
    </plugins>
</build>
```

The Failsafe Maven plugin provides hooks before and after integration tests through `pre-integration-test` and `post-integration-test`. Here, we're configuring it to start the images before the tests and stop them afterward, regardless of the test results, so no containers remain running.

Under the `images` field, we configure the third-party systems or services to run in Docker. We'll see some examples later.

### Update Properties from Maven to Tests

Suppose the image starts and listens on `localhost:5555`. How can we configure our integration tests to use that port? Maven makes this simple with the resources plugin:

```xml
<properties>
    <!--Property from docker-maven-plugin -->
    <service.port>5555</service.port>
</properties>
<build>
    <testResources>
        <testResource>
            <directory>src/test/resources</directory>
            <filtering>true</filtering>
        </testResource>
    </testResources>
    <plugins>
        <plugin> <!-- maven-failsafe-plugin --> </plugin>
        <plugin> <!-- docker-maven-plugin --> </plugin>
    </plugins>
</build>
```

Add this property to the service's `application.properties`:

```prop
database.url=localhost:${service.port}
```

Maven will automatically replace `${service.port}` with `5555`.

### Using Random Ports

To avoid port conflicts, it's good practice to use random ports. We can do this with the `build-helper-maven-plugin`:

```xml
<build>
    <testResources> <!-- see above section --> </testResources>
    <plugins>
        <plugin>
            <groupId>org.codehaus.mojo</groupId>
            <artifactId>build-helper-maven-plugin</artifactId>
            <executions>
                <execution>
                    <id>reserve-network-port</id>
                    <goals>
                        <goal>reserve-network-port</goal>
                    </goals>
                    <phase>process-resources</phase>
                    <configuration>
                        <portNames>
                            <portName>service.port</portName>
                        </portNames>
                    </configuration>
                </execution>
            </executions>
        </plugin>
        <plugin> <!-- maven-failsafe-plugin --> </plugin>
        <plugin>
            <groupId>io.fabric8</groupId>
            <artifactId>docker-maven-plugin</artifactId>
            <configuration>
                <images>
                    <image>
                        <name>${my.service.image}</name>
                        <alias>my-service</alias>
                        <run>
                            <ports>
                                <port>service.port:5555</port>
                            </ports>
                            <wait> <!-- ... --> </wait>
                        </run>
                    </image>
                </images>
            </configuration>
            <executions> <!-- from first section --> </executions>
        </plugin>
    </plugins>
</build>
```

The `build-helper-maven-plugin` selects a random port, which we then map to port 5555 in the Docker image.

### Examples

Here are some Docker images I've found useful:

- **MySQL image:**

```xml
<image>
    <name>mysql:8.0.22</name>
    <alias>mysql</alias>
    <run>
        <ports>
            <port>mysql.port:3306</port>
        </ports>
        <env>
            <MYSQL_USER>test</MYSQL_USER>
            <MYSQL_PASSWORD>test</MYSQL_PASSWORD>
            <MYSQL_DATABASE>db</MYSQL_DATABASE>
            <MYSQL_ROOT_PASSWORD>test</MYSQL_ROOT_PASSWORD>
        </env>
        <log>
            <prefix>MySQL:</prefix>
            <date>default</date>
            <color>cyan</color>
        </log>
        <tmpfs>/var/lib/mysql</tmpfs>
        <wait>
            <log>.*MySQL Community Server.*</log>
            <time>20000</time>
            <!-- Kill the container, if it doesn't stop before this given time
                duration since a graceful stop was issued -->
            <kill>300000</kill>
        </wait>
    </run>
</image>
```

- **PostgreSQL image:**

```xml
<image>
    <name>postgres:13.1</name>
    <alias>postgresql</alias>
    <run>
        <env>
            <POSTGRES_USER>test</POSTGRES_USER>
            <POSTGRES_PASSWORD>test</POSTGRES_PASSWORD>
            <POSTGRES_DB>db</POSTGRES_DB>
        </env>
        <ports>
            <port>postgres.port:5432</port>
        </ports>
        <wait>
            <time>10000</time>
            <!-- Kill the container, if it doesn't stop before this given time
                duration since a graceful stop was issued -->
            <kill>300000</kill>
        </wait>
    </run>
</image>
```

- **DB2 image:**

```xml
<image>
    <name>ibmcom/db2:11.5.5.0</name>
    <alias>db2</alias>
    <run>
        <privileged>true</privileged>
        <ports>
            <port>db2.port:50000</port>
        </ports>
        <env>
            <DB2INSTANCE>test</DB2INSTANCE>
            <DB2INST1_PASSWORD>test</DB2INST1_PASSWORD>
            <DBNAME>db</DBNAME>
            <LICENSE>accept</LICENSE>
            <!-- These help the DB2 container start faster -->
            <AUTOCONFIG>false</AUTOCONFIG>
            <ARCHIVE_LOGS>false</ARCHIVE_LOGS>
            <PERSISTENT_HOME>false</PERSISTENT_HOME>
        </env>
        <log>
            <prefix>DB2:</prefix>
            <date>default</date>
            <color>cyan</color>
        </log>
        <wait>
            <log>.*Setup has completed.*</log>
            <!-- Unfortunately booting DB2 is slow, needs to set a generous (15m) timeout;
                it generally starts in 2-3 minutes, but it's been occasionally slightly above 10m -->
            <time>900000</time>
            <!-- Kill the container, if it doesn't stop before this given time
                duration since a graceful stop was issued -->
            <kill>300000</kill>
        </wait>
    </run>
</image>
```

## Conclusion

As we can see, the Docker Maven plugin can be useful as an alternative to [Testcontainers](https://www.testcontainers.org/).
