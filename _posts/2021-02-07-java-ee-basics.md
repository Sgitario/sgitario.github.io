---
layout: post
title: Java EE Basics
date: 2021-02-07
tags: [ Java ]
---

I've enrolled in a full learning path that culminates in certifications. The first exam covers `Programming in Java EE`. Even when we're already familiar with a topic, reviewing the basics can help us learn something we missed or forgot.

# Programming in Java EE

The course covers moving from a simple Java SE command-line application to a multi-tiered enterprise application using Java EE specifications such as:
- Enterprise Java Beans
- Java Persistence API
- Java Messaging Service
- JAX-RS for REST services
- Contexts
- Dependency Injection
- Security

## Transitioning to Multi-tiered Applications

- Enterprise applications are designed to handle transactional workloads, integrate multiple components, and support security, distributed architectures, and scalability.
- **Java EE** is a set of APIs built on top of Java SE. It provides a runtime environment for multi-threaded, transactional, secure, and scalable enterprise applications. An application server that passes the Java EE Technology Compatibility Kit (TCK) is considered Java EE-compliant. Java EE supports multiple profiles, or subsets of APIs. For example, Java EE 7 defines the full and web profiles.
- Java EE 7 has two profiles: `full` and `web`. The APIs included in Java EE 7 are:

``` plain
Batch API
Java API for JSON Processing (JSON-P)
Concurrency utilities
WebSocket API
Java Messaging Service (JMS)
Java Persistence API (JPA)
Java Connector Architecture (JCA)
Java API for RESTful web services (JAX-RS)
Java API for XML web services (JAX-WS)
Servlet API
Java Server Faces (JSF)
Java Server Pages (JSP)
Contexts and Dependency Injection (CDI)
Java Transaction API (JTA)
Enterprise Java Beans (EJB)
Bean Validation API
```

- The Java Community Process:

The Java Community Process (JCP) is an open, participatory process for developing, maintaining, and revising Java technology specifications. It fosters the evolution of the Java platform in cooperation with the international Java developer community.

Any individual or organization can join the JCP and participate in the standardization process. The JCP manages API specifications through Java Specification Requests (JSRs).

Members can submit proposals for JSRs for Java APIs. The JCP Executive Committee (EC), made up of senior Java community leaders elected by JCP members, reviews each proposal. Once approved, a team of JCP members called an Expert Group (EG) manages it.

The expert group defines, finalizes, and maintains the API specification under the leadership of a Specification Lead (SL). When the JSR is ready for release, the executive committee approves it and it becomes a JCP standard. Each JSR can be updated based on developers' needs and current technology trends.

All individual APIs that constitute the Java EE 7 specification, itself managed in a separate JSR, have been developed under the JCP process and have individual JSRs managed by separate expert groups specializing in a particular technology domain.

The JCP and expert groups also publish a Technology Compatibility Kit (TCK), a test suite that verifies whether an implementation conforms to its specification. For example, an application server is "Java EE 7 compatible" only if it passes the Java EE 7 TCK without errors or failures.

- **Multi-tiered architectures:** As an application scales to handle more users, each tier can be scaled independently by adding servers (a process known as "scale out"). Components in different tiers can also be upgraded independently.

``` plain
web-centric architecture
Business-to-Business (B2B)
```

## Packaging and Deploying a Java EE Application

- **Application server:** Provides the runtime environment and infrastructure needed to host and manage Java EE enterprise applications. Red Hat JBoss Enterprise Application Platform 7 (JBoss EAP 7, or simply EAP) is based on the WildFly open-source project. Key EAP concepts include:

``` java
modules: versioned apps (it includes the EAP core)
containers: interface between application components and low-level infra services. Ex: Web or EJB containers.
```

- **Java Naming and Directory Interface (JNDI):** A Java API for directory services that lets components look up local or remote resources by logical name. For example:

```xml
<subsystem xmlns="urn:jboss:domain:datasources:4.0">
<datasources>
   <datasource jndi-name="java:jboss/datasources/ExampleDS" pool-name="ExampleDS" enabled="true" use-java-context="true">
       <connection-url>jdbc:h2:mem:test;DB_CLOSE_DELAY=-1;DB_CLOSE_ON_EXIT=FALSE</connection-url>
       <driver>h2</driver>
       <security>
           <user-name>sa</user-name>
           <password>sa</password>
       </security>
   </datasource>
</datasources>
<!-- Another example -->
<jms-queue name="helloWorldQueue" entries="java:jboss/jms/queue/helloWorldQueue"/>
```

