---
layout: post
title: Extend Capability in Kie Server
date: 2020-06-10
tags: [ jBPM ]
---

The KIE Server REST API lets you interact with business assets such as rules, processes, and solvers. The available REST endpoints depend on the **capabilities** enabled in KIE Server. We can extend an existing capability with a custom REST endpoint to better meet our needs.

In this post, we'll extend the BRM capability (the Drools extension) in the KIE Server 7.7.1 image with the following custom REST endpoint:

``` plain
/server/containers/instances/{containerId}/customksession/{ksessionId}
```

## 1. Create a Project

``` bash
mvn archetype:generate -DgroupId=org.sgitario.jbpm -DartifactId=extend-capability -DarchetypeArtifactId=maven-archetype-quickstart -DinteractiveMode=false
```

## 2. Add KIE Server Dependencies to **pom.xml**

Depending on the KIE Server image, you might need to change [the KIE Server dependencies](https://search.maven.org/artifact/org.kie/kie-api). For the KIE Server 7.7.1 image, use dependency version **7.38.0.Final**.

```xml
<packaging>jar</packaging>

<properties>
  <version.org.kie>7.38.0.Final</version.org.kie>
</properties>

<dependencies>
  <dependency>
    <groupId>org.kie</groupId>
    <artifactId>kie-api</artifactId>
    <version>${version.org.kie}</version>
  </dependency>
  <dependency>
    <groupId>org.kie</groupId>
    <artifactId>kie-internal</artifactId>
    <version>${version.org.kie}</version>
  </dependency>
  <dependency>
    <groupId>org.kie.server</groupId>
    <artifactId>kie-server-api</artifactId>
    <version>${version.org.kie}</version>
  </dependency>
  <dependency>
    <groupId>org.kie.server</groupId>
    <artifactId>kie-server-services-common</artifactId>
    <version>${version.org.kie}</version>
  </dependency>
  <dependency>
    <groupId>org.kie.server</groupId>
    <artifactId>kie-server-services-drools</artifactId>
    <version>${version.org.kie}</version>
  </dependency>
  <dependency>
    <groupId>org.kie.server</groupId>
    <artifactId>kie-server-rest-common</artifactId>
    <version>${version.org.kie}</version>
  </dependency>
  <dependency>
    <groupId>org.drools</groupId>
    <artifactId>drools-core</artifactId>
    <version>${version.org.kie}</version>
  </dependency>
  <dependency>
    <groupId>org.drools</groupId>
    <artifactId>drools-compiler</artifactId>
    <version>${version.org.kie}</version>
  </dependency>
  <dependency>
    <groupId>org.slf4j</groupId>
    <artifactId>slf4j-api</artifactId>
    <version>1.7.25</version>
  </dependency>
</dependencies>
```

## 3. Implement **KieServerApplicationComponentsService**

Implement this interface to filter application resources based on the caller's extensions and transports.
```java
public class CustomKieServerApplicationComponentsService implements KieServerApplicationComponentsService {

	private static final String OWNER_EXTENSION = "Drools";

	@Override
	public Collection<Object> getAppComponents(String extension, SupportedTransports type, Object... services) {
		// Do not accept calls from extensions other than the owner extension
		// Only REST transport is implemented
		if (!OWNER_EXTENSION.equals(extension) || !SupportedTransports.REST.equals(type)) {
			return Collections.emptyList();
		}

		RulesExecutionService rulesExecutionService = findByType(services, RulesExecutionService.class);
		KieServerRegistry context = findByType(services, KieServerRegistry.class);
		Object resource = new CustomKSessionResource(rulesExecutionService, context);
		return Arrays.asList(resource);
	}

	@SuppressWarnings("unchecked")
	private <T> T findByType(Object[] services, Class<T> clazz) {
		return Stream.of(services).filter(svc -> clazz.isAssignableFrom(svc.getClass())).map(svc -> (T) svc).findFirst()
				.get();
	}

}
```

## 4. Make the Service Discoverable

To make the new endpoint discoverable, create a `src/main/resources/META-INF/services/org.kie.server.services.api.KieServerApplicationComponentsService` file and add the fully qualified class name of your `KieServerApplicationComponentsService` implementation:

``` plain
org.sgitario.jbpm.CustomKieServerApplicationComponentsService
```

## 5. Build the Project

``` bash
mvn clean package
```

This generates **target/extend-capability-1.0-SNAPSHOT.jar**.

## 6. Create a Custom KIE Server Image

Create a *Dockerfile*:

``` docker
FROM registry.redhat.io/rhdm-7/rhdm-kieserver-rhel8:7.7.1
COPY target/extend-capability-1.0-SNAPSHOT.jar /opt/eap/standalone/deployments/ROOT.war/WEB-INF/lib/
```

> **Note:** You need to sign up for [the Red Hat registry](https://access.redhat.com/RegistryAuthentication).

Then build the image:

``` bash
docker build . --tag quay.io/jcarvaja/rhdm-kieserver-rhel8-extended-capability
```

## 7. Prepare the KJAR Example

We'll create a simple Drools example (see [this post](https://sgitario.github.io/drools-introduction/) for more information). It will greet people.

First, we need a Maven repository that is accessible for publishing the KJAR module and for KIE Server:

``` bash
docker run -d -p 8081:8081 --name nexus sonatype/nexus
```

The default credentials is _admin_/_admin123_.

Create *pom.xml*:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd" xmlns="http://maven.apache.org/POM/4.0.0"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <modelVersion>4.0.0</modelVersion>
  <groupId>org.jbpm.test</groupId>
  <artifactId>say-hello-kjar-example</artifactId>
  <version>1.0-SNAPSHOT</version>
  <packaging>kjar</packaging>
  <name>say-hello-kjar-example</name>
  
  <build>
    <plugins>
      <plugin>
        <groupId>org.kie</groupId>
        <artifactId>kie-maven-plugin</artifactId>
        <version>7.38.0.Final</version>
        <extensions>true</extensions>
      </plugin>
    </plugins>
  </build>

  <distributionManagement>
   <snapshotRepository>
      <id>nexus-snapshots</id>
      <url>http://localhost:8081/nexus/content/repositories/snapshots</url>
   </snapshotRepository>
</distributionManagement>
</project>
```

Then create the *Person.java* domain model:

```java
package org.jbpm.test;

public class Person  implements java.io.Serializable {
    
    private Integer age;
    private String name;

    // constructors, getters and setters
}
```

Add the *say-hello-person.drl* rule:

```drl
import org.jbpm.test.Person;

rule SayHello
  when
	  $p : Person(age >= 21)
  then
	  System.out.println("Hello " + $p.getName());
end
```
 
Finally, build and publish the artifact to our Nexus instance:

``` bash
mvn --settings settings.xml clean install deploy
```

## 8. Test It

First, run the KIE Server image:

``` bash
docker run -it -p 8080:8080 --rm --env KIE_ADMIN_USER=admin --env KIE_ADMIN_PWD=admin --env MAVEN_MIRROR_URL=http://nexus:8081/nexus/content/groups/public/ --link nexus quay.io/jcarvaja/rhdm-kieserver-rhel8-extended-capability
```

Then deploy the KJAR example:

``` bash
curl -X PUT "http://admin:admin@localhost:8080/services/rest/server/containers/sayHello" -H "accept: application/json" -H "Content-Type: application/json" -d "{ \"container-id\" : \"sayHello\", \"release-id\" : { \"group-id\" : \"org.jbpm.test\", \"artifact-id\" : \"say-hello-kjar-example\", \"version\" : \"1.0-SNAPSHOT\" }}"
```

Now run the example:

``` bash
curl -X POST "http://admin:admin@localhost:8080/services/rest/server/containers/instances/sayHello/customksession/ksession" -H "Content-Type: application/json" -d '[{"org.jbpm.test.Person": {"name": "john","age": 25}}]'
```

Here, *ksession* is the name specified in the KJAR module's *kmodule.xml*.

Because "john" is older than 21, the server logs should show:

``` plain
14:12:49,715 INFO  [stdout] (default task-1) Hello john
```

## Conclusion

The source code is available in [this repository](https://github.com/Sgitario/kie-server-examples/tree/master/kie-server-extend-capability).
