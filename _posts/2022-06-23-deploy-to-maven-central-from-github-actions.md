---
layout: post
title: Deploy Your GitHub Project to Maven Central from GitHub actions
date: 2022-06-23
tags: [ Java, GitHub ]
---

When you're ready to publish your framework, tool, API, or library to Maven Central, the community can start using your artifacts. How do you do that? Follow the [official deployment instructions](https://central.sonatype.org/publish/publish-guide/#deployment).

You would otherwise need to repeat those steps for every release. What if we had a repeatable process that anyone on the team could trigger? This post explains how to automate the release with Maven and the Maven Release Plugin, then trigger it from GitHub Actions.

## Getting Started

Artifacts cannot be published directly to Maven Central. They must first be deployed to the Sonatype OSSRH (OSS Repository Hosting) staging repository. We can then release them from OSSRH to Maven Central with the Maven Release Plugin. Before release, the project and artifacts are checked against Maven Central's requirements. The artifacts are synchronized to Maven Central only if all checks pass.

### Step 1: Request Access to the Sonatype OSSRH JIRA

Before publishing artifacts to OSSRH, we need to request access.
Sign up for [the OSSRH JIRA site](https://issues.sonatype.org/) and create a ticket requesting permission to publish your project. You can use [this ticket](https://issues.sonatype.org/browse/OSSRH-81782) as an example.

**Important:** The group ID must follow Maven naming conventions and be the reverse of a domain you own. For projects hosted on GitHub, it can start with `com.github` or `io.github`.

### Step 2: Prepare Your Maven Configuration

Before continuing, let's prepare the Maven profile we'll use for releases. Add this profile to `pom.xml`:

```xml
<profile>
    <id>release</id>
    <build>
        <plugins>
        <!-- we will add plugins here in the following steps --> 
        </plugins>
    </build>
</profile>
```

We also need to provide the information required by Sonatype:

```xml
<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/maven-v4_0_0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <groupId>YOUR GROUP ID</groupId>
  <artifactId>YOUR ARTIFACT ID</artifactId>
  <packaging>jar</packaging>
  <version>0.0.1-SNAPSHOT</version>
  <name>THE NAME</name>
  <description>THE DESCRIPTION</description>
  <url>https://github.com/org/repo</url>

  <!-- The license is mandatory -->
  <licenses>
    <license>
      <name>The Apache License, Version 2.0</name>
      <url>http://www.apache.org/licenses/LICENSE-2.0.txt</url>
    </license>
  </licenses>

  <!-- The list of maintainers -->
  <developers>
    <developer>
      <id>OSSRH JIRA user id</id>
      <name>OSSRH JIRA user name</name>
      <email>OSSRH JIRA user email</email>
    </developer>
  </developers>

  ... 
</project>
```

Finally, add the distribution management configuration required by the Maven Release Plugin:

```xml
  <distributionManagement>
    <snapshotRepository>
      <id>ossrh</id>
      <url>https://oss.sonatype.org/content/repositories/snapshots/</url>
    </snapshotRepository>
    <repository>
      <id>oss.sonatype</id>
      <url>https://oss.sonatype.org/service/local/staging/deploy/maven2/</url>
    </repository>
  </distributionManagement>
```

See a complete example of `pom.xml` [here](https://github.com/yaml-path/YamlPath/blob/main/pom.xml).

### Step 3: Sign Your Artifacts

One requirement is that artifacts are signed with GPG.

First, install [the GPG tool](http://www.gnupg.org/download/) and generate [a new key pair](https://central.sonatype.org/publish/requirements/gpg/#generating-a-key-pair) with `gpg --gen-key`.

After generating the key pair, you can view it with:

``` bash
> gpg --list-keys

pub   rsa2048 2022-06-16 [SC]
      7CB022E3CFC857AEE78C81F6D480140178B9D7D8
uid        [  absoluta ] Your Name <xxx@gmail.com>
sub   rsa2048 2022-06-16 [E]
```

Next, synchronize the key with the keyservers:

``` bash
gpg --keyserver keyserver.ubuntu.com --send-keys 7CB022E3CFC857AEE78C81F6D480140178B9D7D8
gpg --keyserver keys.openpgp.org --send-keys 7CB022E3CFC857AEE78C81F6D480140178B9D7D8
gpg --keyserver pgp.mit.edu --send-keys 7CB022E3CFC857AEE78C81F6D480140178B9D7D8
```

You don't need to upload the key to every server; they will eventually synchronize with each other. If you don't want to wait, you can upload it to each server individually.

Finally, add the GPG Maven plugin to the release profile we created in step 2:

```xml
    <profile>
      <id>release</id>
      <build>
        <plugins>
          <plugin>
            <groupId>org.apache.maven.plugins</groupId>
            <artifactId>maven-gpg-plugin</artifactId>
            <version>3.0.1</version>
            <configuration>
              <gpgArguments>
                <arg>--pinentry-mode</arg>
                <arg>loopback</arg>
              </gpgArguments>
            </configuration>
            <executions>
              <execution>
                <id>sign-artifacts</id>
                <phase>verify</phase>
                <goals>
                  <goal>sign</goal>
                </goals>
              </execution>
            </executions>
          </plugin>
        </plugins>
      </build>
    </profile>
```

### Step 4: Add the Source and Javadoc Maven Plugins

Another requirement is to publish source and Javadoc artifacts, so add these two plugins to the Maven release profile as well:

```xml
<profile>
      <id>release</id>
      <build>
        <plugins>
          <!-- The maven-gpg-plugin configuration from step 3. --> 
          <!-- ... -->
          <plugin>
            <groupId>org.apache.maven.plugins</groupId>
            <artifactId>maven-source-plugin</artifactId>
            <version>3.2.1</version>
            <executions>
              <execution>
                <id>attach-sources</id>
                <goals>
                  <goal>jar-no-fork</goal>
                </goals>
              </execution>
            </executions>
          </plugin>
          <plugin>
            <groupId>org.apache.maven.plugins</groupId>
            <artifactId>maven-javadoc-plugin</artifactId>
            <version>3.4.0</version>
            <executions>
              <execution>
                <id>attach-javadocs</id>
                <goals>
                  <goal>jar</goal>
                </goals>
              </execution>
            </executions>
          </plugin>
        </plugins>
      </build>
    </profile>
```

### Step 5: Configure the Maven Release Plugin

The GitHub job uses the Maven Release Plugin to perform the release. It provides several benefits:
- It ensures that artifact versions conform to the required conventions.
- It automatically tags the repository.
- It updates POM versions by removing the `SNAPSHOT` suffix and incrementing the version.

Add it to the Maven release profile:

```xml
<profile>
      <id>release</id>
      <build>
        <plugins>
          <!-- The maven-gpg-plugin configuration from step 3. --> 
          <!-- ... -->
          <!-- The maven-source-plugin, maven-javadoc-plugin configurations from step 4. --> 
          <!-- ... -->
          <plugin>
            <groupId>org.apache.maven.plugins</groupId>
            <artifactId>maven-release-plugin</artifactId>
            <version>2.5.3</version>
            <configuration>
              <autoVersionSubmodules>true</autoVersionSubmodules>
              <tagNameFormat>@{project.version}</tagNameFormat>
              <pushChanges>false</pushChanges>
              <localCheckout>true</localCheckout>
              <remoteTagging>false</remoteTagging>
              <arguments>-DskipTests=true</arguments>
            </configuration>
          </plugin>
          <plugin>
            <groupId>org.sonatype.plugins</groupId>
            <artifactId>nexus-staging-maven-plugin</artifactId>
            <version>1.6.13</version>
            <extensions>true</extensions>
            <configuration>
              <nexusUrl>https://s01.oss.sonatype.org/</nexusUrl>
              <serverId>ossrh</serverId>
              <autoReleaseAfterClose>true</autoReleaseAfterClose>
              <stagingProgressTimeoutMinutes>60</stagingProgressTimeoutMinutes>
            </configuration>
          </plugin>
        </plugins>
      </build>
    </profile>

    <scm>
        <connection>scm:git:git@github.com:org/repo.git</connection>
        <developerConnection>scm:git:git@github.com:org/repo.git</developerConnection>
        <url>https://github.com/org/repo</url>
        <tag>HEAD</tag>
    </scm>
```

The Maven Release Plugin invokes the Nexus Staging Plugin and uses the configuration under `scm`.

### Step 6: GitHub Secrets


Since releases run in a GitHub job rather than on a local machine, we need to provide the OSSRH login details, GPG private key, and GPG passphrase securely. We'll store these values in [GitHub secrets](https://docs.github.com/en/actions/security-guides/encrypted-secrets):

- OSS_SONATYPE_USERNAME

The username you used to sign up for the Sonatype OSSRH JIRA (see step 1).

- OSS_SONATYPE_PASSWORD

The password you used to sign up for the Sonatype OSSRH JIRA (see step 1).

- `GPG_PRIVATE_KEY`

We can export the private key from the key pair generated in step 3 using one of [these commands](https://github.com/crazy-max/ghaction-import-gpg#prerequisites).

The private key has a format like this:

``` properties
-----BEGIN CERTIFICATE-----
MIID0DCCArigAwIBAgIBATANBgkqhkiG9w0BAQUFADB/MQswCQYDVQQGEwJGUjET
MBEGA1UECAwKU29tZS1TdGF0ZTEOMAwGA1UEBwwFUGFyaXMxDTALBgNVBAoMBERp
bWkxDTALBgNVBAsMBE5TQlUxEDAOBgNVBAMMB0RpbWkgQ0ExGzAZBgkqhkiG9w0B
CQEWDGRpbWlAZGltaS5mcjAeFw0xNDAxMjgyMDM2NTVaFw0yNDAxMjYyMDM2NTVa
MFsxCzAJBgNVBAYTAkZSMRMwEQYDVQQIDApTb21lLVN0YXRlMSEwHwYDVQQKDBhJ
bnRlcm5ldCBXaWRnaXRzIFB0eSBMdGQxFDASBgNVBAMMC3d3dy5kaW1pLmZyMIIB
IjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAvpnaPKLIKdvx98KW68lz8pGa
RRcYersNGqPjpifMVjjE8LuCoXgPU0HePnNTUjpShBnynKCvrtWhN+haKbSp+QWX
SxiTrW99HBfAl1MDQyWcukoEb9Cw6INctVUN4iRvkn9T8E6q174RbcnwA/7yTc7p
1NCvw+6B/aAN9l1G2pQXgRdYC/+G6o1IZEHtWhqzE97nY5QKNuUVD0V09dc5CDYB
aKjqetwwv6DFk/GRdOSEd/6bW+20z0qSHpa3YNW6qSp+x5pyYmDrzRIR03os6Dau
ZkChSRyc/Whvurx6o85D6qpzywo8xwNaLZHxTQPgcIA5su9ZIytv9LH2E+lSwwID
AQABo3sweTAJBgNVHRMEAjAAMCwGCWCGSAGG+EIBDQQfFh1PcGVuU1NMIEdlbmVy
YXRlZCBDZXJ0aWZpY2F0ZTAdBgNVHQ4EFgQU+tugFtyN+cXe1wxUqeA7X+yS3bgw
HwYDVR0jBBgwFoAUhMwqkbBrGp87HxfvwgPnlGgVR64wDQYJKoZIhvcNAQEFBQAD
ggEBAIEEmqqhEzeXZ4CKhE5UM9vCKzkj5Iv9TFs/a9CcQuepzplt7YVmevBFNOc0
+1ZyR4tXgi4+5MHGzhYCIVvHo4hKqYm+J+o5mwQInf1qoAHuO7CLD3WNa1sKcVUV
vepIxc/1aHZrG+dPeEHt0MdFfOw13YdUc2FH6AqEdcEL4aV5PXq2eYR8hR4zKbc1
fBtuqUsvA8NWSIyzQ16fyGve+ANf6vXvUizyvwDrPRv/kfvLNa3ZPnLMMxU98Mvh
PXy3PkB8++6U4Y3vdk2Ni2WYYlIls8yqbM4327IKmkDc2TimS8u60CT47mKU7aDY
cbTV5RDkrlaYwm5yqlTIglvCv7o=
-----END CERTIFICATE-----
```

- `GPG_PASSPHRASE`

The passphrase you set when creating the key pair in step 3.

### Step 7: The GitHub Release Workflow

At this point, we should have:
- An OSSRH user.
- An approved OSSRH JIRA ticket.
- An updated `pom.xml`.

Now let's add the GitHub Release workflow that performs the release:

```yaml
name: Release

on:
  pull_request:
    types: [closed]
    paths:
      - '.github/project.yml'

jobs:
  release:
    runs-on: ubuntu-latest
    name: release
    if: ${{github.event.pull_request.merged == true}}

    steps:
      - uses: actions/checkout@v2

      - uses: radcortez/project-metadata-action@master
        name: Retrieve project metadata
        id: metadata
        with:
          github-token: ${{secrets.GITHUB_TOKEN}}
          metadata-file-path: '.github/project.yml'
          local-file: true

      - name: Install JDK 11
        uses: joschi/setup-jdk@e87a7cec853d2dd7066adf837fe12bf0f3d45e52
        with:
          distribution: 'temurin'
          java-version: 11
          server-id: ossrh
          server-username: MAVEN_USERNAME
          server-password: MAVEN_CENTRAL_TOKEN
          gpg-private-key: ${{ secrets.GPG_PRIVATE_KEY }}
          gpg-passphrase: MAVEN_GPG_PASSPHRASE

      - name: Configure Git author
        run: |
          git config --local user.email "action@github.com"
          git config --local user.name "GitHub Action"

      - name: Maven release ${{steps.metadata.outputs.current-version}}
        run: |
          git checkout -b release
          mvn -X -Prelease -B release:clean release:prepare -DreleaseVersion=${{steps.metadata.outputs.current-version}} -DdevelopmentVersion=${{steps.metadata.outputs.next-version}}
          git checkout ${{github.base_ref}}
          git rebase release
          mvn -X -Prelease -B release:perform -DskipTests
        env:
          MAVEN_USERNAME: ${{ secrets.OSS_SONATYPE_USERNAME }}
          MAVEN_CENTRAL_TOKEN: ${{ secrets.OSS_SONATYPE_PASSWORD }}
          MAVEN_GPG_PASSPHRASE: ${{ secrets.GPG_PASSPHRASE }}

      - name: Push changes to ${{github.base_ref}}
        uses: ad-m/github-push-action@v0.6.0
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          branch: ${{github.base_ref}}
          force: true

      - name: Push tags
        uses: ad-m/github-push-action@v0.6.0
        with:
          branch: ${{github.base_ref}}
          github_token: ${{ secrets.GITHUB_TOKEN }}
          tags: true
```

Finally, let's trigger the release process.

To trigger the release, open a pull request (pull requests from forks are not allowed) and create or update `.github/project.yml` with:

```yml
name: PROJECT NAME
release:
  current-version: 0.0.1
  next-version: 0.0.2-SNAPSHOT
```

This releases version `0.0.1` and then sets the project version to `0.0.2-SNAPSHOT`.

## Conclusions

Once configured, this process is easy for any team member to trigger.

Here, the process is triggered when a pull request is closed. A team could instead trigger it when changes to `project.yml` are pushed to the `main` branch.

See a complete example [here](https://github.com/yaml-path/YamlPath).