```java
public class TestDS {

    @Resource(name="java:jboss/datasources/ExampleDS")
    private javax.sql.DataSource ds;

    @Resource(mappedName = "java:jboss/jms/queue/helloWorldQueue")
    private Queue helloWorldQueue;

    // Use the DataSource reference to create a Connection etc..
```

- Packaging and Deploying Java EE Applications

``` plain
jar: java code, XML deployment descriptors, or code-level annotations
war: jar files, XML deployment descriptor files under the WEB-INF or WEB-INF/classes/META-INF folders
ear: jar files, war files, XML deployment descriptors in the META-INF folder
```

- Maven deploys applications to JBoss EAP using the WildFly Maven plugin, which can deploy and undeploy applications. It supports all three deployment unit types: JAR, WAR, and EAR.

## Creating Enterprise Java Beans

- **Enterprise JavaBeans (EJBs):** A place to implement application business logic. There are two types:

``` plain
session (sync): stateless, stateful, singleton
message driven bean (MDB) (async):
```

- Access an EJB both locally and remotely. For example:

```java
@Stateless
public class TodoBean {
// ...
}
```

```java
public class TodoClient {

  @EJB
  TodoBean todo;
  //invoke EJB methods
}
```

For remote access, a common interface must be available to both the client and server:

```java
@Stateless
@Remote(Calculator.class)
public class CalculatorBean implements Calculator {
// ...
}
```

```java
public class CalculatorClient {

  public static void main(String[] args) throws Exception {
    // /<application-name>/<module-name>/<bean-name>!<fully-qualified-interface-name>
    String JNDI_URL= "myapp/calculator-ejb/CalculatorBean!com.sgitario.training.ejb.Calculator";

    try {
      Context ic = new InitialContext();
      Calculator calc = (Calculator) ic.lookup(JNDI_URL);
      System.out.println("Response from server = " + calc.add(1,2);
      ...
    }
    catch (Exception e) {
      // handle the exception
    }

  }
}
```

You also need to add a `jndi.properties` file to the client's classpath. It should contain the hostname, IP address, port, and any security details required to access the remote application server running the EJB.

``` properties
java.naming.factory.initial=org.jboss.naming.remote.client.InitialContextFactory
java.naming.provider.url=http-remoting://10.2.0.15:8080
jboss.naming.client.ejb.context=true
```

- **EJB lifecycle:**

For Stateful:
``` plain
Does Not Exist -> Ready -> Passivated
```

For Stateless:
``` plain
Does Not Exist -> Ready -> Bean Pool (Inactive)
```

For Singleton:
``` plain
Does Not Exist -> Ready
```

All can be controlled via annotations `@PostConstruct`, `@PreDestroy`, ...

- **Container-managed and bean-managed transactions:** EJBs support two transaction-management approaches:

**Container-managed transactions (CMT):** Managed automatically by the container. Configure them with `@TransactionAttribute` and values such as `REQUIRED`, `REQUIRES_NEW`, `MANDATORY`, `NOT_SUPPORTED`, `SUPPORTS`, or `NEVER`.

**Bean-managed transactions (BMT):** Managed explicitly by the developer. For example:

```java
@Stateless
@TransactionManagement(TransactionManagementType.BEAN)
public class BeanManagedEJB {

    @Inject
    private UserTransaction tx;

    public Integer saveOrder(Order order) {
      try {
            tx.begin();

            Integer orderId = createOrder(order);
            raisePurchaseOrder(orderId);

            sendEMail("Your order # " + orderId + "has been placed successfully..." );

            tx.commit();

            return orderId;
        } catch (Exception e) {
            tx.rollback();
            return null;
        }
```

## Managing Persistence

- Describe the Persistence API: Java EE provides the Java Persistence API (JSR 338) specification that is implemented by various ORM providers. There are many ORM software offerings available in the market, such as EclipseLink and Hibernate. A fully implemented ORM provides optimization techniques, caching, database portability, query language in addition to object persistence. The three key concepts related to the Java Persistence API are entities, persistence units, and persistence context.

