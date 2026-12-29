---
layout: post
title: Migrating multi-module project from Gradle to Maven
date: 2025-03-25
tags: [ Java ]
---

I recently migrated a large multi-module project from Gradle to Maven and learned a lot about both build tools. Here are some lessons from that experience.

## Project Structure: Gradle vs Maven

If you're coming from Gradle, you're probably familiar with files such as `dependencies.gradle`, `build.gradle`, `settings.gradle`, and `buildSrc`. Let's look at how they map to Maven, or how to achieve similar functionality.

### Gradle Structure

* **`settings.gradle`:** This file defines the subprojects in your Gradle build.
* **`dependencies.gradle`:** Gradle often uses this file to centralize dependency versions and management.
* **`buildSrc`:** This folder allows you to write custom plugins in Groovy.
* **`build.gradle`:** This is where you define your build configuration, dependencies, and plugins for each module.

### Maven Structure

Maven relies on a multi-module setup with a parent `pom.xml` and submodules in designated directories. The submodules inherit configuration from the parent:

``` plain
project/
├── pom.xml (Parent POM)
├── module-one/
│   └── pom.xml
├── module-two/
│   └── pom.xml
└── ...
```

### Migration

* From **`settings.gradle`:**

```go
buildscript {
    apply from: "dependencies.gradle"
}

dependencyResolutionManagement {
    repositories {
        mavenCentral()
    }
}

rootProject.name = "project"
include ":module-one"
include ":module-two"
```

To Maven `pom.xml` Parent POM:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    <groupId>com.sgitario</groupId>
    <artifactId>parent</artifactId>
    <version>0.0.1-SNAPSHOT</version>
    <packaging>pom</packaging>

    <repositories>
        <repository>
            <id>central</id>
            <name>Maven Central</name>
            <url>https://repo.maven.apache.org/maven2</url>
        </repository>
    </repositories>

    <modules>
        <module>module-one</module>
        <module>module-two</module>
    </modules>
    
  </properties>
</project>
```

* From **`dependencies.gradle`:**

```go
ext {
    springVersion="3.4.4"
    libraries = [:]
    plugins = []
}

ext.plugins = [
        "org.springframework.boot:spring-boot-gradle-plugin:${springVersion}",
]

libraries["spring-boot-dependencies"] = "org.springframework.boot:spring-boot-dependencies:${springVersion}"
```

To Maven `pom.xml` Parent POM:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    <groupId>com.sgitario</groupId>
    <artifactId>parent</artifactId>
    <version>0.0.1-SNAPSHOT</version>
    <packaging>pom</packaging>

    <properties>
        <!-- from ext -->
        <spring.boot.version>3.4.4</spring.boot.version>
    </properties>

    <modules>
        ...
    </modules>

    <dependencyManagement>
        <dependencies>
            <dependency>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-dependencies</artifactId>
                <version>${spring.boot.version}</version>
                <type>pom</type>
                <scope>import</scope>
            </dependency>
        </dependencies>
    </dependencyManagement>

    <build>
        <pluginManagement>
            <!-- from ext.plugins -->
            <plugins>
                <plugin>
                    <groupId>org.springframework.boot</groupId>
                    <artifactId>spring-boot-maven-plugin</artifactId>
                    <version>${spring.boot.version}</version>
                </plugin>
            </plugins>
        </pluginManagement>
    </build>
    
  </properties>
```

* From Gradle **`buildSrc`:**

In our project, we used this folder to build custom plugins that modules could apply to share dependencies and configuration:

``` plain
buildSrc/
├── build.gradle
├── src/main/groovy/
│   └── project.common-spring-boot-conventions.gradle
```

Where `build.gradle`:

```go
buildscript {
    apply from: "../dependencies.gradle"
}

plugins {
    id "groovy-gradle-plugin"
}

repositories {
    mavenCentral()
    gradlePluginPortal()
}

dependencies {
    implementation gradleApi()

    // add all plugin artifacts to gradle classpath as defined in dependencies.gradle
    // this makes them available via plugin ID only across *all* projects
    for (pluginDependency in project.ext.plugins) {
        implementation pluginDependency
    }
}
```

And `project.common-spring-boot-conventions.gradle`:

```go
plugins {
    id "org.springframework.boot"
}

dependencies {
    implementation enforcedPlatform(libraries["spring-boot-dependencies"])

    implementation "org.springframework.boot:spring-boot-devtools"
    // ...
}
```

