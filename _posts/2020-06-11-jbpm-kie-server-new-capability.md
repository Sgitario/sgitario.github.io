---
layout: post
title: New Custom Capability in Kie Server
date: 2020-06-11
tags: [ jBPM ]
---

By default, KIE Server extensions are exposed through REST or JMS transports. We can add support for a custom transport by creating a new capability.

This example adds a custom data transport to the KIE Server 7.7.1 image. It uses the Drools extension and is based on [Apache MINA](https://mina.apache.org/), an open-source Java network-application framework. The custom MINA transport exchanges string-based data, relies on existing marshalling operations, and supports only JSON.

## 1. Create a Project

``` bash
mvn archetype:generate -DgroupId=org.sgitario.jbpm -DartifactId=new-capability -DarchetypeArtifactId=maven-archetype-quickstart -DinteractiveMode=false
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
    <scope>provided</scope>
  </dependency>
  <dependency>
    <groupId>org.kie</groupId>
    <artifactId>kie-internal</artifactId>
    <version>${version.org.kie}</version>
    <scope>provided</scope>
  </dependency>
  <dependency>
    <groupId>org.kie.server</groupId>
    <artifactId>kie-server-api</artifactId>
    <version>${version.org.kie}</version>
    <scope>provided</scope>
  </dependency>
  <dependency>
    <groupId>org.kie.server</groupId>
    <artifactId>kie-server-services-common</artifactId>
    <version>${version.org.kie}</version>
    <scope>provided</scope>
  </dependency>
  <dependency>
    <groupId>org.kie.server</groupId>
    <artifactId>kie-server-services-drools</artifactId>
    <version>${version.org.kie}</version>
    <scope>provided</scope>
  </dependency>
  <dependency>
    <groupId>org.drools</groupId>
    <artifactId>drools-core</artifactId>
    <version>${version.org.kie}</version>
    <scope>provided</scope>
  </dependency>
  <dependency>
    <groupId>org.drools</groupId>
    <artifactId>drools-compiler</artifactId>
    <version>${version.org.kie}</version>
    <scope>provided</scope>
  </dependency>
  <dependency>
    <groupId>org.slf4j</groupId>
    <artifactId>slf4j-api</artifactId>
    <version>1.7.25</version>
    <scope>provided</scope>
  </dependency>
  <dependency>
    <groupId>org.apache.mina</groupId>
    <artifactId>mina-core</artifactId>
    <version>2.1.3</version>
  </dependency>
</dependencies>

<build>
  <plugins>
    <plugin>
      <groupId>org.apache.maven.plugins</groupId>
      <artifactId>maven-assembly-plugin</artifactId>
      <version>3.1.1</version>

      <configuration>
        <descriptorRefs>
          <descriptorRef>jar-with-dependencies</descriptorRef>
        </descriptorRefs>
      </configuration>

      <executions>
        <execution>
          <id>make-assembly</id>
          <phase>package</phase>
          <goals>
            <goal>single</goal>
          </goals>
        </execution>
      </executions>

    </plugin>
  </plugins>
</build>
```

> **Note:** We need to create a fat JAR because MINA is not included in KIE Server by default. The other dependencies should use `provided` scope. Alternatively, we can add MINA to the KIE Server classpath manually.

## 3. Create a Text-Based Handler for the MINA Transport

The handler expects input in the form `containerId|argument`, then invokes the specified container with the given argument. The session ends when it receives `exit`.

```java
public class TextBasedIoHandlerAdapter extends IoHandlerAdapter {

	private static final Logger LOG = LoggerFactory.getLogger(TextBasedIoHandlerAdapter.class);

	private final KieContainerCommandService batchCommandService;

	public TextBasedIoHandlerAdapter(KieContainerCommandService batchCommandService) {
		this.batchCommandService = batchCommandService;
	}

	@Override
	public void messageReceived(IoSession session, Object message) throws Exception {
		String completeMessage = message.toString();
		LOG.debug("Received message '{}'", completeMessage);
		if (completeMessage.trim().equalsIgnoreCase("exit")) {
			session.closeOnFlush();
			return;
		}

		String[] elements = completeMessage.split("\\|");
		LOG.debug("Container id {}", elements[0]);
		ServiceResponse<String> result = batchCommandService.callContainer(elements[0], elements[1],
				MarshallingFormat.JSON, null);

		if (result.getType().equals(ServiceResponse.ResponseType.SUCCESS)) {
			session.write(result.getResult());
			LOG.debug("Successful message written with content '{}'", result.getResult());
		} else {
			session.write(result.getMsg());
			LOG.debug("Failure message written with content '{}'", result.getMsg());
		}
	}
}
```

## 4. Implement **KieServerExtension**

Implement this interface to filter application resources based on the caller's extensions and transports.

```java
public class MinaDroolsKieServerExtension implements KieServerExtension {

	public static final String DROOLS_EXTENSION = DroolsKieServerExtension.EXTENSION_NAME;
	public static final String EXTENSION_NAME = "Drools-Mina";
	public static final String MINA_CAPABILITY = "BRM-Mina";

	private static final Logger LOG = LoggerFactory.getLogger(MinaDroolsKieServerExtension.class);

	private static final String MINA_HOST = System.getProperty("org.kie.server.drools-mina.ext.port", "localhost");
	private static final String MINA_PORT = System.getProperty("org.kie.server.drools-mina.ext.port", "9123");

	private IoAcceptor acceptor;
	private boolean initialized = false;

	@Override
	public boolean isActive() {
		return true;
	}

	@Override
	public void init(KieServerImpl kieServer, KieServerRegistry registry) {

		KieServerExtension droolsExtension = registry.getServerExtension(DROOLS_EXTENSION);
		if (droolsExtension == null) {
			LOG.warn("No Drools extension available, quiting...");
			return;
		}

		KieContainerCommandService batchCommandService = findByType(droolsExtension.getServices(),
				KieContainerCommandService.class);

		if (batchCommandService != null) {
			acceptor = new NioSocketAcceptor();
			acceptor.getFilterChain().addLast("codec",
					new ProtocolCodecFilter(new TextLineCodecFactory(Charset.forName("UTF-8"))));

			acceptor.setHandler(new TextBasedIoHandlerAdapter(batchCommandService));
			acceptor.getSessionConfig().setReadBufferSize(2048);
			acceptor.getSessionConfig().setIdleTime(IdleStatus.BOTH_IDLE, 10);
			try {
				acceptor.bind(new InetSocketAddress(MINA_HOST, Integer.parseInt(MINA_PORT)));

				LOG.info("{} -- Mina server started at {} and port {}", toString(), MINA_HOST, MINA_PORT);
			} catch (IOException e) {
				LOG.error("Unable to start Mina acceptor due to {}", e.getMessage(), e);
			}

			initialized = true;
		}
	}

	@Override
	public void destroy(KieServerImpl kieServer, KieServerRegistry registry) {
		if (acceptor != null) {
			acceptor.dispose();
			acceptor = null;
		}

		LOG.info("{} -- Mina server stopped", toString());
	}

	@Override
	public List<Object> getAppComponents(SupportedTransports type) {
		// Nothing for supported transports (REST or JMS)
		return Collections.emptyList();
	}

	@Override
	public <T> T getAppComponents(Class<T> serviceType) {

		return null;
	}

	@Override
	public String getImplementedCapability() {
		return MINA_CAPABILITY;
	}

	@Override
	public List<Object> getServices() {
		return Collections.emptyList();
	}

	@Override
	public String getExtensionName() {
		return EXTENSION_NAME;
	}

	@Override
	public Integer getStartOrder() {
		return 20;
	}

	@Override
	public String toString() {
		return EXTENSION_NAME + " KIE Server extension";
	}

	@Override
	public boolean isInitialized() {
		return initialized;
	}

	@Override
	public void createContainer(String id, KieContainerInstance kieContainerInstance, Map<String, Object> parameters) {
		// Empty, already handled by the `Drools` extension
	}

	@Override
	public void updateContainer(String id, KieContainerInstance kieContainerInstance, Map<String, Object> parameters) {
		// Empty, already handled by the `Drools` extension
	}

	@Override
	public boolean isUpdateContainerAllowed(String id, KieContainerInstance kieContainerInstance,
			Map<String, Object> parameters) {
		// Empty, already handled by the `Drools` extension
		return false;
	}

	@Override
	public void disposeContainer(String id, KieContainerInstance kieContainerInstance, Map<String, Object> parameters) {
		// Empty, already handled by the `Drools` extension
	}

	@SuppressWarnings("unchecked")
	private <T> T findByType(List<Object> services, Class<T> clazz) {
		return services.stream().filter(svc -> clazz.isAssignableFrom(svc.getClass())).map(svc -> (T) svc).findFirst()
				.get();
	}
}
```

## 5. Make the Service Discoverable

To make the new endpoint discoverable, create a `src/main/resources/META-INF/services/org.kie.server.services.api.KieServerExtension` file and add the fully qualified class name of your `KieServerExtension` implementation:

``` plain
org.sgitario.jbpm.CustomKieServerApplicationComponentsService
```

## 6. Build the Project

``` bash
mvn clean package
```

This generates **target/new-capability-1.0-SNAPSHOT-jar-with-dependencies.jar**.

## 7. Create a Custom KIE Server Image

Create a *Dockerfile*:

``` docker
FROM registry.redhat.io/rhdm-7/rhdm-kieserver-rhel8:7.7.1
COPY target/new-capability-1.0-SNAPSHOT-jar-with-dependencies.jar /opt/eap/standalone/deployments/ROOT.war/WEB-INF/lib/
```

> **Note:** You need to sign up for [the Red Hat registry](https://access.redhat.com/RegistryAuthentication).

Then build the image:

``` bash
docker build . --tag quay.io/jcarvaja/rhdm-kieserver-rhel8-new-capability
```

## 8. Prepare the KJAR Example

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

## 9. Test It

First, run the KIE Server image:

``` bash
docker run -it -p 8080:8080 -p 9123:9123 --rm --env KIE_ADMIN_USER=admin --env KIE_ADMIN_PWD=admin --env MAVEN_MIRROR_URL=http://nexus:8081/nexus/content/groups/public/ --link nexus quay.io/jcarvaja/rhdm-kieserver-rhel8-new-capability
```

We should see the following in the server logs:

``` plain
INFO  [org.sgitario.jbpm.MinaDroolsKieServerExtension] (ServerService Thread Pool -- 77) Drools-Mina KIE Server extension -- Mina server started at localhost and port 9123
INFO  [org.kie.server.services.impl.KieServerImpl] (ServerService Thread Pool -- 77) Drools-Mina KIE Server extension has been successfully registered as server extension
```

We'll use the same KJAR example as in [this post](https://sgitario.github.io/jbpm-kie-server-extend-capability/) (step 7).

``` bash
curl -X PUT "http://admin:admin@localhost:8080/services/rest/server/containers/sayHello" -H "accept: application/json" -H "Content-Type: application/json" -d "{ \"container-id\" : \"sayHello\", \"release-id\" : { \"group-id\" : \"org.jbpm.test\", \"artifact-id\" : \"say-hello-kjar-example\", \"version\" : \"1.0-SNAPSHOT\" }}"
```

Now let's connect to the MINA server:

``` plain
telnet 127.0.0.1 9123
```

Then type:

``` plain
sayHello|{"lookup":"ksession","commands":[{"insert":{"object":{"org.jbpm.test.Person":{"name":"john","age":20}}}},{"fire-all-rules":""}]}
```

Because John is older than 21, we should see the greeting in the server logs:

``` plain
INFO  [stdout] (NioProcessor-2) Hello john
``` 

Finally, type `exit` to close the connection to the MINA server.

## Conclusion

The source code is available in [this repository](https://github.com/Sgitario/kie-server-examples/tree/master/kie-server-new-capability).