- Describing Entity Manager:

```java
@Stateless
public class ItemService {
  //ItemPU is the name of the persistence unit
    EntityManagerFactory emFactory = Persistence.createEntityManagerFactory("ItemPU");
    EntityManager em = emFactory.createEntityManager();
    ....
}
```

or

```java
public class EMProducer {
     @Produces
     @PersistenceContext(unitName= "ItemPU")
     private EntityManager em;
}
```

And then:

```java
@Stateless
public class ItemService{
   @Inject
   private EntityManager em;

   public void registerItem(Item item) throws Exception {
     ...
     em.persist(item);
     ....
   }
   public void removeItem(Long id) throws Exception {
     ...
     em.remove(findById(id));
     ....
   }
   public void updateItem(Item item) {
    em.merge(item);
   }
}
```

- Describing Persistence Unit: A Persistence unit is configured in a persistence.xml file in the application's META-INF directory. 

```xml
<?xml version="1.0" encoding="UTF-8"?>
<persistence version="2.1"
	xmlns="http://xmlns.jcp.org/xml/ns/persistence" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
	xsi:schemaLocation="http://xmlns.jcp.org/xml/ns/persistence
	http://xmlns.jcp.org/xml/ns/persistence/persistence_2_1.xsd">
	<persistence-unit name="Items" transaction-type="JTA">
		<jta-data-source>java:jboss/datasources/MySQLDS</jta-data-source>
		<properties>
			<property name="hibernate.dialect" value="org.hibernate.dialect.MySQLDialect" />
			<property name="hibernate.hbm2ddl.auto" value="update" />
			<property name="hibernate.show_sql" value="true" />
			<property name="hibernate.format_sql" value="true" />
		</properties>
	</persistence-unit>
</persistence>
```

- Types of transactions: Resource Local Transactions (single data source) and JTA Transactions (multiple within the same container).

- Persist data to a data store using entities. Entity states: New, Managed, Removed, Detached

- EntityManager Interface and Key Methods: persist(), find(), contains(), merge(), remove(), clear(), refresh()

- Annotate beans to validate data. Manual invocation:

```java
Person p = new Person();
p.setPersonName("RH");
ValidatorFactory validatorFactory = Validation.buildDefaultValidatorFactory();
Validator validator = validatorFactory.getValidator();
Set<ConstraintViolation<Person>> constraintViolations = validator.validate(p);
for (ConstraintViolation<Person> cv : constraintViolations) {
    log.error(cv.getMessage());
}
```

- Create a query using the Java Persistence Query Language:

```java
Query query=entityManager.createQuery("SELECT e from Employee e");
List<Employee> persons = query.getResultList();

TypedQuery<Employee> query=entityManager.createQuery("SELECT e from Employee e where e.salary >?1 or e.empName=?2", Employee.class);

Query query=entityManager.createQuery("SELECT e from Employee e where e.salary >:sal");
query.setParameter("sal", salary);

Query query=entityManager.createQuery("SELECT e from Employee e where e.salary >?1");
query.setParameter(1, salary);
```

## Managing Entity Relationships

- Configure one-to-one and one-to-many entity relationships: @OneToOne, @OneToMany, @ManyToOne, @ManyToMany, @JoinColumn
- Using the Join Fetch Clause in JPQL Queries to Eagerly Fetch Related Entities:

```java
TypedQuery<Make> query = em.createQuery("SELECT ma FROM Make ma JOIN FETCH ma.models WHERE ma.id = :id" , Make.class);
```

- Describe many-to-many entity relationships.

## Creating REST Services

- **JAX-RS RESTful web services:** JAX-RS is the Java API for creating lightweight RESTful web services. In Red Hat JBoss EAP 7, JAX-RS is implemented by RESTEasy, which complies with JSR 311 (Java API for RESTful Web Services 2.0) and provides additional features for efficient REST service development.

```java
@ApplicationPath("/api")
public class Service extends Application {
	// ...
}
```

or in web.xml:

