---
layout: post
title: Monitoring Quarkus Apps with Prometheus on OpenShift
date: 2021-03-05
tags: [ Quarkus ]
---

We can enable monitoring in Quarkus applications with the [Micrometer](https://micrometer.io/) extension. Micrometer acts as a facade between our application and metrics systems such as [Prometheus](https://prometheus.io/).

We can expose many types of metrics, including built-in metrics (automatically enabled by some Quarkus extensions) and custom metrics registered by our application. See [the Quarkus Micrometer guide](https://quarkus.io/guides/micrometer) for configuration details.

This post explains how to use the built-in Prometheus monitoring in OpenShift to expose metrics from Quarkus applications. The main steps are:

1. Enable monitoring for user-defined projects in OpenShift.
2. Deploy the Quarkus application.
3. Create a ServiceMonitor in the project.

## Requirements

- [OpenShift CLI](https://docs.openshift.com/container-platform/4.7/cli_reference/openshift_cli/getting-started-cli.html)
- An OpenShift instance.

## 1. Enable Monitoring for User-Defined Projects in OpenShift

Follow the instructions in [the OpenShift documentation](https://docs.openshift.com/container-platform/4.7/monitoring/enabling-monitoring-for-user-defined-projects.html).

In summary, create a ConfigMap in the `openshift-monitoring` namespace.

`cluster-monitoring-config.yaml`:
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
    name: cluster-monitoring-config
    namespace: openshift-monitoring
data:
    config.yaml: |
    enableUserWorkload: true
```

And apply it:

``` bash
oc apply -f cluster-monitoring-config.yaml
```

This works only with OpenShift 4.6 or later. For earlier versions, use:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
    name: cluster-monitoring-config
    namespace: openshift-monitoring
data:
    config.yaml: |
    techPreviewUserWorkload:
        enabled: true
```

OpenShift then creates the `openshift-user-workload-monitoring` namespace and deploys the resources needed for the following steps.

## 2. Deploy our Quarkus application

Now that the required infrastructure is ready, let's create the Quarkus application. We'll implement a REST API and enable Micrometer with the Prometheus registry by adding these two Quarkus extensions to `pom.xml`:

```xml
<dependency>
    <groupId>io.quarkus</groupId>
    <artifactId>quarkus-resteasy</artifactId>
</dependency>
<dependency>
    <groupId>io.quarkus</groupId>
    <artifactId>quarkus-micrometer-registry-prometheus</artifactId>
</dependency>
```

And we'll add the next resource:

```java
import javax.inject.Inject;
import javax.ws.rs.GET;
import javax.ws.rs.Path;

import io.micrometer.core.instrument.MeterRegistry;

@Path("/hello")
public class GreetingsResource {

    @Inject
    MeterRegistry registry;

    @GET
    public String sayHello() {
        registry.counter("greeting_counter").increment();

        return "Hello!";
    }
}
```

We use the Micrometer registry facade to create a counter that increments each time this service is invoked.

This registry is useful for creating custom metrics and working with metrics directly. We can also annotate methods:

```java
@GET
@Counted(value = "greeting_counter")
public String sayHello() {
    return "Hello!";
}
```

Let's run the application:

``` bash
mvn compile quarkus:dev
```

Now we can call the service:

``` bash
curl http://localhost:8080/hello
```

It should return `Hello!`. What about the metrics? Open `http://localhost:8080/q/metrics` and look for `greeting_counter`, which should have a count of 1.0:

``` plain
# HELP greeting_counter_total  
# TYPE greeting_counter_total counter
greeting_counter_total 1.0
```

Next, deploy the Quarkus application to OpenShift. Quarkus provides the `quarkus-openshift` extension to simplify this step; add it to `pom.xml`:

```xml
<dependency>
    <groupId>io.quarkus</groupId>
    <artifactId>quarkus-openshift</artifactId>
</dependency>
```

Finally, deploy the application to a new OpenShift project called `my-project`:

``` bash
oc new-project my-project
mvn clean package -Dquarkus.kubernetes.deploy=true -Dquarkus.openshift.expose=true -Dquarkus.openshift.labels.app-with-metrics=quarkus-app
```

We'll explain the purpose of the `app-with-metrics` label below.

> If you're using OpenShift with an untrusted SSL certificate, also append `-Dquarkus.kubernetes-client.trust-certs=true` to the Maven command.

## 3. Create a Service monitor in our project

Before moving on, let's review how Prometheus works. Prometheus uses a pull model: it scrapes endpoints to collect metrics.

Our service is now exposed in OpenShift, but Prometheus is not yet configured to scrape it. That's what a ServiceMonitor does.

A ServiceMonitor is a custom resource that we create in the same project or namespace where the service runs—in this case, `my-project`.

`service-monitor.yaml`:
```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  labels:
    k8s-app: prometheus-app-monitor
  name: prometheus-app-monitor
  namespace: my-project
spec:
  endpoints:
  - interval: 30s
    targetPort: 8080
    path: /q/metrics
    scheme: http
  selector:
    matchLabels:
      app-with-metrics: 'quarkus-app'
```

And apply it:

``` bash
oc apply -f service-monitor.yaml
```

We created a ServiceMonitor named `prometheus-app-monitor` that selects applications with the `app-with-metrics: quarkus-app` label added during deployment. OpenShift then scrapes the `/metrics` endpoint of every matching service.

Now let's use it!

First, call the greetings service: `curl http://quarkus-micrometer-my-project.ocp.host/hello`.
This increments the `greeting_counter_total` counter. To view the metric, open the OpenShift Console and go to **Developer > Monitoring > Metrics > Custom Query**. Enter `greeting_counter_total`:

![OpenShift Console Metrics]({{ site.url }}{{ site.baseurl }}/images/quarkus_monitoring_1.png)

Great! We're done!

## Appendix: Alerts

Alerts are outside the scope of this post, but I may cover them in the future. Alerting is another useful feature that lets us define rules based on metrics. For example, we can configure OpenShift to show an alert when a timer metric indicates that a service takes more than one minute to respond.

Find more information about this feature [here](https://docs.openshift.com/container-platform/4.7/monitoring/managing-alerts.html).

## Appendix: Where is Prometheus running?

Remember the namespace we created in step 1? Let's inspect it:

``` bash
oc project openshift-user-workload-monitoring
```

Then list its Pods:

``` bash
oc get pods
```

Among the results, we should see a Pod named `prometheus-user-workload-0`, where the Prometheus instance is running. We can access Prometheus directly by forwarding a port:

``` bash
oc port-forward prometheus-user-workload-0 9090
```

Now we can open the Prometheus UI:

![Prometheus Console]({{ site.url }}{{ site.baseurl }}/images/quarkus_monitoring_2.png)

## Appendix: User permissions to create Service Monitors

I had some trouble granting users permission to create the ServiceMonitor custom resource. In the end, I created this custom role:

`monitor-crd-edit-role.yaml`:
```yaml
kind: ClusterRole
apiVersion: rbac.authorization.k8s.io/v1
metadata:
    name: monitor-crd-edit
rules:
- apiGroups: ["monitoring.coreos.com", "apiextensions.k8s.io"]
    resources: ["prometheusrules", "servicemonitors", "podmonitors", "customresourcedefinitions"]
    verbs: ["get", "list", "watch", "create", "update", "patch", "delete"]
```

Apply it:

``` bash
oc apply -f monitor-crd-edit-role.yaml
```

Finally, assign it to the user:

``` bash
oc adm policy add-cluster-role-to-user monitor-crd-edit <OUR USER>
```

## Conclusion

Source code: [Sgitario/quarkus-examples/quarkus-micrometer](https://github.com/Sgitario/quarkus-examples/tree/main/quarkus-micrometer)
