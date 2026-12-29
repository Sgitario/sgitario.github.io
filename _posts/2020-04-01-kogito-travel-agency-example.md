---
layout: post
title: Kogito - Travel Agency Example
date: 2020-04-01
tags: [ Kogito ]
---

The Travel Agency application has become one of the most complete examples in Kogito workshops and tutorials. It uses many components in the Kogito ecosystem, from the UI to the Data Index.

![Architecture]({{ site.url }}{{ site.baseurl }}/images/kogito_travel_1.png)

The application checks whether a person needs a visa to travel. If so, the request is put on hold until the agency submits the visa application. It then books a hotel and flight. Finally, it asks a travel agency employee to confirm the request.

In this tutorial, we'll create the example from scratch using VS Code and the latest BPMN editor from [Kogito Tooling](https://github.com/kiegroup/kogito-tooling). Then we'll deploy the example from the [Travel Agency source repository](https://github.com/kiegroup/kogito-examples/tree/master/kogito-travel-agency).

## Requirements
- [Maven](https://maven.apache.org/)
- [Java 11](https://openjdk.java.net/)
- [VS Code](https://code.visualstudio.com/)

### Kogito Extension in VS Code

Download the latest assets from https://github.com/kiegroup/kogito-tooling/releases.

1. Select the latest version.
2. In the Assets section, download the [VS Code extension](https://github.com/kiegroup/kogito-tooling/releases/download/0.2.10/vscode_extension_kogito_kie_editors_0.2.10.vsix).
3. Open Visual Studio Code.
4. Select the **Extensions** pane on the left.
5. Click the **...** icon in the upper-right corner.
6. Select **Install from VSIX...**.

> There is also a Chrome extension for editing diagrams directly in the browser.

## Let's start!

This tutorial shows how to design a Kogito application, but it does not cover every component in the example. For the complete source code, see the [Kogito GitHub repository](https://github.com/kiegroup/kogito-examples/tree/master/kogito-travel-agency).

1. Create the Maven project

```sh
mvn io.quarkus:quarkus-maven-plugin:1.3.1.Final:create \
    -DprojectGroupId=org.acme.travel \
    -DprojectArtifactId=kogito-travel-agency \
    -Dextensions="kogito,openapi"
cd kogito-travel-agency
```

This command creates a Quarkus application with the following extensions:
- [Kogito](https://quarkus.io/guides/kogito): Enables Kogito capabilities.
- [OpenAPI](https://quarkus.io/guides/openapi-swaggerui): Exposes the API description through an OpenAPI specification using [Swagger UI](https://swagger.io/).

First, build and run the application:

```sh
mvn compile quarkus-dev
```

Expected output:

```sh
2020-01-25 15:46:07,051 INFO  [io.quarkus] (main) kogito-travel-agency 1.0-SNAPSHOT (running on Quarkus 1.3.1.Final) started in 2.651s. Listening on: http://0.0.0.0:8080
2020-01-25 15:46:07,054 INFO  [io.quarkus] (main) Profile dev activated. Live Coding activated.
2020-01-25 15:46:07,055 INFO  [io.quarkus] (main) Installed features: [cdi, kogito, resteasy, resteasy-jackson, smallrye-openapi, swagger-ui]
```

## 2. Think About the Business First

Business automation with Kogito starts by modeling business rules. Let's create a decision table to determine whether a traveler needs a visa.

![Decision Table]({{ site.url }}{{ site.baseurl }}/images/kogito_travel_decision_table.png)

> Pay attention to the RuleSet, imports, and conditions. The Drools engine uses these to trigger the rules.

For example, Polish travelers need a visa to visit the US or Australia, but not the UK.

Let's add this spreadsheet as **visa-rules.xls** under *src/main/resources/org/acme/travels*. You can find an example [here](https://github.com/cristianonicolai/devconfcz-2020/blob/solved/src/main/resources/org/acme/travel/visa-rules.xls).

Also, we need to add the following dependency in the *pom.xml*:

```xml
<dependency>
      <groupId>org.kie.kogito</groupId>
      <artifactId>drools-decisiontables</artifactId>
</dependency>
```

Here's how we use it in the diagram:

![Visa Component]({{ site.url }}{{ site.baseurl }}/images/kogito_travel_visas.png)

## 3. Prepare the Java Model Classes

Create all the following classes in the *org.acme.travels* package.

*Traveller.java*:
```java
public class Traveller {

	private String firstName;
	private String lastName;
	private String email;
	private String nationality;
    private Address address;
    
    // constructors, getters and setters
}
```

*Address.java*:
```java
public class Address {

	private String street;
	private String city;
	private String zipCode;
    private String country;
    
    // constructors, getters and setters
}
```

*Trip.java*:
```java
public class Trip {

	private String city;
	private String country;
	private Date begin;
	private Date end;
    private boolean visaRequired;

    // constructors, getters and setters
}
```

*VisaApplication.java*:
```java
public class VisaApplication {

	private String firstName;
	private String lastName;
	private String city;
	private String country;
	private int duration;
	private String passportNumber;
	private String nationality;
    private boolean approved;

    // constructors, getters and setters
}
```

*Flight.java*:
```java
public class Flight {

	private String flightNumber;
	private String seat;
	private String gate;
	private Date departure;
    private Date arrival;

    // constructors, getters and setters
}
```

*Hotel.java*:
```java
public class Hotel {
	
	private String name;
	private Address address;
	private String phone;
	private String bookingNumber;
    private String room;
    
    // constructors, getters and setters
}
```

## 4. The "Book Hotel" and "Book Flight" Services

Let's break the problem into smaller units. In the diagram, we'll focus on this area:

![Book Hotel and Flight]({{ site.url }}{{ site.baseurl }}/images/kogito_travel_book_area.png)

- The "Book Hotel" component

This component calls the "bookingHotel" diagram, as shown in its properties:

![Book Hotel]({{ site.url }}{{ site.baseurl }}/images/kogito_travel_book_hotel_calling.png)

We need to create another diagram called *bookingHotel.bpmn2* with the ID "bookingHotel":

![Book Hotel]({{ site.url }}{{ site.baseurl }}/images/kogito_travel_book_hotel.png)

This component invokes the `bookHotel` method in *org.acme.travels.service.HotelBookingService*. Let's create the service:

```java
@ApplicationScoped
public class HotelBookingService {

	public Hotel bookHotel(Trip trip) {
		return new Hotel("Perfect hotel", new Address("street", trip.getCity(), "12345", trip.getCountry()), "09876543", "XX-012345");
	}
}
```

> Pay attention to the assignments. This is how we connect the components.

- The "Book Flight" component

The "Book Flight" component works like "Book Hotel", but it uses this service instead:

```java
@ApplicationScoped
public class FlightBookingService {

	public Flight bookFlight(Trip trip) {
		return new Flight("MX555", trip.getBegin(), trip.getEnd());
	}
}
```

## 5. Create the Services

```java
package org.acme.travel.service;

import java.util.Date;

import javax.enterprise.context.ApplicationScoped;

import org.acme.travel.Flight;
import org.acme.travel.Trip;

/**
 * FlightBookingService
 */
@ApplicationScoped
public class FlightBookingService {

    public Flight bookFlight(Trip trip) {
        return new Flight("MX555", "1A", "16A", new Date(), new Date());
    }
}
```

Then:

```java
package org.acme.travel.service;

import javax.enterprise.context.ApplicationScoped;

import org.acme.travel.Address;
import org.acme.travel.Hotel;
import org.acme.travel.Trip;

/**
 * HotelBookingService
 */
@ApplicationScoped
public class HotelBookingService {

    public Hotel bookHotel(Trip trip) {
        return new Hotel("Perfect hotel", new Address("street", trip.getCity(), "12345", trip.getCountry()), "09876543", "XX-012345");
    }
}
```

These two services will be used in the subprocesses (second image).

## How to Deploy It on OpenShift

The previous section explained how to design components in a Kogito application. Now we'll deploy the Kogito Travel Agency example from the [official Kogito GitHub repository](https://github.com/kiegroup/kogito-examples/tree/master/kogito-travel-agency).

### Requirements

- [OpenShift CLI](https://docs.openshift.com/container-platform/4.2/cli_reference/openshift_cli/getting-started-cli.html)
- [Docker](https://docker.io)
- [Kogito CLI](https://github.com/kiegroup/kogito-cloud-operator#kogito-cli-installation)
- An OpenShift instance and project

### 1. Log In to OpenShift and Create a Project

```sh
> oc login youropenshiftinstance.com # login
> oc new-project my-jch-travel-agency
```

### 2. Deploy the Kogito Operator

```sh
> kogito use-project my-jch-travel-agency
```

### 3. Deploy the Data Index

This step creates a new Kogito Data Index instance and links it to the infrastructure components using the `useKogitoInfra` field:

```sh
> oc apply -n my-jch-travel-agency -f - <<EOF
apiVersion: app.kiegroup.org/v1alpha1
kind: KogitoDataIndex
metadata:
  name: data-index
spec:
  # For more information please read: https://docs.jboss.org/kogito/release/latest/html_single/#con_kogito-travel-agency
  replicas: 1
  kafka:
    # will set this instance to auto provision an infra structure in the namespace
    useKogitoInfra: true
  infinispan:
    # will set this instance to auto provision an infra structure in the namespace and attach Infinispan credentials to it
    useKogitoInfra: true
EOF
```

### 4. Deploy the Travels and Visa Kogito Applications

Deploy the Travels application:

```sh
> oc apply -f https://raw.githubusercontent.com/kiegroup/kogito-examples/master/kogito-travel-agency/extended/operator/travels.yaml
```

Configuration:

```yml
apiVersion: app.kiegroup.org/v1alpha1
kind: KogitoBuild
metadata:
  name: travels
spec:
  type: RemoteSource
  gitSource:
    contextDir: kogito-travel-agency/extended/travels
    uri: "https://github.com/kiegroup/kogito-examples/"
  # set your maven nexus repository to speed up the build time
  #mavenMirrorURL:
---
apiVersion: app.kiegroup.org/v1alpha1
kind: KogitoRuntime
metadata:
  name: travels
spec:
  infinispan:
    useKogitoInfra: true
  kafka:
    useKogitoInfra: true
```

Deploy the Visa application:

```sh
> oc apply -f https://raw.githubusercontent.com/kiegroup/kogito-examples/master/kogito-travel-agency/extended/operator/visas.yaml
```

Configuration:

```yml
apiVersion: app.kiegroup.org/v1alpha1
kind: KogitoBuild
metadata:
  name: visas
spec:
  type: RemoteSource
  gitSource:
    contextDir: kogito-travel-agency/extended/visas
    uri: "https://github.com/kiegroup/kogito-examples/"
  # set your maven nexus repository to speed up the build time
  #mavenMirrorURL:
---
apiVersion: app.kiegroup.org/v1alpha1
kind: KogitoRuntime
metadata:
  name: visas
spec:
  infinispan:
    useKogitoInfra: true
  kafka:
    useKogitoInfra: true

```

> OpenShift uses the Git source in GitHub to build the application for us.

### 5. Visit the Travel Agency URL

We can monitor the build status with:

```sh
> watch oc get build
```

After the applications finish building, their routes are exposed for public access.

```sh
> oc get routes
```

Output:

``` plain
NAME         HOST/PORT                                                                          PATH      SERVICES     PORT      TERMINATION   WILDCARD
data-index   data-index-my-jch-travel-agency.xxx             data-index   8080                    None
travels      travels-my-jch-travel-agency.xxx                travels      http                    None
visas        visas-my-jch-travel-agency.xxx                  visas        http                    None
```

We're done! We can now open the travel agency page at `travels-my-jch-travel-agency.xxx`:

![Travel Site]({{ site.url }}{{ site.baseurl }}/images/kogito_travel_website.png)

We can also open the Visa page:

![Visa Site]({{ site.url }}{{ site.baseurl }}/images/kogito_visas_website.png)

Try the example, scale the components up and down, and have fun!

## Conclusions

What happens behind the scenes? Kogito is cloud-ready and provides images that simplify building and deploying applications. Here's a brief overview:

- **Build Kogito Runtimes:** This produces a JAR and Protocol Buffers files (in `target/classes/persistence`) to register DTOs in Data Index and Infinispan.
- **Inject the Protocol Buffers files** into the watched folder so Data Index can register the new types in Infinispan.
- **Deploy the Kogito application:** Kogito currently supports Quarkus and Spring Boot applications.