```xml
<web-app version="3.0" xmlns="http://java.sun.com/xml/ns/javaee"
        xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
        xsi:schemaLocation="http://java.sun.com/xml/ns/javaee http://java.sun.com/xml/ns/javaee/web-app_3_0.xsd">
  <servlet>
      <servlet-name>javax.ws.rs.core.Application</servlet-name>
  </servlet>
  <servlet-mapping>
      <servlet-name>javax.ws.rs.core.Application</servlet-name>
      <url-pattern>/api/*</url-pattern>
  </servlet-mapping>
  ...
</web-app>
```

Services:

```java
@Path("hello")
@Consumes(MediaType.APPLICATION_JSON)
@Produces(MediaType.APPLICATION_JSON)
public class HelloWorld {

  @GET
  public String hello() {
     return "Hello World!";
  }
}
```

Clients:

```java
Client client = ClientBuilder.newClient();
WebTarget webTarget = client.target("http://localhost:8080/todo/api/users");

// paths
WebTarget items = webTarget.path("items");

// headers
String encodedCred = new BASE64Encoder().encode(userpass.getBytes());
itemTarget.request().header("Authorization", "Basic " + encodedCred);

// methods
Response response = webTarget.request().get();
Response response = webTarget.request().post(Entity.json(item));

// response
Item foundItem = response.readEntity(Item.class);

// close client
client.close();
```

- **JAX-WS web services:** JAX-WS is the Java API for XML-based web services that use the Simple Object Access Protocol (SOAP). JBossWS is the JSR 224-compliant implementation of JAX-WS in Red Hat JBoss EAP 7. JAX-WS services use an XML definition file written in Web Services Description Language (WSDL) to define how applications communicate.

## Implementing Contexts and Dependency Injection

The Contexts and Dependency Injection (CDI) specification is one of the specifications included in Java EE. CDI was introduced in Java EE 6, although similar concepts had already appeared in frameworks such as Spring and Google Guice. Java Specification Request (JSR) 299 was finalized in December 2009, and JSR 346 defines CDI for Java EE 7. Therefore, every Java EE 7-compliant application server, including JBoss EAP, must support contexts and dependency injection natively.

- Using Dependency Injection: @Inject, using Qualifiers, using Producers

- Comparing resource injection and CDI:

CDI is similar to resource injection, which injects resources such as a `@PersistenceContext` using `persistence.xml`. Both approaches create container-managed dependencies and loosely couple application components, but they differ in important ways. Resource injection uses JNDI names and is not type-safe like CDI. CDI resolves dependencies by type and can inject regular Java classes directly, while resource injection refers to resources by their JNDI names.

- Comparing EJB and CDI

Differentiating EJB and CDI is important because there is an overlap in features between the two specifications. In Java EE 7 applications built to run on JBoss EAP, it is common for developers to use both technologies in conjunction with each other. All EJBs are CDI beans, and therefore have access to dependency injection and are eligible to be injected themselves.

The EJB specification builds upon the CDI specification and provides even more functionality, distinguishing between stateless and stateful beans. EJBs also provide other functionality such as concurrency features, bean pooling, security, as well as others that are not included in CDI. When creating a bean, it is a good practice to not use an EJB if the features of an EJB are not required. Instead, use CDI for managing contexts and dependency injection.

- Apply scopes to beans appropriately: Request, Session, Conversation, Application, Singleton
- Naming Beans: @Named

### Naming Beans

The @Named annotation provides a mechanism for EJBs to be referenced using expression language (EL) found in front-end libraries, such as Java Server Faces (JSF) pages.

## Creating Messaging Applications with JMS

Messaging technology, or message-oriented middleware (MOM), is essential in enterprise software. By enabling asynchronous processing between loosely coupled systems, messaging helps developers build more efficient, scalable, and reliable applications.

The Java EE specification defines the Java Message Service (JMS) API as a standard way for Java applications to connect to and use enterprise messaging systems. JMS was introduced in 2002 as JSR 914. The version used by Java EE 7, JMS 2.0, is maintained under JSR 343.

``` plain
JMS Client: Java programs or applications that send or receive messages.
Message: 	Data, typically in a standardized format, sent between applications or clients.
JMS Provider:	The messaging component or technology that implements the JMS API. When working with JBoss EAP, a JMS provider is built into the server, or an external provider can be configured.
Administered Object: A preconfigured JMS object defined in the container configuration and is used by an application. Typically, connection factories and destinations are administered objects that are defined at the server level and are made available by the container for use by the deployed applications.
Connection Factory: A Java object used by a client to create new connections to the JMS provider.
Destination: A Java object used by a client to specify the queue or topic where the client sends or receives messages.
```

