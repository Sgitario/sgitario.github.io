---
layout: post
title: Exclude Tests by Maven Profile
date: 2021-03-16
tags: [ Maven ]
---

Maven profiles can completely override plugin configuration by using `combine.self`. In the following example, we'll exclude tests based on the active Maven profile:

```xml
<build>
    <plugins>
        <plugin>
            <artifactId>maven-failsafe-plugin</artifactId>
            <executions>
                <execution>
                <goals>
                    <goal>integration-test</goal>
                    <goal>verify</goal>
                </goals>
                <configuration>
                    <includes>
                        <include>**/*IT.java</include>
                    </includes>
                    <excludes>
                        <exclude>**/Special*IT.java</exclude>
                    </excludes>
                </configuration>
                </execution>
            </executions>
        </plugin>
    </plugins>
</build>
```

Now let's add a profile for running these tests:

```xml
<profiles>
    <profile>
        <id>special</id>
        <build>
            <plugins>
                <plugin>
                    <artifactId>maven-failsafe-plugin</artifactId>
                    <executions>
                        <execution>
                            <configuration>
                                <excludes combine.self="override"/>
                            </configuration>
                        </execution>
                    </executions>
                </plugin>
            </plugins>
        </build>
    </profile>
</profiles>
```

It couldn't be simpler!
Note that I used Failsafe, but the same approach works with the Surefire plugin.
