---
layout: post
title: Getting started with Java Operator SDK
date: 2022-02-10
tags: [ Java, Operator, Kubernetes ]
---

[Operators](https://kubernetes.io/docs/concepts/extend-kubernetes/operator/) are useful tools for managing custom resources in Kubernetes. What is a custom resource? It can represent anything—for example, an object containing the information needed to connect to an API:

```yaml
apiVersion: my.group/v1
kind: Connection
metadata:
  name: my-connection-config
spec:
  url: http://xxx
  user: abc
  pass: secret
```

Now imagine that we want to (1) verify that the `url` field in the `my-connection-config` custom resource is valid and (2) transform the resource into a [ConfigMap](https://kubernetes.io/docs/concepts/configuration/configmap/) for other applications to use. This is exactly the kind of task operators are designed for.

We need an operator that validates our custom resource and transforms it into a ConfigMap. How can we build one? Kubernetes provides [the Operator SDK](https://github.com/operator-framework/operator-sdk) for writing operators in Go, with many guides available. However, writing an operator can still be tedious. The [Java Operator SDK](https://javaoperatorsdk.io/) lets us write operators in Java and simplifies their development.

In this post, I'll explore the Java Operator SDK and implement a simple operator that translates `Hello World` to `Hola Mundo`.

> The Java Operator SDK is also available as a Quarkus extension: [quarkiverse/quarkus-operator-sdk](https://github.com/quarkiverse/quarkus-operator-sdk).

## Requirements
- [Maven](https://maven.apache.org/)
- [Java 11](https://openjdk.java.net/)

## Getting Started

First, let's create a Maven project:

``` bash
mvn archetype:generate -DgroupId=org.sgitario.operator -DartifactId=translator -DinteractiveMode=false
```

Then import the Java Operator SDK POM as dependency management:

```xml
<dependencyManagement>
  <dependencies>
    <dependency>
      <groupId>io.javaoperatorsdk</groupId>
      <artifactId>java-operator-sdk</artifactId>
      <!-- I used 2.1.1 for this post -->
      <version>{see https://search.maven.org/search?q=a:operator-framework%20AND%20g:io.javaoperatorsdk for latest version}</version>
      <type>pom</type>
      <scope>import</scope>
    </dependency>
  </dependencies>
</dependencyManagement>
```

Next, configure the project to use Java 11:

```xml
<properties>
  <maven.compiler.source>11</maven.compiler.source>
  <maven.compiler.target>11</maven.compiler.target>
</properties>
```

Add the Java Operator SDK dependency:

```xml
<dependencies>
  <dependency>
    <groupId>io.javaoperatorsdk</groupId>
    <artifactId>operator-framework</artifactId>
  </dependency>
</dependencies>
```

Also add the Fabric8 dependency to generate resources for our custom resources:

```xml
<dependency>
  <groupId>io.fabric8</groupId>
  <artifactId>crd-generator-apt</artifactId>
  <!-- This is provided because it's only need at build time -->
  <scope>provided</scope>
</dependency>
```

Now let's create our custom resource under `src/main/java`:

```java
package org.sgitario.operator;

import io.fabric8.kubernetes.api.model.Namespaced;
import io.fabric8.kubernetes.client.CustomResource;
import io.fabric8.kubernetes.model.annotation.Group;
import io.fabric8.kubernetes.model.annotation.Version;

@Group("operator.translator.text")
@Version("v1")
public class Text extends CustomResource<TextSpec, TextStatus> implements Namespaced {
}
```

Kubernetes custom resources generally have three parts:
- `metadata`: Names, annotations, and other metadata.
- `spec`: The custom resource's desired state.
- `status`: The state reported by the cluster and operator.

In the Java Operator SDK, we extend `CustomResource` and provide implementations for the `TextSpec` and `TextStatus` types:

```java
public class TextSpec {

  private String text;

  public String getText() {
    return text;
  }

  public void setText(String text) {
    this.text = text;
  }
}

public class TextStatus extends ObservedGenerationAwareStatus {

  private String translated;

  public String getTranslated() {
    return translated;
  }

  public void setTranslated(String translated) {
    this.translated = translated;
  }
}
```

The `spec` is the operator's input, and `status` is its output. Let's implement a controller that replaces `Hello world!` with `Hola mundo!`:

```java
package org.sgitario.operator;

import io.javaoperatorsdk.operator.api.reconciler.Context;
import io.javaoperatorsdk.operator.api.reconciler.ControllerConfiguration;
import io.javaoperatorsdk.operator.api.reconciler.Reconciler;
import io.javaoperatorsdk.operator.api.reconciler.UpdateControl;

@ControllerConfiguration
public class TextReconciler implements Reconciler<Text> {
    public UpdateControl<Text> reconcile(Text crd, Context context) {
        String text = crd.getSpec().getText();
        crd.setStatus(new TextStatus());
        crd.getStatus().setTranslated(text.replace("Hello world!", "Hola mundo!"));
        return UpdateControl.updateStatus(crd);
    }
}
```

Our controller receives the `Text` custom resource as an event. Its job is to reconcile the resource and its status. In other words, it updates the status and marks the resource as complete using `UpdateControl.updateStatus`. Learn more about controllers and reconciliation [here](https://cluster-api.sigs.k8s.io/developer/providers/implementers-guide/controllers_and_reconciliation.html).

So far, we've added the `Text` custom resource and the `TextReconciler` controller, but not the operator application itself:

```java
package org.sgitario.operator;

import io.javaoperatorsdk.operator.Operator;
import io.javaoperatorsdk.operator.config.runtime.DefaultConfigurationService;

public class WebPageOperator {
    public static void main(String[] args) {
        Operator operator = new Operator(DefaultConfigurationService.instance());
        operator.register(new WebPageReconciler());
        operator.start();
    }
}
```

Before deploying the operator, let's test it.

## Testing

The Java Operator SDK provides a JUnit 5 library to simplify operator testing. Let's add it to `pom.xml`:

```xml
<dependency>
  <groupId>io.javaoperatorsdk</groupId>
  <artifactId>operator-framework-junit-5</artifactId>
  <!-- I used 2.1.1 for this post -->
  <version>{see https://search.maven.org/search?q=a:operator-framework-junit-5%20AND%20g:io.javaoperatorsdk for latest version}</version>
  <scope>test</scope>
</dependency>
```

> Unfortunately, this dependency is not included in the `java-operator-sdk:java-operator-sdk` POM, so we need to specify its version.

Make sure you're using Surefire version `2.22.2` or later; otherwise, the JUnit 5 tests won't run:

```xml
<build>
  <plugins>
    <plugin>
      <groupId>org.apache.maven.plugins</groupId>
      <artifactId>maven-surefire-plugin</artifactId>
      <version>2.22.2</version>
    </plugin>
  </plugins>
</build>
```

At the moment, we can't use mock servers such as [fabric8:kubernetes-server-mock](https://mvnrepository.com/artifact/io.fabric8/kubernetes-server-mock). We need a running Kubernetes cluster before we can run the tests. I used [Kind](https://kind.sigs.k8s.io/), but [Minikube](https://minikube.sigs.k8s.io/) and [K3s](https://k3s.io/) also work.

Assuming the Kubernetes cluster is running, let's write the test under `src/test/java`:

```java
package org.sgitario.operator;

import static java.util.concurrent.TimeUnit.MINUTES;
import static org.awaitility.Awaitility.await;
import static org.hamcrest.CoreMatchers.is;
import static org.hamcrest.MatcherAssert.assertThat;
import static org.hamcrest.Matchers.notNullValue;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.RegisterExtension;

import io.fabric8.kubernetes.api.model.ObjectMetaBuilder;
import io.javaoperatorsdk.operator.config.runtime.DefaultConfigurationService;
import io.javaoperatorsdk.operator.junit.AbstractOperatorExtension;
import io.javaoperatorsdk.operator.junit.OperatorExtension;

public class TextOperatorTest {

    @RegisterExtension
    AbstractOperatorExtension operator = OperatorExtension.builder()
            .withConfigurationService(DefaultConfigurationService.instance())
            .withReconciler(new TextReconciler())
            .build();

    @Test
    public void test() {
        // Given input custom resource called "mycrd"
        Text crd = new Text();
        crd.setMetadata(new ObjectMetaBuilder()
                .withName("mycrd")
                .withNamespace(operator.getNamespace())
                .build());
        crd.setSpec(new TextSpec());
        crd.getSpec().setText("Hello world!");

        // When we create it in the cluster 
        operator.getKubernetesClient().resource(crd).createOrReplace();

        // Then the operator should be triggered and should update the "translated" field in the status
        // Waiting 1 minute for expected resources to be created and updated
        await().atMost(1, MINUTES).ignoreExceptions().untilAsserted(() -> {
            Text updatedSchema =
                    operator.getKubernetesClient().resources(Text.class).inNamespace(operator.getNamespace())
                            .withName(crd.getMetadata().getName()).get();
            assertThat(updatedSchema.getStatus(), is(notNullValue()));
            assertThat(updatedSchema.getStatus().getTranslated(), is("Hola mundo!"));
        });
    }
}
```

The test framework creates a temporary namespace before running the test, loads the generated resources from `target/classes/META-INF/fabric8`, and deletes the namespace after the test completes. These resources include the custom resource definitions generated by the `io.fabric8:crd-generator-apt` Maven dependency.
Note that the operator is not triggered immediately, so we need to wait for the resource to be updated.

So far, we've tested the operator and it's ready to deploy. Let's do that!

## Deployment

First, deploy the operator to the `translator-operator` namespace:

``` bash
kubectl create namespace translator-operator
```

Next, generate a container image for the operator using the Jib Maven plugin:

```xml
<build>
  <plugins>
    <plugin>
      <groupId>com.google.cloud.tools</groupId>
      <artifactId>jib-maven-plugin</artifactId>
      <version>3.2.0</version>
      <configuration>
        <from>
          <image>gcr.io/distroless/java:11</image>
        </from>
        <to>
          <image>quay.io/YOUR_QUAY_USERNAME/translator-operator</image> <!-- Replace with your Quay username. -->
        </to>
      </configuration>
    </plugin>
  </plugins>
</build>
```

And run it:

``` bash
mvn jib:dockerBuild
docker push quay.io/YOUR_QUAY_USERNAME/translator-operator
```

The image has been built and pushed to the container registry. Now we need to apply the manifests to the cluster.

The recommended way to deploy operators for users is through [Operator Lifecycle Manager](https://olm.operatorframework.io/), which integrates well with the [Operator SDK](https://sdk.operatorframework.io/docs/olm-integration/). I'll cover this approach in a future post.

At minimum, we need the following manifests:
- **CRDs** defining the APIs that the operator manages.
- An **Operator** resource containing the Deployment that runs the operator Pods.
- **RBAC** resources (usually `role.yaml`, `role_binding.yaml`, and `service_account.yaml`) that configure the service account permissions required by the operator.

Fabric8 has already generated the **CRD** manifests under `target/classes/META-INF/fabric8`, so let's apply them:

``` bash
kubectl apply -f target/classes/META-INF/fabric8/texts.sample.javaoperatorsdk-v1.yml -n translator-operator
```

The **Operator** manifest looks like this:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: translator-operator
spec:
  selector:
    matchLabels:
      app: translator-operator
  replicas: 1
  strategy:
    type: Recreate
  template:
    metadata:
      labels:
        app: translator-operator
    spec:
      serviceAccountName: translator-operator
      containers:
      - name: operator
        image: quay.io/jcarvaja/translator-operator # We need to push our operator image here!
        imagePullPolicy: IfNotPresent
        ports:
        - containerPort: 80
```

``` bash
kubectl apply -f operator.yml -n translator-operator
```

Now let's add the RBAC resources:

```yaml
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: translator-operator
  namespace: translator-operator
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: translator-operator
  namespace: translator-operator
rules:
- apiGroups:
  - sample.javaoperatorsdk
  resources:
  - texts
  verbs:
  - "*"
- apiGroups:
  - sample.javaoperatorsdk
  resources:
  - texts/status
  verbs:
  - "*"
- apiGroups:
  - apiextensions.k8s.io
  resources:
  - customresourcedefinitions
  verbs:
  - "get"
  - "list"
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: translator-operator
  namespace: translator-operator
subjects:
- kind: ServiceAccount
  name: translator-operator
  namespace: translator-operator
roleRef:
  kind: ClusterRole
  name: translator-operator
  apiGroup: ""
```

``` bash
kubectl apply -f rbac.yml
```

Our operator should now be running:

``` bash
kubectl get pods -n translator-operator
NAME                                  READY   STATUS    RESTARTS   AGE
translator-operator-d9b8cf899-hj5fm   1/1     Running   0          6m
```

Let's create a custom resource and verify that the operator works:

```yaml
apiVersion: "sample.javaoperatorsdk/v1"
kind: Text
metadata:
  name: my-text
spec:
  text: Hello world!
```

``` bash
kubectl apply -f resource.yml -n translator-operator
```

After we create it, the operator adds a `translated` field to the status:
``` bash
kubectl describe texts/my-text -n translator-operator
```

Output:
```yaml
...
spec:
  text: Hello world!
status:
  observedGeneration: 1
  translated: Hola mundo!
```

Ta-da! It worked!

## Conclusions

- A Maven archetype with a basic example and configured Fabric8 and Jib plugins would be useful.

It would be useful to have a simple command to generate a project skeleton, such as `mvn archetype:generate -DgroupId=org.sgitario.operator -DartifactId=translator -DinteractiveMode=false -DarchetypeGroupId=io.javaoperatorsdk -DarchetypeArtifactId=maven-archetype-webpage`.

The skeleton should include a basic example, tests, and all required plugins.

> For the Quarkus extension of the Java Operator SDK, use `operator-sdk init --plugins quarkus --domain halkyon.io --project-name expose`. Install the Operator SDK command-line tool using [these instructions](https://sdk.operatorframework.io/docs/installation/).

- The documentation describes the Fabric8 dependency `crd-generator-apt` as optional, but I think it should be required. The tests do not work without it.

- **We can't mock Kubernetes clients in tests.**

The JUnit 5 extension creates its own Kubernetes client and does not allow us to provide a mock. See [the relevant line](https://github.com/java-operator-sdk/java-operator-sdk/blob/dee38193d27fb2c43028bc85172ff6a2cf0e0e68/operator-framework-junit5/src/main/java/io/javaoperatorsdk/operator/junit/AbstractOperatorExtension.java#L37).

- The `io.javaoperatorsdk:java-operator-sdk` POM includes neither the `operator-framework-junit-5` dependency nor the `jib-maven-plugin`.

This avoids forcing users to specify those versions.

- Initially, the tests threw a runtime exception without printing anything to the console, making the issue difficult to troubleshoot.

- Although my custom resource uses only version `v1`, the generated resources include both `v1` and `v1beta1`.