How do we migrate custom Gradle plugins from `buildSrc` to Maven? Maven has no direct equivalent, but two approaches can serve the same purpose in our use case:

* Bill Of Materials (BOM)

A BOM is a POM (Project Object Model) used to manage dependency versions. Its main purpose is to provide a centralized list of versions and ensure consistency across one or more projects.
It doesn't contain source code or build logic. Its sole purpose is version management.

* Parent

A parent module is a POM used to share build configuration, dependencies, and plugins among multiple modules in a project.
It can contain both dependency version management (like a BOM) and other build configurations.

* Which one to use?

Use a BOM to manage dependency versions consistently across multiple projects, including independent projects.
Use a parent module when you need to share build configuration among modules in a multi-module project.

In our case, we shared properties, configuration, dependencies, and plugins, so we migrated them to a separate parent POM:

In Maven `pom.xml` Parent POM:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    <groupId>com.sgitario</groupId>
    <artifactId>parent</artifactId>
    <version>0.0.1-SNAPSHOT</version>
    <packaging>pom</packaging>

    <modules>
        <module>spring-parent</module>
        <module>module-one</module>
        <module>module-two</module>
    </modules>
    
  </properties>
</project>
```

And in `spring-parent/pom.xml`:

```xml
<?xml version="1.0" encoding="utf-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <parent>
    <groupId>com.sgitario</groupId>
    <artifactId>parent</artifactId>
    <version>0.0.1-SNAPSHOT</version>
    <relativePath>../pom.xml</relativePath>
  </parent>

  <modelVersion>4.0.0</modelVersion>
  <artifactId>spring-parent</artifactId>
  <packaging>pom</packaging>

  <dependencyManagement>
    <dependencies>
      <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-dependencies</artifactId>
        <version>${spring.boot.version}</version>
        <type>pom</type>
        <scope>import</scope>
      </dependency>
    </dependencies>
  </dependencyManagement>

  <dependencies>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-devtools</artifactId>
    </dependency>
  </dependencies>

  <build>
    <plugins>
      <plugin>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-maven-plugin</artifactId>
        <version>${spring.boot.version}</version>
      </plugin>
    </plugins>
  </build>
</project>
```

In each module, we can now choose whether to inherit from the parent POM or the Spring parent POM.

## Dependencies and Scopes

Let's compare how dependencies are defined in Gradle and Maven, especially how Gradle's `implementation`, `runtimeOnly`, `api`, and `test` configurations map to Maven scopes.

* `implementation` in Gradle, `compile` (default) in Maven

These dependencies are available to the module itself, but the tools handle transitivity differently. Maven's compile dependencies are transitive by default, while Gradle's `implementation` dependencies are not exposed to consumers; use `api` when you need that behavior.

From Gradle:
```go
implementation "com.google.guava:guava:30.1-jre"
```

To Maven:
```xml
<dependency>
    <groupId>com.google.guava</groupId>
    <artifactId>guava</artifactId>
    <version>30.1-jre</version>
</dependency>
```

* `runtimeOnly` in Gradle, `runtime` in Maven

For dependencies needed only during runtime, not during compilation.

From Gradle:
```go
runtimeOnly "org.postgresql:postgresql:42.2.18"
```

To Maven:
```xml
<dependency>
    <groupId>org.postgresql</groupId>
    <artifactId>postgresql</artifactId>
    <version>42.2.18</version>
    <scope>runtime</scope>
</dependency>
```

* `testImplementation` in Gradle, `test` in Maven

For dependencies needed only during testing.

From Gradle:
```go
testImplementation "junit:junit:4.13.2"
```

To Maven:
```xml
<dependency>
    <groupId>junit</groupId>
    <artifactId>junit</artifactId>
    <version>4.13.2</version>
    <scope>test</scope>
</dependency>
```

* Annotation processors

Annotation processors generate code at compile time. If you're migrating from Gradle, you're probably familiar with the `annotationProcessor` configuration. In Maven, configure them with the `maven-compiler-plugin`:

From Gradle:
```go
annotationProcessor libraries["lombok"]
```

To Maven using the `maven-compiler-plugin`:

```xml
<plugin>
    <artifactId>maven-compiler-plugin</artifactId>
    <configuration>
        <parameters>true</parameters>
        <annotationProcessorPaths>
        <path>
            <groupId>org.projectlombok</groupId>
            <artifactId>lombok</artifactId>
        </path>
        </annotationProcessorPaths>
    </configuration>
