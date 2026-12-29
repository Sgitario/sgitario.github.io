---
layout: post
title: Add Custom Prometheus Metrics in Kie Server
date: 2020-08-05
tags: [ jBPM ]
---

Following up on [this post](https://sgitario.github.io/jbpm-kie-server-extend-capability/), where we extended an existing KIE Server capability, we'll now add custom Prometheus metrics to KIE Server.

We'll continue with the same example that greets people. We'll add a custom metric that counts the matched rules, letting us see how many people we've greeted.

## 1. Create a Project

``` bash
mvn archetype:generate -DgroupId=org.sgitario.jbpm -DartifactId=extend-metrics -DarchetypeArtifactId=maven-archetype-quickstart -DinteractiveMode=false
```

## 2. Add KIE Server Dependencies to **pom.xml**

Depending on the KIE Server image, you might need to change [the KIE Server dependencies](https://search.maven.org/artifact/org.kie/kie-api). For the KIE Server 7.7.1 image, use dependency version **7.38.0.Final**.

```xml
<dependency>
  <groupId>org.kie.server</groupId>
  <artifactId>kie-server-services-prometheus</artifactId>
  <version>${version.org.kie}</version>
</dependency>
```

## 3. Extend the Capability to Trigger Drools Rules via REST

This capability was added in [the previous post](https://sgitario.github.io/jbpm-kie-server-extend-capability/). Add the source files, resources, and dependencies by following those instructions.

## 4. Implement **AgendaEventListener** to Listen for Matched Rules

In our example, we greet people using [a Drools rule](https://github.com/Sgitario/kie-server-examples/blob/master/kie-server-extend-capability/src/main/resources/say-hello-kjar-example/src/main/resources/say-hello-person.drl), so we need to implement the **AgendaEventListener** interface.

> If we use a decision table (DMN), we should implement **DMNRuntimeEventListener** and provide the implementation in the `createDMNRuntimeEventListener` method (see step 4).

```java
package org.sgitario.jbpm;

// imports

import io.prometheus.client.Counter;

public class RulesMatchedCountAgendaEventListener implements AgendaEventListener {

	protected static final Counter counter = Counter.build().name("rules_matched_count").help("Count of matched rules.")
			.labelNames("rule_name").register();

	@Override
	public void afterMatchFired(AfterMatchFiredEvent event) {
		counter.labels(event.getMatch().getRule().getName()).inc();
	}

	// rest of methods (leave them as unimplemented)

}
```

We created a counter for the number of triggered and matched rules. The counter can be grouped by rule name, which is useful when generating Prometheus graphs.

## 5. Implement **PrometheusMetricsProvider** to Expose Custom Metrics

```java
public class RulesPrometheusMetricsProvider implements PrometheusMetricsProvider {

	@Override
	public AgendaEventListener createAgendaEventListener(String kieSessionId, KieContainerInstance kContainer) {
		return new RulesMatchedCountAgendaEventListener();
	}

	// rest of methods should return null.

}

```

## 6. Make the **PrometheusMetricsProvider** Implementation Discoverable

To make the new provider discoverable, create a `src/main/resources/META-INF/services/org.kie.server.services.prometheus.PrometheusMetricsProvider` file and add the fully qualified name of the `RulesPrometheusMetricsProvider` implementation:

``` plain
org.sgitario.jbpm.RulesPrometheusMetricsProvider
```

## 7. Build the Project

``` bash
mvn clean package
```

This generates **target/extend-metrics-1.0-SNAPSHOT.jar**.

## 8. Create a Custom KIE Server Image

Create a *Dockerfile*:

``` docker
FROM registry.redhat.io/rhdm-7/rhdm-kieserver-rhel8:7.7.1
COPY target/extend-metrics-1.0-SNAPSHOT.jar /opt/eap/standalone/deployments/ROOT.war/WEB-INF/lib/
```

> **Note:** You need to sign up for [the Red Hat registry](https://access.redhat.com/RegistryAuthentication).

Then build the image:

``` bash
docker build . --tag quay.io/jcarvaja/rhdm-kieserver-rhel8-custom-metrics
```

## 9. Prepare the KJAR Example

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

## 10. Test It

First, run the KIE Server image. The key is to enable Prometheus integration using the **PROMETHEUS_SERVER_EXT_DISABLED** parameter:

``` bash
docker run -it -p 8080:8080 -p 9123:9123 --rm --env KIE_ADMIN_USER=admin --env KIE_ADMIN_PWD=admin --env MAVEN_MIRROR_URL=http://nexus:8081/nexus/content/groups/public/ --env PROMETHEUS_SERVER_EXT_DISABLED=false --link nexus --name kieserver quay.io/jcarvaja/rhdm-kieserver-rhel8-custom-metrics
```

Then deploy the Prometheus instance:

``` bash
docker run -it -p 9090:9090 -v ${PWD}/prometheus-config.yml:/etc/prometheus/prometheus.yml:z --link kieserver --name prometheus prom/prometheus:v2.8.0 --config.file=/etc/prometheus/prometheus.yml
```

Use the following *prometheus-config.yml*:

```yml
scrape_configs:
  - job_name: 'kie-server'

    scrape_interval: 10s

    metrics_path: /services/rest/metrics

    basic_auth:
      username: 'admin'
      password: 'admin'

    static_configs:
      - targets: ['kieserver:8080']
```

Prometheus collects metrics by calling `kieserver:8080/services/rest/metrics` every 10 seconds.

Now we'll run the same KJAR example as in [this post](https://sgitario.github.io/jbpm-kie-server-extend-capability/) (step 9):

``` bash
curl -X PUT "http://admin:admin@localhost:8080/services/rest/server/containers/sayHello" -H "accept: application/json" -H "Content-Type: application/json" -d "{ \"container-id\" : \"sayHello\", \"release-id\" : { \"group-id\" : \"org.jbpm.test\", \"artifact-id\" : \"say-hello-kjar-example\", \"version\" : \"1.0-SNAPSHOT\" }}"
```

Then run the example:

``` bash
curl -X POST "http://admin:admin@localhost:8080/services/rest/server/containers/instances/sayHello/customksession/ksession" -H "Content-Type: application/json" -d '[{"org.jbpm.test.Person": {"name": "john","age": 25}}]'
```

Because the user "john" is older than 21, we expect the rule to be triggered. After a few minutes, we should see the custom metric on the Prometheus site:

![New Metrics]({{ site.url }}{{ site.baseurl }}/images/kieserver-custom-metrics-prometheus.png)

## Conclusion

Thanks to [this post](https://developers.redhat.com/blog/2019/10/31/domain-specific-prometheus-metrics-with-red-hat-process-automation-manager-and-decision-manager/), which explains how to use **PrometheusMetricsProvider** to add custom metrics to a KIE Service without overriding a KIE Server image. Also see [the official documentation](https://access.redhat.com/documentation/en-us/red_hat_process_automation_manager/7.5/html/managing_and_monitoring_process_server/prometheus-monitoring-con_execution-server) for enabling Prometheus in a KIE Server image.

The source code is available in [this repository](https://github.com/Sgitario/kie-server-examples/tree/master/kie-server-extend-metrics).
