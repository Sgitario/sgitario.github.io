---
layout: post
title: Kubernetes Sheet
date: 2018-08-21
tags: [ Kubernetes ]
---

Credits to [Udemy course](https://www.udemy.com/kubernetes-from-a-devops-kubernetes-guru/).
Github sources [here](https://github.com/Sgitario/kubernetes-demo).
Cheat sheet by [Kubernetes official](https://kubernetes.io/docs/reference/kubectl/cheatsheet/).

# Introduction

Here's a quick overview of the main Kubernetes concepts, along with some useful commands that have helped me.

## Pods

Kubernetes organizes workloads into Pods. A Pod groups one or more related containers, though most Pods run a single container. We can [label](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/) Pods or place them in [namespaces](https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/) to organize them into logical units.

```bash
kubectl create -f pod.yaml
kubectl get pods // get all the pods
kubectl get pods -l app=collector // get all pods with a label called app with value "collector"
kubectl describe <name> // get pod information like IP or volumes or **events**
kubectl exec -it <name> bash // enter to the pod system and then we can see the containers inside
kubectl logs -f <name> -c <containername> // see the logs of a container running in a pod
kubectl delete pods --all // delete all the pods
```

## Deployments

Pods created directly are unmanaged resources, which means Kubernetes will not recreate a failed Pod. To manage Pods, we can use **ReplicationControllers** or **ReplicaSets**.

I won't go into more detail about these resource types because we'll use **Deployment** resources to manage Pods and more.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: collector
spec:
  replicas: 3
  selector:
    matchLabels:
      app: collector
  template:
    metadata:
      labels:
        app: collector
    spec:
      containers:
      - name: collector
        image: dockercontainer:tag
        ports:
        - containerPort: 8080
```

When we apply this Deployment, Kubernetes creates one or more **ReplicaSet** resources to manage the Pods for us. We can set the desired number of Pods using the **replicas** field. Easy!

The **Deployment** resource offers more than that. It is like tagging a Git branch, but for an entire infrastructure: we can record its state and roll back whenever needed.

Eventually, we'll want to upgrade our applications. A Deployment manages the upgrade of existing containers using two strategies:
- StrategyType: RollingUpdate. This is the default strategy. We'll update all the pods gradually. To be used if our stack supports multiple different versions running at the same time. 
- StrategyType: Recreate. It will delete all the existing pods and recreate them with the new version. 

Kubernetes handles this transparently when we update a Deployment template.

### Using Private Docker Repository

This example applies only to Docker images hosted on [Docker Hub](https://hub.docker.com/). In most cases, we want to use a private Docker repository. To configure it, we need a **Secret** resource (we'll cover this resource later in the tutorial) to provide the Docker credentials:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: dockerconfigjson
data:
  .dockerconfigjson: content of your $HOME/.docker/config.json
type: kubernetes.io/dockerconfigjson
```

Then we can reference it in the Deployment template:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: collector
spec:
  replicas: 3
  selector:
    matchLabels:
      app: collector
  template:
    metadata:
      labels:
        app: collector
    spec:
      containers:
      - name: collector
        image: dockercontainer:tag
        ports:
        - containerPort: 8080
      imagePullSecrets:
      - name: dockerconfigjson
```

### Resources
Another important consideration when deploying our apps is the server [resources](https://kubernetes.io/docs/concepts/configuration/manage-compute-resources-container/) they use or require:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: frontend
spec:
  containers:
  - name: db
    image: mysql
    resources:
      requests:
        memory: "64Mi"
        cpu: "250m"
      limits:
        memory: "128Mi"
        cpu: "500m"
```

The *resources.requests* field specifies the minimum resources an application needs to run well. The *resources.limits* field specifies the maximum resources it should consume.

### Pods Ordering

Sometimes our apps depend on other services starting first. How can we manage Pod startup order? Let's look at init containers:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: pod-with-poststart-hook
spec:
  initContainers:
  - name: init
    image: busybox
    command:
    - sh
    - -c
     - 'while true; do echo "Waiting for a service to come up..."; ➥ wget http://myservice -q -T 1 -O /dev/null >/dev/null 2>/dev/null ➥ && break; sleep 1; done; echo "Service is up! Starting main
➥ container."'
  containers:
  - image: ...
    name: ...
```

## Services

How do we expose our endpoints? We use another resource called a **Service**:
- The default service type is "ClusterIP," which exposes Pods only within the cluster.
- The "NodePort" service type exposes Pods through a port on each node.
- Setting the service type to "LoadBalancer" also exposes the Pods outside the cluster through a public IP address.

```yaml
kind: Service
apiVersion: v1
metadata:
  name: collectorservice
spec:
  type: NodePort
  selector:
    app: myApp
  ports:
  - name: myAppRest
    port: 8180
```

Here's an example of how to create a Service in Kubernetes. In Minikube, we can test it by running:

```bash
minikube service collectorservice
```

Here are some useful commands for working with Services:
```bash
kubectl get services
```

All the resources we've introduced so far—**ReplicationControllers**, **ReplicaSets**, and **Services**—select Pods by label. For example, if a Pod has the label `app=myApp`, we can configure a **Service** to select only Pods with that label.

## Volumes

Applications often need storage for log files (which systems such as Logstash or Splunk can read), temporary files that we need to watch or import on demand, or configuration files.

Kubernetes provides **Volume** resources for this purpose, and there are many types you can mount. Find the complete list of volume types [here](https://kubernetes.io/docs/concepts/storage/volumes/#types-of-volumes).

Here's a simple example:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: collector
spec:
  replicas: 3
  selector:
    matchLabels:
      app: collector
  template:
    metadata:
      labels:
        app: collector
    spec:
      containers:
      - name: collector
        image: dockercontainer:tag
        ports:
        - containerPort: 8080
        volumeMounts:
        - mountPath: /tmp/logs //container path
          name: logdata //volume name ref
      volumes:
      - name: logdata //volume name
        emptyDir: {} //this is the volume type
```

The *emptyDir* volume type creates an empty directory that we can mount into our containers. We can mount the same volume into multiple containers so they can share files.

Our Pods should be node-agnostic, so we should **never** mount local directories without a specific reason. Otherwise, a Pod may behave differently on nodes where the directory contents differ.

## Configuration

What about configuration files? Do we always need to upload them to cloud storage such as S3 for Kubernetes? **No.** Kubernetes provides a couple of special resource types for this.

### ConfigMap

Here's what it looks like:
```yaml
apiVersion: v1
data:
  config.properties: |
    environment=app
  settings.xml: |
    <xml>
    <value>something</value>
    </xml>
kind: ConfigMap
metadata:
  name: my-app-config
```
We created a **ConfigMap** resource with a couple of files. Now let's use it:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: collector
spec:
  replicas: 3
  selector:
    matchLabels:
      app: collector
  template:
    metadata:
      labels:
        app: collector
    spec:
      containers:
      - name: collector
        image: dockercontainer:tag
        ports:
        - containerPort: 8080
        volumeMounts:
        - mountPath: /opt/config //container path
          name: config //volume name ref
      volumes:
      - name: config //volume name
        configMap:
          name: my-app-config
```
### Create A Config Map from a file

``` bash
kubectl create configmap game-config-2 --from-file=configure-pod-container/configmap/game.properties
```

To see the output in YAML:

``` bash
kubectl get configmap game-config-2 -o yaml
```

### Secrets

Secrets are similar to ConfigMaps, but they work differently internally. We encode the values as Base64 in the template; this configuration is not stored on each node but is kept in memory. See more information [here](https://kubernetes.io/docs/concepts/storage/volumes/#secret).

## Dashboard Web UI

```bash
kubectl proxy
kubectl create -f https://raw.githubusercontent.com/kubernetes/dashboard/master/src/deploy/recommended/kubernetes-dashboard.yaml
```

Alternatively, we can open the dashboard with:
```bash
minikube dashboard
```

## Appendix: More Commands
### Scaling

```bash
kubectl scale —replicas=4 deployment/tomcat-deployment 
kubectl expose deployment tomcat-deployment --type=NodePort
kubectl expose deployment tomcat-deployment —type=LoadBalancer —port=8080 —target-port=8080 —name tomcat-load-balancer
kubectl describe services tomcat-load-balancer
kubectl describe services tomcat-load-balancer
```

### Upgrading

```bash
kubectl get deployments
kubectl rollout status
kubectl set image
kubectl rollout history
```

### Secrets Commands

```bash
kubectl create secret generic db-user-pass --from-file=./username.txt --from-file=./password.txt
kubectl create secret generic mysql-pass --from-literal=password=PASSWORDS_IN_PLAIN_TEXT_ARE_BAD_WE_WILL_SHOW_SOMETHING_MORE_SECURE_LATER
kubectl get secret
 
kubectl apply -f mysql-deployment.yaml
kubectl apply -f wordpress-deployment.yaml
minikube service wordpress --url
```

### Usage & Resource Monitoring

```bash
minikube addons enable heapster
kubectl get pods --namespace=kube-system
minikube addons open heapster
```

### Namespaces & Resource Quotas 

```bash
kubectl create namespace <namespace name>
kubectl get namespace
kubectl create namespace cpu-limited-tomcat
kubectl create -f ./cpu-limits.yaml —namespace=cpu-limited-tomcat (from the GitHub repo directory for this lecture)
kubectl apply -f ./tomcat-deployment.yaml —namespace=cpu-limited-tomcat (from the GitHub repo directory for this lecture)
kubectl describe deployment tomcat-deployment —namespace=cpu-limited-tomcat
```

### Auto-Scaling

```bash
-- Terminal 1
minikube addons enable metrics-server  
kubectl apply -f ./wordpress-deployment.yaml
kubectl autoscale deployment wordpress --cpu-percent=50 --min=1 --max=5

-- Terminal 2
kubectl run -i --tty load-generator --image=busybox /bin/sh
while true; do wget -q -O- http://wordpress.default.svc.cluster.local; done

-- Terminal 1
kubectl get hpa
```
