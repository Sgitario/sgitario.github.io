---
layout: post
title: Istio Getting Started
date: 2018-10-08
tags: [ Kubernetes, Istio ]
---

This is a brief introduction to the Istio service mesh.

# Introduction

What is Istio, and how does it differ from Kubernetes? Istio is an evolution of microservice architecture. Until now, each service had to solve the same problems on its own, such as service discovery, logging, and configuration. Istio provides these capabilities across your microservices through a service mesh. Tasks such as upgrading services, collecting traces, and routing traffic are delegated to the mesh. Istio uses Kubernetes to deploy its components.

## Some Technical Context

Istio was developed by Google and other contributors. It adds an [Envoy](https://www.envoyproxy.io/) proxy to each service's Pod to communicate with Istio.

# Installation

We followed the [installation instructions](https://istio.io/docs/setup/kubernetes/quick-start/):

- Download and Install:

```bash
curl -L https://git.io/getLatestIstio | sh -
cd istio-1.0.2
export PATH=$PWD/bin:$PATH
````

- Install [Istio's Custom Resource Definition](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/#customresourcedefinitions):

```bash
kubectl apply -f install/kubernetes/helm/istio/templates/crds.yaml
```

- Install Istio Services:

```bash
kubectl apply -f install/kubernetes/istio-demo.yaml
```

This script enables Istio without authentication. Other options are available in the getting-started guide.

- Verify Installation:

Open the Kubernetes dashboard with `minikube dashboard` and select the `istio-system` namespace. The Deployments section should show all Istio services.

# Let's Write Our First App in Istio!

Here's a simple Node.js "Hello, world" app:

```js
var http = require('http');

var handleRequest = function(request, response) {
  console.log('Received request for URL: ' + request.url);
  response.writeHead(200);
  response.end('Hello World!');
};
var www = http.createServer(handleRequest);
www.listen(8080);
```

Run the app with `node server.js`, then open `localhost:8080` in your browser.

Then, we need to build the docker image:

``` docker
FROM node:6.14.2
EXPOSE 8080
COPY server.js .
CMD node server.js
```

Then install the image in the Kubernetes Docker repository:

```bash
eval $(minikube docker-env)
docker build -t hello-node:v1 .
```

Finally, let's deploy our application in Istio via this deployments.yaml:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: helloworld-service
  labels:
    app: helloworld-service
spec:
  type: NodePort
  ports:
  - port: 8080
    name: http
  selector:
    app: helloworld-service
---
apiVersion: extensions/v1beta1
kind: Deployment
metadata:
  name: helloworld-service
spec:
  replicas: 1
  template:
    metadata:
      labels:
        app: helloworld-service
        version: v1
    spec:
      containers:
      - name: helloworld-service
        image: hello-node:v1
        imagePullPolicy: IfNotPresent
        ports:
        - containerPort: 8080
```

Then run:

``` bash
kubectl label namespace myappnamespace istio-injection=enabled
kubectl create -n myappnamespace -f deployments.yaml
```

The app should now be available at `localhost:8080`.

# What Can We do Now?

- We can install Istio plugins or add-ons such as [Grafana](https://grafana.com/), [Zipkin](https://zipkin.io/), and [Prometheus](https://prometheus.io/). See more [here](https://github.com/saturnism/istio-by-example-java/tree/master/spring-boot-example). These components discover our apps automatically, without additional configuration.

- We can define routing rules and failure-testing strategies by creating a `RouteRule` in `route-to-v2.yaml`:

```yaml
apiVersion: config.istio.io/v1alpha2
kind: RouteRule
metadata:
  name: helloworld-service
spec:
  destination:
    name: helloworld-service
  precedence: 1
  match:
    request:
      headers:
        user-agent:
          regex: ".*Chrome.*"
  route:
  - labels:
      version: "v2"
```

This rule routes requests from Chrome to version `v2` of our Hello World app.

- We can also simulate HTTP failures:

```yaml
apiVersion: config.istio.io/v1alpha2
kind: RouteRule
metadata:
  name: helloworld-service-503
spec:
  destination:
    name: helloworld-service
  precedence: 1
  route:
  - labels:
      version: "v1"
  httpFault:
    abort:
      percent: 100
      httpStatus: 503
```

This rule makes our application return an HTTP 503 error for every request.