</plugin>
```

## Command Line Equivalents: Gradle vs. Maven

| Gradle Command                          | Maven Command                                                                           | Description                                        |
|------------------------------------------|-----------------------------------------------------------------------------------------|----------------------------------------------------|
| **`./gradlew clean`**                    | **`./mvnw clean`**                                                                      | Deletes the build directory.                      |
| **`./gradlew build`**                    | **`./mvnw package`**                                                                    | Builds the project and creates the artifact.      |
| **`./gradlew test`**                     | **`./mvnw test`**                                                                       | Runs the unit tests.                              |
| **`./gradlew install`**                  | **`./mvnw install`**                                                                    | Installs the artifact into the local repository.  |
| **`./gradlew assemble`**                 | **`./mvnw compile`**                                                                    | Compiles the source code.                         |
| **`./gradlew dependencies`**             | **`./mvnw dependency:tree`**                                                            | Displays the dependency tree.                     |
| **`./gradlew bootRun`**                  | **`./mvnw spring-boot:run`**                                                            | Run a Spring Boot application.                    |
| **`./gradlew :module-rest:bootRun`**     | **`./mvnw -pl module-rest -am spring-boot:run`**                                        | Run the module-rest Spring Boot application.      |
| **`./gradlew quarkusDev`**               | **`./mvnw quarkus:dev`**                                                                | Run a Quarkus application in Dev mode.            |
| **`./gradlew :module-rest:quarkusDev`**  | **`./mvnw -pl module-rest -am quarkus:dev`**                                            | Run the module-rest Quarkus application in Dev mode. |
| **`./gradlew tasks`**                    | **`mvn help:describe -Dplugin=org.apache.maven.plugins:maven-help-plugin -Ddetail`**    | Lists available tasks/plugins.                    |

## Plugins

Let's look at some common plugins and how to migrate their configuration.

### OpenAPI Generator

From Gradle:

```go
plugins {
    id "org.openapitools:openapi-generator-gradle-plugin:7.12.0"
}

tasks.register("generateApiV1", GenerateTask) {
    generatorName = "jaxrs-spec"
    inputSpec = "${projectDir}/my-api-spec.yaml"
    configFile = "${projectDir}/my-api-config.json"
    outputDir = "$buildDir/generated/my"
    configOptions = [
            interfaceOnly: "true",
            generatePom: "false",
            dateLibrary: "java8",
            useJakartaEe: "true",
            useTags: "true"
    ]
    importMappings = [
            "MyModel": "com.sgitario.model.MyModel",
    ]
    typeMappings = [
            "string+MyModel": "MyModel",
    ]
}

tasks.openApiGenerate.dependsOn("generateApiV1")
compileJava.dependsOn tasks.openApiGenerate
sourceSets.main.java.srcDirs += ["${buildDir}/generated/my/src/gen/java"]
```

In Maven:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>


    <build>
        <plugins>
            <plugin>
                <groupId>org.openapitools</groupId>
                <artifactId>openapi-generator-maven-plugin</artifactId>
                <executions>
                    <execution>
                        <id>generateApiV1</id>
                        <goals>
                            <goal>generate</goal>
                        </goals>
                        <configuration>
                            <generatorName>jaxrs-spec</generatorName>
                            <inputSpec>${maven.multiModuleProjectDirectory}/my-api-spec.yaml</inputSpec>
                            <configurationFile>${maven.multiModuleProjectDirectory}/my-api-config.json</configurationFile>
                            <output>${project.build.directory}/generated/my</output>
                            <configOptions>
                                <interfaceOnly>true</interfaceOnly>
                                <generatePom>false</generatePom>
                                <dateLibrary>java8</dateLibrary>
                                <useJakartaEe>true</useJakartaEe>
                                <useTags>true</useTags>
                            </configOptions>
                            <importMappings>
                                <importMapping>
                                MyModel=com.sgitario.model.MyModel
                                </importMapping>
                            </importMappings>
                            <typeMappings>
                                <typeMapping>
                                string+MyModel=MyModel
                                </typeMapping>
                            </typeMappings>
                        </configuration>
                    </execution>
                </executions>
            </plugin>
        </plugins>
    </build>

    <plugin>
        <groupId>org.codehaus.mojo</groupId>
        <artifactId>build-helper-maven-plugin</artifactId>
        <executions>
          <execution>
            <id>add-source</id>
            <phase>generate-sources</phase>
            <goals>
              <goal>add-source</goal>
            </goals>
            <configuration>
              <sources>
                <source>${project.build.directory}/generated/tally/src/gen/java</source>
              </sources>
            </configuration>
          </execution>
        </executions>
      </plugin>
</project>
```