- **Using JMS with the embedded Apache Artemis message broker in JBoss EAP 7:** EAP manages Artemis through the `messaging-activemq` subsystem. The `standalone-full.xml` configuration enables this subsystem by default. We can use that configuration or enable `messaging-activemq` in a custom `standalone.xml` file:

```xml
<subsystem xmlns="urn:jboss:domain:messaging-activemq:1.0">
  <server name="default">
    ...Some configuration omitted...
    <jms-queue name="ExpiryQueue" entries="java:/jms/queue/ExpiryQueue"/>
    <jms-queue name="DLQ" entries="java:/jms/queue/DLQ"/>
    <jms-queue name="helloWorldQueue" entries="queue/helloWorldQueue java:jboss/jms/queue/helloWorldQueue"/>
    <jms-queue name="TodoListQueue" entries="queue/TodoListQueue java:jboss/jms/queue/TodoListQueue"/>1
    <connection-factory name="InVmConnectionFactory" entries="java:/ConnectionFactory" connectors="in-vm"/>2
     <connection-factory name="RemoteConnectionFactory" entries="java:jboss/exported/jms/RemoteConnectionFactory" connectors="http-connector"/>
     <pooled-connection-factory name="activemq-ra" transaction="xa" entries="java:/JmsXA java:jboss/DefaultJMSConnectionFactory" connectors="in-vm"/>
  </server>
</subsystem>
```

- Describe the components that make up the JMS API.

ConnectionFactory:

```java
@Resource(lookup = "java:jboss/ConnectionFactory")
private static ConnectionFactory connectionFactory;
```

or via JNDI:

```java
final Properties env = new Properties();
env.put(Context.INITIAL_CONTEXT_FACTORY, INITIAL_CONTEXT_FACTORY);
env.put(Context.PROVIDER_URL, System.getProperty(Context.PROVIDER_URL, PROVIDER_URL));
env.put(Context.SECURITY_PRINCIPAL, userName);
env.put(Context.SECURITY_CREDENTIALS, password);
namingContext = new InitialContext(env);

// Perform the JNDI lookups
String cfString = System.getProperty("connection.factory", DEFAULT_CONNECTION_FACTORY);
ConnectionFactory connectionFactory = (ConnectionFactory) namingContext.lookup(cfString);
```

Destination:

```java
@Resource(lookup = "jms/MyQueue")
private static Queue queue;

@Resource(lookup = "jms/MyTopic")
private static Topic topic;
```

Context:

```java
JMSContext context = connectionFactory.createContext();
```

Message Producer:

```java
JMSProducer producer = context.createProducer();
producer.send(dest, message);
```

Message Consumer:

```java
JMSConsumer consumer = context.createConsumer(dest);
Message m = consumer.receive();
```
Headers:

``` plain
JMSMessageID: The unique identifier for each message sent by a provider, set automatically.
JMSDestination: The destination where the message is being sent.
JMSPriority: The priority level of the message. This can be used to reorder messages and advance more important messages to the top of the queue.
JMSDeliveryMode: The persistence settings of the message, controlling how the message is handled by the provider.
JMSDeliveryTime: The timestamp when the message was delivered by the JMS provider.
JMSTimeStamp: The timestamp when the message is given to the JMS provider.
JMSExpiration: The time when the message should be considered expired.
JMSCorrelationID: The ID of another message, used to relate two messages, typically set by the client.
JMSReplyTo: The destination where replies to messages can be sent.
JMSRedelivered: The status of whether or not the message is currently a re-delivery.
```

Body:

``` plain
Message: An empty body. This type of message is only headers and properties and is used when a message body is not needed by the application.
BytesMessage: A stream of bytes, typically used to encode a body to match an existing message format.
StreamMessage: A stream of Java primitives, to be read sequentially.
TextMessage: A Java String object, which can include JSON, or XML data.
ObjectMessage: Any serializeable Java object.
MapMessage: A set of key-value pairs, where the keys are String objects and the values are Java primitives.
```

```java
TextMessage hello = context.createTextMessage();
hello.setText("Hello World!");
context.createProducer().send(hello);
```

