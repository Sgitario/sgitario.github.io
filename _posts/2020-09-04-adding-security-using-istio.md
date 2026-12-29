---
layout: post
title: Adding Security using Istio
date: 2020-09-04
tags: [ Keycloak, Kubernetes, Istio ]
---

In this post, we'll use Istio to secure applications deployed in the cloud on Kubernetes or OpenShift.

The tools used in this post are:
- [Istio 1.6.7](https://istio.io/) for service-mesh capabilities. Istio 1.7 and later do not work with the OIDC filter installed in section 5.
- [Minikube](https://kubernetes.io/docs/tasks/tools/install-minikube/) for a local Kubernetes environment.
- [Keycloak](https://www.keycloak.org/) as the authentication server.
- [WebAssembly](https://istio.io/latest/blog/2020/wasm-announce/) to extend Istio.

Istio provides service-mesh capabilities such as monitoring, traffic management, and authorization. It uses the [sidecar proxy](https://docs.microsoft.com/en-us/azure/architecture/patterns/sidecar) pattern by injecting an Istio sidecar container into each application Pod to manage and proxy its traffic.

## 0. Configure Minikube

> Skip this step if you already have access to a cluster.

I'm using Minikube, so I ran:

```sh
> minikube start --addons ingress --addons dashboard
```

## 1. Install Istio

> Skip this step if Istio is already installed.

Follow the instructions in [the official Istio documentation](https://istio.io/latest/docs/setup/install/).

I installed the [istioctl](https://preliminary.istio.io/latest/docs/ops/diagnostic-tools/istioctl/) command-line tool:

```sh
> curl -sL https://istio.io/downloadIstioctl | sh -
> export PATH=$PATH:$HOME/.istioctl/bin
```

Then install the Istio Operator:

```sh
> istioctl operator init --tag 1.6.7
```

Finally, deploy the Istio instance:

```sh
> kubectl create ns istio-system
> kubectl apply -f - <<EOF
apiVersion: install.istio.io/v1alpha1
kind: IstioOperator
metadata:
  namespace: istio-system
  name: example-istiocontrolplane
spec:
  profile: demo
EOF
```

## 2. Install Keycloak

> Skip this step if you already have a running Keycloak instance or prefer to install Keycloak through OperatorHub.

Follow the [official Keycloak documentation](https://www.keycloak.org/getting-started/getting-started-kube) to install Keycloak.

I installed the Keycloak Deployment and Service with:

```sh
> kubectl create -f https://raw.githubusercontent.com/keycloak/keycloak-quickstarts/latest/kubernetes-examples/keycloak.yaml
```

Then I exposed the Keycloak service through an Ingress:

```sh
> wget -q -O - https://raw.githubusercontent.com/keycloak/keycloak-quickstarts/latest/kubernetes-examples/keycloak-ingress.yaml | \
sed "s/KEYCLOAK_HOST/keycloak.$(minikube ip).nip.io/" | \
kubectl create -f -
```

Then open the Keycloak admin console at `https://keycloak.$(minikube ip).nip.io/auth`.

Now let's configure the client in Keycloak:

1. Get the Keycloak token for admin rights:

```sh
> export TKN=$(curl -X POST --insecure https://keycloak.$(minikube ip).nip.io/auth/realms/master/protocol/openid-connect/token \
 -H "Content-Type: application/x-www-form-urlencoded" \
 -d "username=admin" \
 -d 'password=admin' \
 -d 'grant_type=password' \
 -d 'client_id=admin-cli' | jq -r '.access_token')
```

2. Create the client called "test"

```sh
> curl -X POST --insecure https://keycloak.$(minikube ip).nip.io/auth/admin/realms/master/clients \
 -H "authorization: Bearer $TKN" \
 -H "Content-Type: application/json" \
 --data \
 '{
    "id": "test",
    "name": "test",
    "redirectUris": ["*"]
 }' 
```

3. Get the client secret:

```sh
export CLIENT_SECRET=$(curl --insecure https://keycloak.$(minikube ip).nip.io/auth/admin/realms/master/clients/test/client-secret \
 -H "authorization: Bearer ${TKN}" \
 -H "Content-Type: application/json" | jq -r '.value')
```

**Copy the client secret; we'll need it in section 5.**

## 3. Deploy the Application Without Security

I'll use a simple Node.js "Hello, world" application that I've published to Quay: [quay.io/jcarvaja/node-hello-world](quay.io/jcarvaja/node-hello-world).

```sh
> kubectl create ns my-app
> kubectl apply -f - <<EOF
apiVersion: v1
kind: Service
metadata:
  name: hello-node
  namespace: my-app
  labels:
    app: hello-node
spec:
  ports:
  - name: http
    port: 8080
    targetPort: 8080
  selector:
    app: hello-node
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hello-node
  namespace: my-app
spec:
  replicas: 1
  selector:
    matchLabels:
      app: hello-node
  template:
    metadata:
      labels:
        app: hello-node
    spec:
      containers:
        - name: node-hello-world
          image: quay.io/jcarvaja/node-hello-world
          imagePullPolicy: Always
      restartPolicy: Always
EOF
```

At this point, our service is not exposed externally through an OpenShift Route or Kubernetes Ingress. Let's see how to access it through the Istio Gateway.

## 4. Enable Security for the Application

As you can see, the application returns the expected "Hello, world!" message. Let's secure it so only authenticated users can see it.

First, configure Istio to inject a sidecar into the application. See [the official Istio documentation](https://istio.io/latest/docs/setup/additional-setup/sidecar-injection/#automatic-sidecar-injection) for more details.

```sh
> kubectl label namespace my-app istio-injection=enabled
```

Now delete the application's Pods so Istio can apply the changes:

```sh
> kubectl delete pod -l app=hello-node -n my-app
```

After a few seconds, Kubernetes recreates the Pod. We should now see two containers in it:

```sh
> kubectl describe pod -l app=hello-node -n my-app
// we should see the "node-hello-world" and the "istio-proxy" containers now! :)
``` 

> For details about what happened, see [the documentation](https://istio.io/latest/docs/setup/additional-setup/sidecar-injection/#understanding-what-happened). It's really interesting!

Next, configure the Istio Gateway:

```sh
> kubectl apply -f - <<EOF
apiVersion: networking.istio.io/v1alpha3
kind: Gateway
metadata:
  name: my-app-gateway
  namespace: my-app
spec:
  selector:
    istio: ingressgateway
  servers:
  - port:
      number: 80
      name: http
      protocol: HTTP
    hosts:
    - "*"
---
apiVersion: networking.istio.io/v1alpha3
kind: VirtualService
metadata:
  name: my-app-virtual-service
  namespace: my-app
spec:
  hosts:
  - "*"
  gateways:
  - my-app-gateway
  http:
  - match:
    - uri:
        prefix: /auth
    route:
    - destination:
        port:
          number: 8080
        host: keycloak.default.svc.cluster.local
  - route:
    - destination:
        port:
          number: 8080
        host: hello-node.my-app.svc.cluster.local
EOF
```

Then forward a port to the Istio Gateway so we can connect to the application:

```sh
> kubectl port-forward -n istio-system svc/istio-ingressgateway 8080:80
```

We should now see the "Hello, world!" message at [http://localhost:8080](http://localhost:8080).

What have we done so far? We've added Istio to the application, but haven't enabled authentication yet. Let's secure the application:

```sh
> kubectl apply -f - <<EOF
apiVersion: security.istio.io/v1beta1
kind: RequestAuthentication
metadata: 
  name: jwt-my-app-auth
  namespace: my-app
spec:
  selector:
    matchLabels:
      app: hello-node
  jwtRules:
  - issuer: http://localhost:8080/auth/realms/master
    jwksUri: http://keycloak.default.svc.cluster.local:8080/auth/realms/master/protocol/openid-connect/certs
---
apiVersion: security.istio.io/v1beta1
kind: AuthorizationPolicy
metadata: 
  name: frontend-my-app-policy
  namespace: my-app
spec:
  selector: 
    matchLabels: 
      app: hello-node
  action: DENY
  rules:
  - from:
    - source:
        notRequestPrincipals: ["*"]
EOF
```

> For more information about `RequestAuthentication`, see the [Istio documentation](https://istio.io/latest/docs/reference/config/security/request_authentication/).

As you can see, we've configured the Istio Gateway to secure all endpoints, including the "my-app" path. When we revisit [http://localhost:8080/my-app](http://localhost:8080/my-app), we should now see "RBAC: access denied".

## 5.- Extend Istio to handle authorization

To access the endpoint, we need to send a token issued by Keycloak. What if Istio could redirect users to Keycloak directly? There are several ways to do this, including [IBM's App Identity and Access Adapter](https://istio.io/latest/blog/2019/app-identity-and-access-adapter/), the [AuthService custom external implementation](https://github.com/istio-ecosystem/authservice), and the [Envoy Ext_Authz plugin](https://medium.com/google-cloud/envoy-external-authorization-server-envoy-ext-authz-helloworld-82eedc7f8122).

In this post, we'll extend the Istio sidecar with a custom Envoy filter using the [WebAssembly](https://istio.io/latest/blog/2020/wasm-announce/) framework. At the moment, we can implement this filter in C++, Rust, or Go. Fortunately, [Daniel Grimm](https://github.com/dgn) has already implemented an [OIDC filter](https://github.com/dgn/oidc-filter).

> **Note:** This OIDC filter is for development only and requires additional work before it is production-ready. Contributions are welcome.

- Requirements

**Rustup:**

```sh
> curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

**Wasm Pack Cargo:**

```sh
> cargo install wasm-pack
```

**WebAssembly:**

```sh
> curl -sL https://run.solo.io/wasme/install | sh
```

- Build

```sh
> git clone https://github.com/dgn/oidc-filter
> cd oidc-filter
> rustup target add wasm32-unknown-unknown
> make build
```

- Installation

The goal is to make the built OIDC filter available to the `istio-proxy` container in each Pod. There are several ways to do this; we'll use the `sidecar.istio.io/userMount` and `sidecar.istio.io/userVolume` annotations to create a folder and copy the filter directly into the container:

```sh
> kubectl apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hello-node
  namespace: my-app
spec:
  replicas: 1
  selector:
    matchLabels:
      app: hello-node
  template:
    metadata:
      annotations:
        sidecar.istio.io/componentLogLevel: "wasm:info"
        sidecar.istio.io/userVolume: '[{"name":"wasmfilters-dir","emptyDir": {}}]'
        sidecar.istio.io/userVolumeMount: '[{"mountPath":"/var/local/lib/wasm-filters","name":"wasmfilters-dir"}]'
      labels:
        app: hello-node
    spec:
      containers:
        - name: node-hello-world
          image: quay.io/jcarvaja/node-hello-world
          imagePullPolicy: Always
      restartPolicy: Always
EOF
```

Restart the Pods so the new folder is created in the `istio-proxy` container:

```sh
> kubectl delete pod -l app=hello-node -n my-app
```

Then copy the OIDC filter into the Istio proxy container:

```sh
> PODS_TO_UPDATE=$(kubectl get pods -lapp=hello-node -n my-app -o jsonpath='{.items[0].metadata.name}')
> kubectl cp ./oidc.wasm ${PODS_TO_UPDATE}:/var/local/lib/wasm-filters/oidc.wasm -n my-app --container istio-proxy
```

Finally, update the Envoy filter to use the OIDC filter with the Keycloak configuration from section 2:

```sh
> kubectl apply -f - <<EOF
apiVersion: networking.istio.io/v1alpha3
kind: EnvoyFilter
metadata:
  name: oidc-filter
  namespace: my-app
spec:
  configPatches:
  - applyTo: HTTP_FILTER
    match:
      context: SIDECAR_INBOUND
      proxy:
        proxyVersion: '^1\.6.*'
      listener:
        filterChain:
          filter:
            name: envoy.http_connection_manager
            subFilter:
              name: envoy.filters.http.jwt_authn
    patch:
      operation: INSERT_BEFORE
      value:
        config:
          config:
            name: oidc-filter
            rootId: oidc-filter_root
            configuration: |
                {
                  "auth_cluster": "outbound|8080||keycloak.default.svc.cluster.local",
                  "auth_host": "keycloak.default.svc.cluster.local:8080",
                  "login_uri": "http://localhost:8080/auth/realms/master/protocol/openid-connect/auth",
                  "token_uri": "http://localhost:8080/auth/realms/master/protocol/openid-connect/token",
                  "client_id": "test", 
                  "client_secret": "$CLIENT_SECRET"
                }
            vmConfig:
              code:
                local:
                  filename: /var/local/lib/wasm-filters/oidc.wasm
              runtime: envoy.wasm.runtime.v8
              vmId: oidc-filter
              allow_precompiled: true
        name: envoy.filters.http.wasm
  workloadSelector:
    labels:
      app: hello-node
EOF
```

> The client ID must be **test**, as it is hardcoded in [the OIDC filter source](https://github.com/dgn/oidc-filter/blob/master/src/lib.rs#L92).

## Conclusion

We've seen how to secure applications running on Kubernetes with Istio. We also configured the redirect flow without changing our services.
We used Minikube for the local Kubernetes environment, but [Kind](https://kind.sigs.k8s.io/docs/user/quick-start/) would also work.

Thanks to [this Red Hat tech talk](https://developers.redhat.com/devnation/tech-talks/istio-webassembly).