I used `${maven.multiModuleProjectDirectory}` because the API specification is at the repository root. If it is in the current project, use `${project.basedir}` instead.

### JSON Schema generator

From Gradle:

```go
plugins {
    id "jsonschema2pojo"
}

jsonSchema2Pojo {
    source = files("${projectDir}/../module-one/schemas/models.yaml")
    targetPackage = "org.sgitario.module.two.model"
    includeAdditionalProperties = false
    includeJsr303Annotations = true
    initializeCollections = false
    dateTimeType = "java.time.OffsetDateTime"
    sourceType = "yamlschema"
    generateBuilders = true
    includeGetters = true
    includeSetters = true
    useJakartaValidation = true
}
```

To Maven:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>


    <build>
        <plugins>
            <plugin>
                <groupId>org.jsonschema2pojo</groupId>
                <artifactId>jsonschema2pojo-maven-plugin</artifactId>
                <configuration>
                    <sourceDirectory>${maven.multiModuleProjectDirectory}/module-one/schemas/models.yaml</sourceDirectory>
                    <targetPackage>org.sgitario.module.two.model</targetPackage>
                    <outputDirectory>${project.build.directory}/generated/src/gen/java</outputDirectory>
                    <includeAdditionalProperties>false</includeAdditionalProperties>
                    <includeJsr303Annotations>true</includeJsr303Annotations>
                    <initializeCollections>false</initializeCollections>
                    <dateTimeType>java.time.OffsetDateTime</dateTimeType>
                    <sourceType>yamlschema</sourceType>
                    <generateBuilders>true</generateBuilders>
                    <includeGetters>true</includeGetters>
                    <includeSetters>true</includeSetters>
                    <useJakartaValidation>true</useJakartaValidation>
                </configuration>
            </plugin>
        </plugins>
    </build>

    <plugin>
        <groupId>org.codehaus.mojo</groupId>
        <artifactId>build-helper-maven-plugin</artifactId>
        <executions>
          <execution>
            <id>add-source</id>
            <phase>generate-sources</phase>
            <goals>
              <goal>add-source</goal>
            </goals>
            <configuration>
              <sources>
                <source>${project.build.directory}/generated/src/gen/java</source>
              </sources>
            </configuration>
          </execution>
        </executions>
      </plugin>
</project>
```

### Spotless

From Gradle:

```go
plugins {
    id "com.diffplug.spotless"
}