- Create a JMS client that produces and consumes messages using the JMS API:

```java
@Resource(mappedName = "java:jboss/jms/queue/helloWorldQueue")
private Queue helloWorldQueue;

@Resource(mappedName = "java:comp/DefaultJMSConnectionFactory")
private static ConnectionFactory connectionFactory;

@Inject
@JMSConnectionFactory("jms/MyConnectionFactory")
private JMSContext context;

JMSProducer producer = context.createProducer();

TextMessage message = context.createTextMessage(msg);

producer.send(helloWorldQueue, message);

JMSConsumer consumer = context.createConsumer(helloWorldQueue);

try {
	TextMessage msg = (TextMessage) consumer.receiveNoWait();
	if(msg != null) {
		System.out.println("Received Message: "+ msg);
		return msg.getBody(String.class);
	}else {
		return null;
	}
}
catch (Exception e) {
	e.printStackTrace();
	return null;
} finally {
	consumer.close();
}

```

- Create, package, and deploy a message driven bean.

The JMS `MessageConsumer` interface differs from a message-driven bean (MDB) in several ways. Developers must invoke the `MessageConsumer` manually, while the container creates MDBs automatically. A JMS consumer checks for messages synchronously and is typically single-threaded unless we implement concurrency ourselves. An MDB is asynchronous and multi-threaded, making it a more robust choice for Java EE applications that need to consume messages asynchronously.

```java
@MessageDriven(name = "QueueListener", activationConfig = {
  @ActivationConfigProperty(propertyName = "destinationLookup", propertyValue = "queue/helloWorldQueue"),
  @ActivationConfigProperty(propertyName = "destinationType", propertyValue = "javax.jms.Queue")
})
public class QueueListener implements MessageListener {

	private final static Logger LOGGER = Logger.getLogger(this.class.getName());

	public void onMessage(Message rcvMessage) {
		TextMessage msg = null;

		try {
			if (rcvMessage instanceof TextMessage) {
				msg = (TextMessage) rcvMessage;
				LOGGER.info("Received Message from helloWorldQueue ===> " + msg.getText());
			} else {
				LOGGER.warn("Incorrect Message Type!");
			}
		} catch (JMSException e) {
			throw new RuntimeException(e);
		}
	}
```

Here:

``` plain
destinationLookup: The JNDI name of the queue or topic. This property is mandatory.
connectionFactoryLookup	The JNDI name of the connection factory to use to connect to the destination. This property is optional, and if not specified the pooled connection factory named activemq-ra is used.
destinationType: The type of the destination, either javax.jms.Queue or javax.jms.Topic. This property is mandatory.
messageSelector: A string used to select a subset of the available messages. The syntax is similar to SQL syntax and is described in detail in JMS specification, and is beyond the scope of this course. This property is optional.
acknowledgeMode: The type of acknowledgment when not using transacted JMS. Valid values are Auto-acknowledge or Dups-ok-acknowledge. This property is optional. If not specified, the default value is Auto-acknowledge.
```

## Securing Java EE Applications

- **JAAS:** The Java Authentication and Authorization Service (JAAS) is a security API for implementing authentication and authorization in Java applications (JSR 196). It extends the Java EE access-control architecture to support user-based authorization. In JBoss EAP, JAAS provides declarative, role-based security. Declarative security separates security concerns from application code by letting the container manage authorization through annotations and XML descriptors. This contrasts with programmatic security, where each application contains code to manage security.

- **Declarative security:**

In web.xml:
```xml
<security-constraint>
    <web-resource-collection>
         <web-resource-name>All resources</web-resource-name>
         <url-pattern>/*</url-pattern>
     </web-resource-collection>
     <auth-constraint>
            <role-name>*</role-name>
     </auth-constraint>
   </security-constraint>
   <login-config>
      <auth-method>BASIC</auth-method>
      <realm-name>basicRealm</realm-name>
   </login-config>
```
- Via annotations:

