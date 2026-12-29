---
layout: post
title: Enable Security in Kogito using Keycloak
date: 2020-09-16
tags: [ Kogito, Keycloak ]
---

Security is important when running business logic and services in the cloud. In this post, we'll see how to enable security for each component in [Kogito](https://sgitario.github.io/kogito-introduction/).

We'll configure the components individually. However, because Kogito is cloud-native, a better approach may be to delegate security, routing, and configuration to Istio. See [my previous post](https://sgitario.github.io/adding-security-using-istio/) for more information.

## Requirements

- [Basic knowledge of Kogito](https://sgitario.github.io/kogito-introduction/)
- [Kogito CLI](https://sgitario.github.io/kogito-developer-guide/), step 6.
- A [Keycloak](https://www.keycloak.org/) instance. We'll use the URL `https://our-keycloak-instance`, the realm `kogito`, and the client `kogito-client`.

We'll configure each Kogito component using both the Kogito CLI and its custom resource.

## Data Index Service

- Via Kogito CLI

``` plain
kogito install data-index \
  --env quarkus.oidc.tenant-enabled=true \
  --env quarkus.oidc.auth-server-url=https://our-keycloak-instance \
  --env quarkus.oidc.client-id=kogito-client \
  --env quarkus.http.auth.permission.unsecure.paths=/health/* \
  --env quarkus.http.auth.permission.unsecure.policy=permit \
  --env quarkus.http.auth.permission.secure.paths=/* \
  --env quarkus.http.auth.permission.secure.policy=authenticated \
  /
```

- Using Custom Resource:

```yaml
kind: KogitoDataIndex
apiVersion: app.kiegroup.org/v1alpha1
metadata:
  name: data-index
spec:
  envs:
  - name: quarkus.oidc.client-id
    value: kogito-client
  - name: quarkus.http.auth.permission.unsecure.paths
    value: "/health/*"
  - name: quarkus.http.auth.permission.unsecure.policy
    value: permit
  - name: quarkus.http.auth.permission.secure.paths
    value: "/*"
  - name: quarkus.http.auth.permission.secure.policy
    value: authenticated
  - name: quarkus.oidc.tenant-enabled
    value: 'true'
  - name: quarkus.oidc.auth-server-url
    value: https://our-keycloak-instance
```

## Management Console

- Via Kogito CLI

``` plain
kogito install mgmt-console \
  --env quarkus.oidc.tenant-enabled=true \
  --env quarkus.oidc.auth-server-url=https://our-keycloak-instance \
  --env quarkus.oidc.client-id=kogito-client \
  --env quarkus.http.auth.permission.unsecure.paths=/health/* \
  --env quarkus.http.auth.permission.unsecure.policy=permit \
  --env quarkus.http.auth.permission.secure.paths=/* \
  --env quarkus.http.auth.permission.secure.policy=authenticated \
  /
```

- Using Custom Resource:

```yaml
kind: KogitoMgmtConsole
apiVersion: app.kiegroup.org/v1alpha1
metadata:
  name: management-console
spec:
  envs:
  - name: quarkus.oidc.client-id
    value: kogito-client
  - name: quarkus.http.auth.permission.unsecure.paths
    value: "/health/*"
  - name: quarkus.http.auth.permission.unsecure.policy
    value: permit
  - name: quarkus.http.auth.permission.secure.paths
    value: "/*"
  - name: quarkus.http.auth.permission.secure.policy
    value: authenticated
  - name: quarkus.oidc.tenant-enabled
    value: 'true'
  - name: quarkus.oidc.auth-server-url
    value: https://our-keycloak-instance
```

## Trusty Service

- Via Kogito CLI

``` plain
kogito install trusty \
  --env quarkus.oidc.tenant-enabled=true \
  --env quarkus.oidc.auth-server-url=https://our-keycloak-instance \
  --env quarkus.oidc.client-id=kogito-client \
  --env quarkus.http.auth.permission.unsecure.paths=/health/* \
  --env quarkus.http.auth.permission.unsecure.policy=permit \
  --env quarkus.http.auth.permission.secure.paths=/* \
  --env quarkus.http.auth.permission.secure.policy=authenticated \
  /
```

- Using Custom Resource:

```yaml
kind: KogitoTrusty
apiVersion: app.kiegroup.org/v1alpha1
metadata:
  name: trusty
spec:
  envs:
  - name: quarkus.oidc.client-id
    value: kogito-client
  - name: quarkus.http.auth.permission.unsecure.paths
    value: "/health/*"
  - name: quarkus.http.auth.permission.unsecure.policy
    value: permit
  - name: quarkus.http.auth.permission.secure.paths
    value: "/*"
  - name: quarkus.http.auth.permission.secure.policy
    value: authenticated
  - name: quarkus.oidc.tenant-enabled
    value: 'true'
  - name: quarkus.oidc.auth-server-url
    value: https://our-keycloak-instance
```

## Jobs Service

``` plain
kogito install jobs-service \
  --env quarkus.oidc.tenant-enabled=true \
  --env quarkus.oidc.auth-server-url=https://our-keycloak-instance \
  --env quarkus.oidc.client-id=kogito-client \
  --env quarkus.http.auth.permission.unsecure.paths=/health/* \
  --env quarkus.http.auth.permission.unsecure.policy=permit \
  --env quarkus.http.auth.permission.secure.paths=/* \
  --env quarkus.http.auth.permission.secure.policy=authenticated \
  /
```

- Using Custom Resource:

```yaml
kind: KogitoJobsService
apiVersion: app.kiegroup.org/v1alpha1
metadata:
  name: jobs-service
spec:
  envs:
  - name: quarkus.oidc.client-id
    value: kogito-client
  - name: quarkus.http.auth.permission.unsecure.paths
    value: "/health/*"
  - name: quarkus.http.auth.permission.unsecure.policy
    value: permit
  - name: quarkus.http.auth.permission.secure.paths
    value: "/*"
  - name: quarkus.http.auth.permission.secure.policy
    value: authenticated
  - name: quarkus.oidc.tenant-enabled
    value: 'true'
  - name: quarkus.oidc.auth-server-url
    value: https://our-keycloak-instance
```

## Kogito Runtime

We can implement our services using Quarkus or Spring Boot. See examples of both in the [Kogito examples](https://github.com/kiegroup/kogito-examples) repository.

### Using Quarkus

An example is available [here](https://github.com/kiegroup/kogito-examples/tree/stable/process-usertasks-with-security-oidc-quarkus).

### Using Spring Boot

An example is available [here](https://github.com/kiegroup/kogito-examples/tree/stable/process-usertasks-with-security-oidc-springboot).

## Appendix: Using a Keycloak instance with invalid SSL certificate

Whether we use Quarkus or Spring, our Keycloak instance needs a valid SSL certificate. Otherwise, the connection fails. We can disable SSL validation, but this is a bad practice and should be used only for demos. Add the following property:

- For Quarkus (this applies to all Kogito services and runtimes using Quarkus):

``` properties
quarkus.oidc.tls.verification=none
```

- For Spring Boot (this applies only to Kogito runtimes using Spring Boot):

``` properties
keycloak.disable-trust-manager=true
```
