---
layout: post
title: Login into a Docker Repository with an invalid certificate
date: 2020-01-16
tags: [ Containers ]
---

I wanted to write a quick tutorial about pushing a Docker image to an insecure Docker repository. By "insecure," I mean a site that uses SSL with an expired or invalid certificate. In short, if you try the following:

```bash
docker login my-docker-repository.com
```

And it fails with:

```bash
x509: certificate signed by unknown authority
```

Keep reading for a simple, straightforward solution.

## Solution

Docker does not allow logging in to or pushing images to a site with an invalid certificate. One workaround is to create a temporary certificate locally. An easier option is to use [Podman](https://podman.io/).

In brief, Podman is a container tool for Linux developed by Red Hat. Do we need to install it? No—we can use Docker to run a container that already includes Podman.

1. Run a container with Podman already installed:

```bash
docker run -it --net=host ringingmountain/podman /bin/bash
```

> **Note:** We can mount volumes or create the Dockerfile directly inside the container.

2. Log in using Podman:

```bash
podman login --tls-verify=false my-docker-repository.com
```

The trick is to use Podman's *tls-verify* flag to skip certificate verification.

3. Create the image, push it, or do whatever we originally wanted to do with the Docker repository.

```bash
podman build --tls-verify=false -t myimage .
podman tag myimage:latest my-docker-repository.com/layout/myimage:7.6.0-2
podman push --tls-verify=false my-docker-repository.com/layout/myimage:7.6.0-2
```

And that's all! :)