``` java
@SecurityDomain: Located at the beginning of the class, this annotation defines the security domain by name to use for the EJB.

@DeclareRoles: Located at the beginning of the class, this annotation defines the roles that are tested for permissions in the class. If this annotation is not used, the roles are checked based on the presence of the @RolesAllowed annotations.

@RolesAllowed: Located either at the beginning of the class or before a method header, this annotation defines a list of one or more roles allowed to access a method. If placed before the class header, methods in the class without an annotation default to this annotation.

@PermitAll: Located either at the beginning of the class or before a method header, this annotation specifies that all roles are allowed to access a method.

@DenyAll: Located either at the beginning of the class or before a method header, this annotation specifies that no roles are allowed to access a method.

@RunAs: Located either at the beginning of the class or before a method header, this annotation specifies the role used when running a method. This annotation is useful when an EJB is calling another EJB and needs to take on a new role for security restrictions in another EJB.
```

Example:
```java
@Stateless
@RolesAllowed({"admin, qa"})
@SecurityDomain("other") 
public class HelloWorldEJB implements HW {
    @PermitAll
    public String HelloWorld(String msg) {
        return "Hello " + msg;
    }
    @RolesAllowed("admin")
    public String GoodbyeAdmin(String msg) {
        return "See you later, " + msg;
    }
	
    public String GoodbyeSecure(String msg) {
        return "Adios, " + msg;
    }

}
```

- Programmatically:

``` plain
isCallerInRole(String role): Returns a boolean indicating whether a user belong to a given role.

getCallerPrincipal(): Returns the currently authenticated user.
```

Example:

```java
@Stateless
public class HelloWorldEJB implements HW {
    @Resource
    EJBContext context;

    public String HelloWorld() {
        if (context.isCallerInRole("admin")) {
          return "Hello " + context.getCallerPrincipal().getName();
        } else {
          return "Unauthorized user.";
        }
    }
}
```

- With RESTEasy annotations: `@PermitAll`, `@RolesAllowed("admin, guest")`, and `@DenyAll`.

- Security Realms in EAP

By default, EAP defines `ApplicationRealm`, which uses the following files to store users and roles:

``` plain
application-users.properties
application-roles.properties
```

We can add other security realms to EAP, but this course primarily uses `ApplicationRealm` for authentication and authorization. The following is its default configuration:

```xml
  <security-realm name="ApplicationRealm">
                <authentication>
                    <local default-user="$local" allowed-users="*" skip-group-loading="true"/>
                    <properties path="application-users.properties" relative-to="jboss.server.config.dir"/>
                </authentication>
                <authorization>
                    <properties path="application-roles.properties" relative-to="jboss.server.config.dir"/>
                </authorization>
  </security-realm>
```

Note that the realm has separate `<authentication>` and `<authorization>` elements. The `<authentication>` element specifies the user properties file, which in this case is `application-users.properties` in the EAP server configuration directory. This file stores usernames and passwords as key-value pairs, for example:

``` plain
<username>=<password>
```

The `<authorization>` element specifies the roles properties file. In this case, it is `application-roles.properties` in the EAP server configuration directory. This file stores users and roles as key-value pairs in the following format:

``` plain
<role>=<user1>,<user2>...
```

- Login Modules: by files, SQL, etc.

While EAP security realms configure user credentials, a security domain defines a set of JAAS declarative security settings. Declarative security separates security details from the application, providing flexibility and keeping business logic readable and maintainable.

EAP includes built-in login modules for authenticating users through a relational database, an LDAP server, or flat files. We can also create a custom module to meet an application's security requirements.

The security domain defines the user authentication method. By default, EAP defines the `other` security domain as follows:

```xml
<security-domain name="other" cache-type="default">
    <authentication>
        ...
        <login-module code="RealmDirect" flag="required">
            <module-option name="password-stacking" value="useFirstPass"/>
        </login-module>
    </authentication>
</security-domain>
```

The `RealmDirect` login module uses an application realm for authentication and authorization decisions. If no realm is specified, it uses `ApplicationRealm` and its user and role properties files.

To enable the `other` security domain in the application, add the following element to `src/main/webapp/WEB-INF/jboss-web.xml`:

```xml
<security-domain>other</security-domain>
```

Finally, configure `WEB-INF/web.xml` with a `<login-config>` element. The following example uses BASIC authentication with `ApplicationRealm`. Users are prompted for credentials when they access a server resource, and the server verifies those credentials against `ApplicationRealm`.

```xml
 <login-config>
      <auth-method>BASIC</auth-method>
      <realm-name>ApplicationRealm</realm-name>
   </login-config>
</web-app>
```