spotless {
    java {
        targetExclude "**/build/**" // exclude generated code
        enforceCheck false // allows build task to be successful, even if there is a code style violation
        googleJavaFormat()
        licenseHeaderFile "${rootDir}/config/codestyle/HEADER.txt" //lets you specify code that you don't want to violate rules or be reformatted
        toggleOffOn()
    }
}
```

To Maven:

```xml
<plugin>
    <groupId>com.diffplug.spotless</groupId>
    <artifactId>spotless-maven-plugin</artifactId>
    <version>${spotless.version}</version>
    <executions>
        <execution>
        <id>validate</id>
        <phase>validate</phase>
        <goals>
            <goal>check</goal>
        </goals>
        </execution>
    </executions>
    <configuration>
        <java>
        <excludes>
            <exclude>**/target/**</exclude>
        </excludes>
        <googleJavaFormat/>
        <licenseHeader>
            <file>${maven.multiModuleProjectDirectory}/config/codestyle/HEADER.txt</file>
        </licenseHeader>
        <toggleOffOn />
        </java>
    </configuration>
</plugin>
```

Command lines:
* From `./gradlew spotlessApply` to `./mvnw spotless:apply`
* From `./gradlew spotlessCheck` to `./mvnw spotless:check`

### Checkstyle

From Gradle:

```go
plugins {
    id "checkstyle"
}

checkstyle {
    toolVersion = "10.21.4"
}

checkstyleMain {
    source = "src/main/java"
}

checkstyleTest {
    source = "src/test/java"
}
```

To Maven:

```xml
<plugin>
    <groupId>org.apache.maven.plugins</groupId>
    <artifactId>maven-checkstyle-plugin</artifactId>
    <version>${checkstyle.version}</version>
    <executions>
        <execution>
        <id>validate</id>
        <phase>validate</phase>
        <goals>
            <goal>check</goal>
        </goals>
        </execution>
    </executions>
    <configuration>
        <configLocation>${maven.multiModuleProjectDirectory}/config/checkstyle/checkstyle.xml</configLocation>
        <suppressionsLocation>${maven.multiModuleProjectDirectory}/config/checkstyle/checkstyle-suppressions.xml</suppressionsLocation>
        <consoleOutput>true</consoleOutput>
        <failsOnError>true</failsOnError>
        <sourceDirectories>
            <sourceDirectory>src/main/java</sourceDirectory>
            <sourceDirectory>src/test/java</sourceDirectory>
        </sourceDirectories>
    </configuration>
    <dependencies>
        <dependency>
        <groupId>com.puppycrawl.tools</groupId>
        <artifactId>checkstyle</artifactId>
        <version>10.21.4</version>
        </dependency>
    </dependencies>
</plugin>
```

To run checkstyle and generate the report in Maven: `./mvnw validate checkstyle:checkstyle`

### Jacoco

Generating a code coverage report involves two components:

* The module where you want to calculate coverage after running the tests.

In Gradle:

```go
plugins {
    id "plugin"
}
```

To Maven:

```xml
<plugin>
    <groupId>org.jacoco</groupId>
    <artifactId>jacoco-maven-plugin</artifactId>
    <executions>
        <execution>
        <id>prepare-agent</id>
        <goals>
            <goal>prepare-agent</goal>
        </goals>
        </execution>
    </executions>
</plugin>
```

The plugin generates a `jacoco.exec` file containing the coverage data.

* The report aggregator.

This component aggregates the `jacoco.exec` files and generates the final reports, in HTML, XML, and CSV by default.

In Gradle:

```go
plugins {
    id "jacoco-report-aggregation"
}

dependencies {
    subprojects.findAll { !Set.of(
            project(":exclude-this-module-from-report"),
    ).contains(it)}.each {
        jacocoAggregation it
    }
}

tasks.check.dependsOn tasks.testCodeCoverageReport
```

First, create a module named `coverage-report` in the parent Maven `pom.xml`. Configure it to generate the report only when the `coverage` property is provided:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    <groupId>com.sgitario</groupId>
    <artifactId>parent</artifactId>
    <version>0.0.1-SNAPSHOT</version>
    <packaging>pom</packaging>

    <profiles>
    <profile>
      <id>coverage</id>
      <activation>
        <property>
          <name>coverage</name>
        </property>
      </activation>

      <modules>
        <module>coverage-report</module>
      </modules>
    </profile>
  </profiles>
    
  </properties>
</project>
```

The `pom.xml` needs to declare all modules from which JaCoCo will collect `jacoco.exec` files:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>com.sgitario</groupId>
    <artifactId>parent</artifactId>
    <version>0.0.1-SNAPSHOT</version>
    <relativePath>../pom.xml</relativePath>
  </parent>

  <artifactId>coverage-report</artifactId>

  <build>
    <plugins>
      <plugin>
        <groupId>org.jacoco</groupId>
        <artifactId>jacoco-maven-plugin</artifactId>
        <executions>
          <execution>
            <id>report</id>
            <phase>verify</phase>
            <goals>
              <goal>report-aggregate</goal>
            </goals>
            <configuration>
              <dataFileIncludes>
                <dataFileInclude>**/jacoco.exec</dataFileInclude>
              </dataFileIncludes>
              <outputDirectory>${project.reporting.outputDirectory}/jacoco-aggregate</outputDirectory>
            </configuration>
          </execution>
        </executions>
      </plugin>
    </plugins>
  </build>

  <dependencies>
        <dependency>
            <groupId>com.sgitario</groupId>
            <artifactId>module-one</artifactId>
            <version>${project.version}</version>
        </dependency>
        <dependency>
            <groupId>com.sgitario</groupId>
            <artifactId>module-two</artifactId>
            <version>${project.version}</version>
        </dependency>
        <dependency>
            <groupId>com.sgitario</groupId>
            <artifactId>module-rest</artifactId>
            <version>${project.version}</version>
        </dependency>
        ...
  </dependencies>
