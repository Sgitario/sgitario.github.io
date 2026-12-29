---
layout: post
title: Setup Container Registry Action
date: 2023-01-16
tags: [ Containers, GitHub ]
---

I'm pleased to announce my first GitHub Action: [Setup Container Registry](https://github.com/marketplace/actions/setup-container-registry)!

This action sets up the [Docker Registry](https://docs.docker.com/registry/) with a single GitHub Action.

```yaml
on: [push]
jobs:
  simple:
    name: Simple Workflow
    runs-on: ubuntu-latest
    steps:
      - id: registry
        uses: Sgitario/setup-container-registry@v1
      - name: Usage
        run: |
          # You can access the container registry via:
          # - Environment Variable: $CONTAINER_REGISTRY_URL
          # - Output: ${{ steps.registry.outputs.container-registry-url }}       
```

## Why do we need this action?

Normally, you build your container and verify the image by running end-to-end tests. This works when you run the image locally. However, to test it in a cluster such as [Kind](https://github.com/marketplace/actions/kind-kubernetes-in-docker-action) or [OpenShift](https://github.com/marketplace/actions/setup-okd-openshift-cluster), the image must be available in a registry. That's where this action comes in.

## Conclusion

I wanted to use this opportunity to learn how to build and publish custom GitHub Actions. The experience was easy and straightforward.
