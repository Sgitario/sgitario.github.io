---
layout: post
title: Add Git Hooks in Business Central
date: 2020-06-22
tags: [ jBPM ]
---

The jBPM architecture mainly consists of two components:
- Business/Decision Central for designing and managing business processes.
- KIE Server for executing them.

In this post, we'll focus on Business Central deployed on OpenShift. Its main purpose is to create and manage projects, each composed of business logic assets.

Why is it important to set up a [Git hook](https://git-scm.com/book/en/v2/Customizing-Git-Git-Hooks) in Business Central?

Each Business Central project is stored in a Git repository inside the Business Central component. Whenever we update a project by adding or changing business logic assets, the changes are pushed only to this internal repository. If we also want to store the source in a private GitHub repository, we need a Git hook to push the changes and SSH keys for authentication.

> Business/Decision Central supports only post-commit hooks, not pre-commit hooks.

## 0. Prepare the environment

We need:
- An OpenShift instance and project.
- The [OpenShift CLI](https://docs.openshift.com/container-platform/4.2/cli_reference/openshift_cli/getting-started-cli.html).
- The [Business Automation Operator](https://access.redhat.com/documentation/en-us/red_hat_process_automation_manager/7.3/html/deploying_a_red_hat_process_automation_manager_environment_on_red_hat_openshift_container_platform_using_operators/operator-con) deployed in the OpenShift project.

Make sure we're using the correct project:

``` bash
oc project my-project
```

## 1. Create the Post-Commit Script

Business/Decision Central supports post-commit hooks only, so let's create the *post-commit* script:

``` bash
#!/usr/bin/sh
echo "running post-commit git hook"
git remote add upstream git@github.com:Sgitario/my-private-repository.git
git push upstream
```

## 2. Upload the File to OpenShift

``` bash
oc create configmap githook-post-commit --from-file=post-commit=post-commit
```

## 3. Create the Secrets for SSH Access

``` bash
oc create secret generic githook-ssh-key-secret --from-file=id_rsa=/path/to/.ssh/id_rsa --from-file=known_hosts=/path/to/.ssh/known_hosts
```

Here, */path/to* is the directory containing the Git *id_rsa* and *known_hosts* files.

## 4. Create the KieApp Instance

```yaml
apiVersion: app.kiegroup.org/v2
kind: KieApp
metadata:
  name: myapp
spec:
  commonConfig:
    adminPassword: admin # Business Central password
    adminUser: admin # Business Central username
    applicationName: myapp
  environment: rhpam-trial # This is important: Trial must be used only for dev purposes!
  objects:
    console: # Business Central 
      gitHooks: 
        from:
          kind: ConfigMap
          name: githook-post-commit
        sshSecret: githook-ssh-key-secret
  version: 7.8.0 # This is also important! As the "sshSecret" is new from 7.8.0
```

The **Business Automation** Operator watches this KieApp and deploys all required components.

## 5. Test the Project

When we create a new project in Business Central, we should see the push in the server logs.

## Appendix: Using Custom Images

The method above works only with version 7.8.0 images. For older versions, we can create a custom image instead. This approach also requires a [Quay](https://quay.io) account.

``` bash
docker login quay.io
```

And provide your credentials.

1. Create a Dockerfile that adds the Git hook to the Business Central `/opt/kie/data/git/hooks/` directory.

This example uses Business Central version 7.7.1.

*Dockerfile:*
``` docker
FROM registry-proxy.engineering.redhat.com/rh-osbs/rhpam-7-rhpam-businesscentral-rhel8:7.7.1-1
COPY post-commit /opt/kie/data/git/hooks/
COPY /path/to/.ssh /home/jboss/.ssh/
```

> The *post-commit* file is the same as above.

2. Build the new Business Central image containing the Git hook:

``` bash
podman build . --tag quay.io/<my-namespace>/rhpam-7-rhpam-businesscentral-with_githooks
```

3. Verify that the custom Business Central image contains the Git hook:

``` bash
podman run -it --rm quay.io/<my-namespace>/rhpam-7-rhpam-businesscentral-with_githooks /bin/bash
> cat /opt/kie/data/git/hooks/post-commit
```

4. Push the extended image to your registry:

``` bash
podman push quay.io/<my-namespace>/rhpam-7-rhpam-businesscentral-with_githooks
```

5. Deploy your application by following these instructions:

https://access.redhat.com/documentation/en-us/red_hat_process_automation_manager/7.7/html/deploying_a_red_hat_process_automation_manager_environment_on_red_hat_openshift_container_platform_using_operators/operator-con#operator-deploy-central-proc

Finally, manually update the ImageStream used by Business Central so that its Docker image points to your custom Business Central image in Quay.
