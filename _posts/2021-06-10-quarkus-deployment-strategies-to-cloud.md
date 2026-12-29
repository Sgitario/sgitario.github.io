---
layout: post
title: Deploy Quarkus Apps into the Cloud
date: 2021-06-10
tags: [ Quarkus ]
---

As part of my role on the QE team at [Quarkus](https://quarkus.io/), I work with many integration tools, frameworks, and cloud platforms such as OpenShift and Kubernetes.

This post explains how to deploy Quarkus applications to cloud platforms. For now, it covers OpenShift and Kubernetes; I'll try to add other Quarkus deployment options, such as AWS and Azure, in the future. I'll also try to keep these steps up to date.

## Getting Started

Before continuing, I'll assume you already have a Quarkus application. If not, start with [the official Quarkus getting-started guide](https://quarkus.io/get-started/).

For example, we can use the [Quarkus CLI](https://quarkus.io/version/main/guides/cli-tooling) to create an application:

``` plain
quarkus create app
```

This command creates a simple Quarkus application in `./code-with-quarkus`.

## OpenShift

For all methods, we recommend creating a new OpenShift project in which to deploy the resources:

``` bash
oc new-project my-project
```

### Using S2I: From Binaries or Sources

OpenShift provides a useful feature called [Source-to-Image (S2I)](https://docs.openshift.com/container-platform/4.7/cicd/builds/understanding-image-builds.html#understanding-image-builds). It can build application images from binaries or a source repository. Let's see how to use it with a Quarkus application.

To use this method, we need to create a BuildConfig for building the Quarkus application image. OpenShift S2I performs the build using a builder image, so we need to select the right one.

For Quarkus, the right images are:

| Quarkus JVM  | Quarkus Native |
| ------------- | ------------- |
| registry.access.redhat.com/ubi8/openjdk-11 | quay.io/quarkus/ubi-quarkus-native-binary-s2i:1.0 |

In this tutorial, we'll use only the JVM build, so we'll use `registry.access.redhat.com/ubi8/openjdk-11`.

- **From Binaries**

Let's create the BuildConfig:

``` bash
oc new-build registry.access.redhat.com/ubi8/openjdk-11 --name quarkus-app --binary=true
```

Or apply the YAML configuration directly:

```yaml
apiVersion: "build.openshift.io/v1"
kind: "BuildConfig"
metadata:
  name: "quarkus-app"
spec:
  source:
    binary: {}
  strategy:
    sourceStrategy:
      from:
        kind: "DockerImage"
        name: "registry.access.redhat.com/ubi8/openjdk-11"
```

Now let's trigger the BuildConfig using our binaries:

```bash
mvn clean install
```

Start the S2I build from the `target/quarkus-app` directory:

``` bash
oc start-build quarkus-app --from-dir=target --follow=true --wait
```

> This assumes that you're using the [default `fast-jar` package type](https://quarkus.io/guides/maven-tooling#fast-jar). Otherwise, select the directory containing the `.jar` file.

When the build finishes, the application image should be available in the project:

``` bash
> oc get imagestream
NAME          IMAGE REPOSITORY                                                                 TAGS     UPDATED
quarkus-app   default-route-openshift-image-registry.apps.XXXX/my-project/quarkus-app          latest   41 minutes ago
```

Finally, deploy the application and expose the service.

``` bash
oc new-app quarkus-app:latest
oc expose svc/quarkus-app
```

Check the generated routes for the application:

``` bash
> oc get routes
NAME           HOST/PORT                                 PATH   SERVICES   PORT       TERMINATION   WILDCARD
quarkus-app    quarkus-app-my-project.apps.XXXX          app               8080-tcp                 None
```

We should now be able to call the application running in our OpenShift instance.

``` bash
> curl quarkus-app-my-project.apps.XXXX/hello
Hello RESTEasy!
```

- **From Sources**

This method is even easier, but our source code must be publicly available in a repository such as [GitHub](https://github.com/). We can then create all the application resources at once:

``` bash
oc new-app registry.access.redhat.com/ubi8/openjdk-11~https://github.com/quarkusio/quarkus-quickstarts.git --context-dir=getting-started --name=quarkus-app
```

> `registry.access.redhat.com/ubi8/openjdk-11` is the builder image. See the introduction for more details.

This command creates the DeploymentConfig, Service, and BuildConfig, then starts the build. To monitor its progress:

``` bash
oc logs -f bc/quarkus-app
```

When the build finishes, expose the service and use it:

``` bash
oc expose svc/quarkus-app
```

Check the generated routes for the application:

``` bash
> oc get routes
NAME           HOST/PORT                                 PATH   SERVICES   PORT       TERMINATION   WILDCARD
quarkus-app    quarkus-app-my-project.apps.XXXX          app               8080-tcp                 None
```

We should now be able to call the application running in our OpenShift instance.

``` bash
> curl quarkus-app-my-project.apps.XXXX/hello/greeting/quarkus
hello quarkus
```

### Using Quarkus OpenShift extension

Is there an even easier way to deploy Quarkus applications to OpenShift? Yes—use the [Quarkus OpenShift extension](https://quarkus.io/guides/deploying-to-openshift).

All we need to do is add the Quarkus OpenShift extension to `pom.xml`:

```xml
<dependency>
    <groupId>io.quarkus</groupId>
    <artifactId>quarkus-openshift</artifactId>
</dependency>
```

Or use the [Quarkus CLI](https://quarkus.io/version/main/guides/cli-tooling):

``` plain
> quarkus extension add quarkus-openshift
[SUCCESS] ✅ Extension io.quarkus:quarkus-openshift has been installed
```

Then deploy the application with Maven:

``` bash
mvn clean package -Dquarkus.kubernetes.deploy=true -Dquarkus.openshift.route.expose=true
```

> If you're using OpenShift with an untrusted SSL certificate, also append `-Dquarkus.kubernetes-client.trust-certs=true` to the Maven command.

> Internally, this method uses binary S2I to build the image and start the application. We can also configure it to use Docker or [Jib](https://github.com/GoogleContainerTools/jib). See [the documentation](https://quarkus.io/version/main/guides/deploying-to-openshift#non-s2i-builds) for details.

When the Maven command finishes, the application should be running.

``` bash
> oc get routes
NAME           HOST/PORT                                 PATH   SERVICES   PORT       TERMINATION   WILDCARD
quarkus-app    quarkus-app-my-project.apps.XXXX          app               8080-tcp                 None
```

We should now be able to call the application running in our OpenShift instance.

``` bash
> curl quarkus-app-my-project.apps.XXXX/hello
Hello RESTEasy!
```

### Manual: Using Container Registry

Do you prefer to manage everything yourself? Fair enough! Let's deploy Quarkus applications without S2I or the Quarkus OpenShift extension, using Docker and a container registry to push and pull images.

First, make sure you have access to a container registry and are logged in:

``` bash
docker login <container-registry>
```

Here, `<container-registry>` could be `quay.io`.

Next, build the images locally. Projects generated by the code starters already contain the required `Dockerfile`, so we only need to:

``` bash
> docker build -f src/main/docker/Dockerfile.jvm -t quarkus-app:latest .
(...)
Successfully tagged quarkus-app:latest
```

> This example shows only the JVM build. A native Dockerfile is also included by default when generating a Quarkus project.

Push the `quarkus-app:latest` image to the container registry:

``` bash
docker tag quarkus-app:latest <container-registry>/<namespace>/quarkus-app:latest
docker push <container-registry>/<namespace>/quarkus-app:latest
```

Now we can create the application in our OpenShift project using this image:

``` bash
oc new-app <container-registry>/<namespace>/quarkus-app:latest
```

Then expose it:

``` bash
oc expose svc/quarkus-app
```

Check the generated routes for the application:

``` bash
> oc get routes
NAME           HOST/PORT                                 PATH   SERVICES   PORT       TERMINATION   WILDCARD
quarkus-app    quarkus-app-my-project.apps.XXXX          app               8080-tcp                 None
```

We should now be able to call the application running in our OpenShift instance.

``` bash
> curl quarkus-app-my-project.apps.XXXX/hello
Hello RESTEasy!
```

## Kubernetes

Kubernetes does not have S2I, but there are many other ways to deploy applications. For now, I've included only the container registry strategy.

Again, we recommend creating a new Kubernetes namespace in which to deploy the resources:

``` plain
kubect create namespace my-project
```

### Manual: Using Container Registry

First, make sure you have access to a container registry and are logged in:

``` bash
docker login <container-registry>
```

Here, `<container-registry>` could be `quay.io`.

Next, build the images locally. Projects generated by the code starters already contain the required `Dockerfile`, so we only need to:

``` bash
> docker build -f src/main/docker/Dockerfile.jvm -t quarkus-app:latest .
(...)
Successfully tagged quarkus-app:latest
```

> This example shows only the JVM build. A native Dockerfile is also included by default when generating a Quarkus project.

Push the `quarkus-app:latest` image to the container registry:

``` bash
docker tag quarkus-app:latest <container-registry>/<namespace>/quarkus-app:latest
docker push <container-registry>/<namespace>/quarkus-app:latest
```

Now we can create the application in our Kubernetes namespace using this image:

``` bash
kubectl create deployment --image=<container-registry>/<namespace>/quarkus-app:latest quarkus-app
```

Then expose it:

``` bash
kubectl expose deployment quarkus-app --port=8080 --name=quarkus-app-http
```

We should now be able to call the application running in our Kubernetes cluster.

## Future Cloud Infrastructure to cover

- Amazon
- Azure
- Google Cloud
