---
layout: post
title: Deploy Quarkus Applications with Databases in Kubernetes
date: 2023-02-06
tags: [ Containers, Quarkus ]
---

Quarkus is a high-performance, cloud-native framework. I'm part of the Quarkus development team and have written several posts about it, so let's get straight to the topic.

Despite the many posts about building and deploying Quarkus applications on Kubernetes, there seems to be little information about what to do when an application depends on services such as databases. Let's address that in this post.

# Prerequisites

- Maven 3.5+
- Java 11+
- Be connected to a Kubernetes cluster using [kubectl](https://kubernetes.io/docs/reference/kubectl/).
- Be logged in to a container registry such as Quay.io or Docker Hub.

# Index

- [Create Quarkus Application](#Create-Quarkus-Application)
- [Add Kubernetes extension](#Add-Kubernetes-extension)
- [Configure Container Image extension](#Configure-Container-Image-extension)
- [(Optional) Start the database when installing our application](#optional-start-the-database-when-installing-our-application)
- [Add the ConfigMap with the Data Source Configuration](#add-the-configmap-with-the-data-source-configuration)

# Create Quarkus Application

Our use case is simple: we'll build a Quarkus application that stores and retrieves fruit from a database. We'll use the following Quarkus extensions:

- [RESTEasy Reactive Jackson](https://quarkus.io/guides/resteasy-reactive): REST and JSON support.
- [Hibernate ORM REST Data with Panache](https://quarkus.io/guides/rest-data-panache): Database support and automatic REST endpoint generation from entities.

First, create the Quarkus application from scratch using the Quarkus Maven plugin:

```s
mvn io.quarkus.platform:quarkus-maven-plugin:2.16.1.Final:create -Dextensions=resteasy-reactive-jackson,quarkus-hibernate-orm-rest-data-panache
```

After providing the group ID and artifact name, move into the generated directory.

Because we selected the `resteasy-reactive-jackson` extension, Quarkus automatically creates the Hello resource. Run the application in dev mode:

```s
mvn quarkus:dev
```

When you call the Hello resource, you should see `Hello from RESTEasy Reactive`:

```s
curl localhost:8080/hello
> Hello from RESTEasy Reactive
```

Now let's create our first entity, `Fruit`, with a single `name` column (plus the `id` primary key inherited from `PanacheEntity`):

```java
import javax.persistence.Entity;

import io.quarkus.hibernate.orm.panache.PanacheEntity;

@Entity
public class Fruit extends PanacheEntity {
    public String name;
}
```

We'll also expose the `Fruit` entity through REST endpoints using the REST Data with Panache extension.

```java
import io.quarkus.hibernate.orm.rest.data.panache.PanacheEntityResource;

public interface FruitResource extends PanacheEntityResource<Fruit, Long> {
}
```

The `PanacheEntityResource` interface requires the entity type and the primary key type, which is `Long` (see the `PanacheEntity` implementation).

Additionally, let's add some initial data by creating the SQL script `import.sql` in `src/main/resources`:

```sql
insert into Fruit(id, name) values (1, 'apple');
insert into Fruit(id, name) values (2, 'banana');
```

If we run the project again in Quarkus dev mode, we'll see this exception:

``` plain
ERROR [io.qua.dep.dev.IsolatedDevModeMain] (main) Failed to start quarkus: java.lang.RuntimeException: io.quarkus.builder.BuildException: Build failure: Build failed due to errors
  [error]: Build step io.quarkus.hibernate.orm.deployment.HibernateOrmProcessor#configurationDescriptorBuilding threw an exception: io.quarkus.runtime.configuration.ConfigurationException: Model classes are defined for the default persistence unit, but no default datasource was found. The default EntityManagerFactory will not be created. To solve this, configure the default datasource. Refer to https://quarkus.io/guides/datasource for guidance.
```

This happens because we haven't configured a JDBC driver yet. Quarkus points us to the [datasource guide](https://quarkus.io/guides/datasource) for more information. The guide lists several available drivers; let's use the `jdbc-postgresql` driver:

```s
mvn quarkus:add-extension -Dextensions='jdbc-postgresql'
```

If we run the project again in dev mode, the Fruit resource should contain the initial data:

```s
curl localhost:8080/fruit
> [{"id":1,"name":"apple"},{"id":2,"name":"banana"}]
```

It works! Unfortunately, this works only in dev mode. Because we selected the PostgreSQL JDBC driver, dev mode automatically starts a PostgreSQL instance in Docker on our local machine and configures Quarkus to use it.

When we run the application directly from the JAR file:

```s
# Let's first build the app
mvn clean install
# And now, let's run it
java -jar target/quarkus-app/quarkus-run.jar 
# it will fail! :(
> Model classes are defined for the default persistence unit <default> but configured datasource <default> not found: the default EntityManagerFactory will not be created. To solve this, configure the default datasource. Refer to https://quarkus.io/guides/datasource for guidance.
```

we need to configure Quarkus for the Kubernetes environment. Let's see how in the following sections!

For demo purposes, we'll also add two properties to import initial data from `import.sql` and drop and recreate the schema each time the application starts:

``` properties
quarkus.hibernate-orm.sql-load-script=import.sql
quarkus.hibernate-orm.database.generation=drop-and-create
```

# Mapping Data Source properties

Internally, dev mode sets the following three properties after starting PostgreSQL:

- `quarkus.datasource.jdbc.url`
- `quarkus.datasource.username`
- `quarkus.datasource.password`

We need to set these properties when running the application in Kubernetes as well. However, we might not know the PostgreSQL JDBC URL, username, or password when building the application.

To provide the values at installation time rather than build time, we can map these properties to environment variables:

``` properties
quarkus.datasource.jdbc.url=${POSTGRESQL_URL}
quarkus.datasource.username=${POSTGRESQL_USERNAME}
quarkus.datasource.password=${POSTGRESQL_PASSWORD}
```

If we run the application now, it still fails to start because the environment variables are not set. That's expected. Let's see how to provide them in Kubernetes.

# Add Kubernetes extension

To deploy applications in Kubernetes, we need resources such as Services, Ingresses, and Deployments. Fortunately, Quarkus has [a Kubernetes extension](https://quarkus.io/guides/deploying-to-kubernetes) that generates these resources when building the application:

```s
mvn quarkus:add-extension -Dextensions='kubernetes'
mvn clean install
```

After the build, the generated Kubernetes resources are available at `target/kubernetes/kubernetes.yml`.

As we saw in the previous section, we need to provide several environment variables. We'll use a ConfigMap resource created before the application is installed. To tell Quarkus to read the values from a ConfigMap, add these properties:

``` properties
quarkus.kubernetes.env.configmaps=postgresql-datasource-props
```

After rebuilding the project, the generated Deployment resource in `target/kubernetes/kubernetes.yml` will contain the following container:

```yaml
containers:
  - envFrom:
      - configMapRef:
          name: postgresql-datasource-props
```

# Configure Container Image extension

We've generated the Kubernetes resources, but we also need to build and push a container image so Kubernetes can pull it. Quarkus makes this easy with its [container image extensions](https://quarkus.io/guides/container-image). Here we'll use the [Container Image Docker extension](https://quarkus.io/guides/container-image#docker):

```s
mvn quarkus:add-extension -Dextensions='container-image-docker'
```

Configure the image to build with this property:

``` properties
quarkus.container-image.image=<REGISTRY>/<GROUP>/<NAME>:<TAG>
# example: quarkus.container-image.image=quay.io/user/app:1.0
```

Set `quarkus.container-image.push=true` to push the built image to the registry.

```s
mvn clean install -Dquarkus.container-image.push=true
```

The container image should now be published in our registry.

# (Optional) Start the database when installing our application

There are many ways to install databases in Kubernetes, including database operators and Helm.
If you already have a database instance, you can skip this step. Otherwise, let's include the database deployment as part of the Quarkus application installation.

We'll use a basic setup to start a PostgreSQL instance. First, create `kubernetes.yml` (or `common.yml`) in `src/main/kubernetes`, then add the following Deployment resource:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: postgres
spec:
  replicas: 1
  selector:
    matchLabels:
      service: postgres
  template:
    metadata:
      labels:
        service: postgres
    spec:
      containers:
        - name: postgres
          image: postgres:15.1
          ports:
            - containerPort: 5432
          env:
            - name: POSTGRES_DB
              value: example
            - name: POSTGRES_USER
              value: user
            - name: POSTGRES_PASSWORD
              value: pass
---
apiVersion: v1
kind: Service
metadata:
  name: postgres
spec:
  type: ClusterIP
  ports:
    - port: 5432
  selector:
    service: postgres
```

As you can see, we have provided the database name `example`, the user `user` and the password `pass`. So, we need to bind these values to the environment properties we have configured in [this section](#Mapping-Data-Source-properties).

# Add the ConfigMap with the Data Source Configuration

Let's provide the PostgreSQL configuration in a ConfigMap named `postgresql-datasource-props`.

We'll add this ConfigMap to `src/main/kubernetes/kubernetes.yml` so it is included in the generated `target/kubernetes/kubernetes.yml` and everything can be deployed at once. Alternatively, create the ConfigMap just before installing the application.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: postgresql-datasource-props
data:
  POSTGRESQL_URL: "jdbc:postgresql://postgres:5432/example"
  POSTGRESQL_USERNAME: "user"
  POSTGRESQL_PASSWORD: "pass"
```

After building the project, the ConfigMap should appear in `target/kubernetes/kubernetes.yml`.

# Deploy the Quarkus application with database

Finally, deploy the Quarkus application and database in a single step:

Make sure you're connected to Kubernetes and have selected the namespace where the application will be deployed.

``` bash
mvn clean install -Dquarkus.container-image.push=true -Dquarkus.kubernetes.deploy=true
```

# Conclusion

We've seen how easy it is to deploy Quarkus applications that need a database in Kubernetes. In a future post, I'll introduce the [Quarkus Helm extension](https://github.com/quarkiverse/quarkus-helm), which makes this even easier.
