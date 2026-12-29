---
layout: post
title: Kogito Introduction
date: 2020-03-27
tags: [ Kogito ]
---

[Kogito](https://kogito.kie.org/) is the cloud-native evolution of [Red Hat Automation Manager](https://sgitario.github.io/automation-manager/), built with [Quarkus](https://quarkus.io/) and designed to run on [GraalVM](https://sgitario.github.io/graalvm-getting-started/).

Kogito provides the following features:

- Code generation from business assets.
- Executable models for processes, rules, and decisions.

Kogito translates Drools rules into Java models to work within [GraalVM](https://sgitario.github.io/graalvm-getting-started/) limitations, such as limited reflection and the absence of dynamic class loading. It also translates the *kmodule* into a Java model.

- A type-safe data model that encapsulates variables.
- A REST API for each public business process, decision, or rule.

## Architecture

The high-level architecture of a Kogito-based application consists of:

![Architecture]({{ site.url }}{{ site.baseurl }}/images/kogito_architecture_1.png)

Where:

- [Kogito Runtime](https://docs.jboss.org/kogito/release/latest/html_single/#chap-kogito-deploying-on-openshift)

Kogito Runtime applications contain our business logic. These are the Kogito services we'll implement.

- [Management Console](https://docs.jboss.org/kogito/release/latest/html_single/#con-management-console_kogito-developing-process-services)

The Kogito Management Console is a user interface for viewing the state of available Kogito services and managing process instances.

- [Data Index](https://docs.jboss.org/kogito/release/latest/html_single/#proc-kogito-travel-agency-enable-data-index_kogito-deploying-on-openshift)

The Data Index consumes Kafka [CloudEvents](https://cloudevents.io/) and *indexes* the information in a storage service. Technically, it is a Quarkus application based on [Vert.x](https://vertx.io/) and reactive messaging that exposes a [GraphQL](https://graphql.org/) endpoint.

- [Jobs Service](https://docs.jboss.org/kogito/release/latest/html_single/#con-kogito-operator-with-jobs-service_kogito-deploying-on-openshift)

The Jobs Service schedules jobs to run at a specified time. It does not execute the job itself; instead, it triggers a callback, such as an HTTP request to an endpoint specified in the job request. It is a Quarkus application based on [Vert.x](https://vertx.io/).

- [Trusty Service](https://docs.jboss.org/kogito/release/latest/html_single/#con-kogito-operator-with-trusty-service_kogito-deploying-on-openshift)

Kogito provides a Trusty Service that stores tracing events related to decisions made by Kogito services. It consumes Kafka [CloudEvents](https://cloudevents.io/), processes the tracing events, and stores the data in the storage service.

- [Explainability Service](https://docs.jboss.org/kogito/release/latest/html_single/#con-kogito-operator-with-explainability-service_kogito-deploying-on-openshift)

The Explainability Service complements the Trusty Service by identifying why decisions were made.

- [Kafka](https://kafka.apache.org/)
- [Infinispan](https://infinispan.org/)
- [MongoDB](https://www.mongodb.com/)

As mentioned, Kogito is a cloud-native solution. To simplify deployment, it is designed to be managed by operators on OpenShift and Kubernetes:

- [Kogito Cloud Operator](https://github.com/kiegroup/kogito-cloud-operator): Creates Management Console, Data Index, business process, and Jobs Service instances.
- [Infinispan Operator](https://infinispan.org/infinispan-operator/master/operator.html): Manages Infinispan components.
- [Strimzi Operator](https://strimzi.io): Manages the Kafka cluster.

For more information about getting started with Kogito, see [my next article](https://sgitario.github.io/kogito-developer-guide/).

## Projects

Find the GitHub repository for each component:
- [Kogito Runtimes](https://github.com/kiegroup/kogito-cloud-operator): The framework.
- [Kogito Apps](https://github.com/kiegroup/kogito-apps): Management Console, Data Index, Jobs Service, Trusty Service, Explainability Service, and more.
- [Kogito Cloud Operator](https://github.com/kiegroup/kogito-cloud-operator): Kogito Operator, Kogito CLI, and Kogito integration tests.
- [Kogito Tooling](https://github.com/kiegroup/kogito-tooling): Tools such as the BPMN editor for VS Code and the web.
- [Kogito Examples](https://github.com/kiegroup/kogito-examples): Example Kogito applications.

## Learn by example

To run our new Kogito business application, we first need to deploy the Kogito ecosystem. See [this post](https://sgitario.github.io/kogito-developer-guide/) for a guide to running Kogito on OpenShift.

Then, let's create our first business application:

```sh
mvn io.quarkus:quarkus-maven-plugin:1.3.1.Final:create \
    -DprojectGroupId=org.sgitario \
    -DprojectArtifactId=kogito-persons-example \
    -Dextensions="kogito"
cd kogito-persons-example
```

> **Note:** We're using Quarkus, but Spring Boot is also supported.

Next, create a rule file, *person-age.drl*, in the generated project's `src/main/resources/org/sgitario/kogito` directory:

```drl
package org.sgitario.kogito

rule R when
        $r : Result()
        $p1 : Person(name == "Jose")
        $p2 : Person(name != "Jose", age > $p1.age)
    then
        $r.setOlder(true);
end
```

We also need the *Person.java* and *Result.java* files shown in the rule:

```java
package org.sgitario.kogito;

public class Person {
	private String name;
	private int age;
	
    // constructors
	// getters and setters
}
```

```java
package org.sgitario.kogito;

public class Result {
	private boolean older;
	
	// getters and setters
}
```

Add the *kmodule* in *META-INF/kmodule.xml*:

```xml
<kmodule xmlns="http://www.drools.org/xsd/kmodule" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"/>
```

Define the REST endpoint:

```java
package org.sgitario.kogito;

import org.kie.api.runtime.KieSession;
import org.kie.kogito.rules.KieRuntimeBuilder;

import javax.inject.Inject;
import javax.ws.rs.Consumes;
 
import javax.ws.rs.POST;
import javax.ws.rs.Path;
import javax.ws.rs.Produces;
import javax.ws.rs.core.MediaType;

@Consumes(MediaType.APPLICATION_JSON)
@Produces(MediaType.APPLICATION_JSON)
@Path("/check-age")
public class CheckAgeResource {
	
	private static final Person JOSE = new Person("Jose", 18);
 
    @Inject
    KieRuntimeBuilder runtimeBuilder;
 
    @POST
    @Produces(MediaType.TEXT_PLAIN)
    public boolean checkPerson(Person p) {
    	Result result = new Result();
        KieSession ksession = runtimeBuilder.newKieSession();
        ksession.insert(JOSE);
        ksession.insert(p);
        ksession.insert(result);
        ksession.fireAllRules();
        return result.isOlder();
 
    }
}
```

Add tests to verify that our application works:

```java
package org.sgitario.kogito;

import static io.restassured.RestAssured.given;
import static org.hamcrest.core.Is.is;
import org.junit.jupiter.api.Test;
import io.quarkus.test.junit.QuarkusTest;
import io.restassured.http.ContentType;

@QuarkusTest
public class CheckAgeResourceTest {

	@Test
	public void testPass() {
		given()
			.body("{\"name\":\"Juan\", \"age\": " + 20 + "}")
			.contentType(ContentType.JSON)
			.when().post("/check-age")
			.then().statusCode(200).body(is("true"));
	}

	@Test
	public void testShouldFail() {
		given()
		.body("{\"name\":\"Juan\", \"age\": " + 15 + "}")
		.contentType(ContentType.JSON)
		.when().post("/check-age")
		.then().statusCode(200).body(is("false"));
	}

}
```

Now we can build and run the application:

```bash
mvn clean package quarkus:dev
```

Finally, we can deploy the application to OpenShift using the [Kogito CLI](https://github.com/kiegroup/kogito-cloud-operator#kogito-cli). See [the developer guide](https://sgitario.github.io/kogito-developer-guide/) for installation instructions. At the moment, the CLI can deploy a service only if its source is available in a Git repository, so first we need to push the service to GitHub.

> **Note:** In a future 1.0.0 release, it will be possible to deploy a service directly from localhost using OpenShift's [S2I](https://docs.openshift.com/container-platform/3.6/creating_images/s2i.html) feature.

The source for this example is in [my GitHub repository](https://github.com/Sgitario/kogito-persons-example), so we can now deploy the service:

```sh
kogito deploy-service kogito-persons-example https://github.com/Sgitario/kogito-persons-example
```

Our service is now running inside the cluster and can be used by our business applications. However, there is more to Kogito. In this example, we created a KIE session and exposed the service manually. Kogito is designed to handle this for us in a cloud-native way. In my next post, I'll provide a complete example that demonstrates these benefits.

## What's Next

I'll cover the following topics soon:

- Modularizing rule bases with Rule Units.
- Orchestrating Rule Units through jBPM workflows.
- Integrating with Camel routes, Kafka Streams, and more.
- Automatically generating REST endpoints that return DRL query results.

## Conclusions

Find more information about Kogito on [the official site](https://kogito.kie.org/).