</project>
```

Now we can run the tests and calculate coverage in one step with `./mvnw clean verify -Dcoverage`.
The report is generated at `coverage-report/target/site/jacoco-aggregate`.

**Quarkus only:** The Quarkus JaCoCo extension handles the special configuration required by Quarkus. For Quarkus services, the `coverage` profile should look like this:

```xml
<profile>
    <id>coverage</id>
    <activation>
        <property>
            <name>coverage</name>
        </property>
    </activation>

    <dependencies>
        <dependency>
            <groupId>io.quarkus</groupId>
            <artifactId>quarkus-jacoco</artifactId>
            <scope>test</scope>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.jacoco</groupId>
                <artifactId>jacoco-maven-plugin</artifactId>
                <executions>
                <execution>
                    <id>prepare-agent</id>
                        <goals>
                            <goal>prepare-agent</goal>
                        </goals>
                    <configuration>
                        <exclClassLoaders>*QuarkusClassLoader</exclClassLoaders>
                        <append>true</append>
                    </configuration>
                </execution>
                </executions>
            </plugin>
            <plugin>
            <artifactId>maven-surefire-plugin</artifactId>
            <configuration>
                <systemPropertyVariables>
                    <quarkus.jacoco.data-file>${project.build.directory}/jacoco.exec</quarkus.jacoco.data-file>
                    <quarkus.jacoco.reuse-data-file>true</quarkus.jacoco.reuse-data-file>
                    <quarkus.jacoco.report>false</quarkus.jacoco.report>
                </systemPropertyVariables>
            </configuration>
            </plugin>
        </plugins>
    </build>
</profile>
```

By default, the Quarkus JaCoCo extension generates a `quarkus-jacoco.exec` file, while the coverage-report project expects `jacoco.exec`. We can configure the extension to use `jacoco.exec`, skip generating its own report (since we generate one separately), and reuse the same data file for tests that do not use `@QuarkusTest`. We should also exclude `QuarkusClassLoader` so Quarkus-generated classes do not pollute the JaCoCo data.

## Final Hints

### Migrating unconventional project structures

Gradle is very flexible about project structure, which can lead to unconventional patterns. Maven is more restrictive, so if you're migrating from Gradle, you may need to adapt your project layout.

In the project we were migrating, the parent module also contained a REST service. In Maven, a POM cannot serve both purposes. Possible solutions include:

* Refactor the project to use a more conventional structure.
* Create a "virtual" module:

In Maven `pom.xml` Parent POM:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    <groupId>com.sgitario</groupId>
    <artifactId>parent</artifactId>
    <version>0.0.1-SNAPSHOT</version>
    <packaging>pom</packaging>

    <modules>
        <module>spring-parent</module>
        <module>module-one</module>
        <module>module-two</module>
        <module>module-rest</module> <!-- new -->
    </modules>
    
  </properties>
</project>
```

And in `module-rest/pom.xml`, we specify where the sources really are:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>com.sgitario</groupId>
    <artifactId>spring-parent</artifactId>
    <version>0.0.1-SNAPSHOT</version>
    <relativePath>../spring/parent/pom.xml</relativePath>
  </parent>

  <artifactId>module-rest</artifactId>

  <build>
    <sourceDirectory>../src/main/java</sourceDirectory>
    <testSourceDirectory>../src/test/java</testSourceDirectory>
    <resources>
      <resource>
        <directory>../src/main/resources</directory>
      </resource>
    </resources>
    <testResources>
      <testResource>
        <directory>../src/test/resources</directory>
      </testResource>
    </testResources>
</project>
```

### Use `relativePath` When Declaring Parent POMs

When defining a parent POM in a module's `pom.xml`, you'll often see the `relativePath` element. You might wonder why it's necessary. It is more than a formality: it helps Maven find the correct parent POM, especially when you're working on a multi-module project.

Maven looks for the parent POM in this order:
1. The local repository (your `.m2` directory).
2. Remote repositories such as Maven Central.
3. The file system path specified by `relativePath`.

Without `relativePath`, Maven may find a parent POM with the same `groupId`, `artifactId`, and `version` in the local repository (perhaps from a previous build) and use that cached version.
This can cause problems during development. If you've changed the parent POM, Maven might not see those changes because it is using the cached version, leaving you wondering why your updates have no effect.
