---
layout: post
title: jBPM Introduction
date: 2020-01-03
tags: [ jBPM ]
---

Continuing the Decision Manager series on my blog, this post introduces the basics of [jBPM](https://www.jbpm.org/) (Java Business Process Management). jBPM lets us model business logic with flowcharts using the [BPMN 2.0](https://www.omg.org/spec/BPMN/2.0/) standard. We'll use the same example as in the previous [post](https://sgitario.github.io/drools-introduction/).

The jBPM environment lets developers deploy and execute business processes while business analysts monitor what is happening in the solution.

## Installation

jBPM provides an Eclipse plugin and a web-based tool for editing business flowcharts. In this post, we'll use the web-based tool.

First, deploy a jBPM server with Docker Compose using the image from [here](https://hub.docker.com/r/jboss/jbpm-server-full):

*docker-compose.yml*:

```yml
version: '2'

volumes:
  mysql_data:
    driver: local

services:
  mysql:
    image: mysql:5.7
    volumes:
    - mysql_data:/var/lib/mysql
    environment:
      MYSQL_ROOT_PASSWORD: root
      MYSQL_DATABASE: jbpm
      MYSQL_USER: jbpm
      MYSQL_PASSWORD: jbpm
  jbpm:
    image: jboss/business-central-workbench-showcase
    environment:
      JBPM_DB_DRIVER: mysql
      JBPM_DB_HOST: mysql
    ports:
      - 8080:8080
      - 8001:8001
    depends_on:
      - mysql
  kie-server:
    image: jboss/kie-server-showcase
    environment:
      KIE_SERVER_LOCATION: http://kie-server:8080/kie-server/services/rest/server
      KIE_SERVER_CONTROLLER: http://jbpm:8080/business-central/rest/controller
      KIE_MAVEN_REPO: http://jbpm:8080/business-central/maven2
    ports:
      - 8180:8080
    depends_on:
      - jbpm
```

Then start it:

```bash
docker-compose up
```

Our jBPM server now uses MySQL for persistent storage. Open [Business Central](http://localhost:8080/business-central) in your browser.

![Business Central]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-1.png)

The deployment includes these components:

- **MySQL:** Persistent storage for our data.
- [**KIE Server**](https://docs.jboss.org/drools/release/6.2.0.Final/drools-docs/html/ch19.html): Instantiates and executes rules.
- [**jBPM Workbench**](https://docs.jboss.org/jbpm/v6.0/userguide/wb.Workbench.html): The workbench for Drools rules described in the [Drools post](https://sgitario.github.io/drools-introduction/).

## Learn by example

As mentioned in the introduction, we'll use the same example as in the previous post: a rule that determines which person is older than Jose.

In Business Central, let's create a new project by selecting *Projects*.

![Create Project]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-2.png)

Name the project "Older Age":

![Create Project]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-3.png)

Then click *Add*.

### Assets

Now that we've created the project, we can add assets. An asset is a versioned component, such as a process, data object, test scenario, or Drools script. Assets are stored in an internal Git repository, which enables collaboration among team members.

For this example, we'll add a few assets:

![Add Asset]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-4.png)

- The Person Data Object:

![Add Data Object]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-7.png)

![Add Data Object]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-6.png)

- The Drools rule:

![Add Rule]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-5.png)

And let's create our rule (more about Drool rules in [here](https://sgitario.github.io/drools-introduction/)):

![Add Rule]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-8.png)

### Test our Project

We need to add a new **Test Scenario** asset and define two scenarios:

![Add Rule]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-9.png)

The first scenario checks that we detect older people; the second checks the opposite.

If we run the test now, it fails because our rule does not yet set the *isOld* field. Let's fix the rule asset we added earlier:

![Updated Rule]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-10.png)

After saving the rule, return to the test scenario and click **Run scenarios**. The tests should now pass.

### Deploy our Project

Finally, we can build and deploy the project to our execution server. This introduces another important concept: [KJAR](https://docs.jboss.org/jbpm/release/7.31.0.Final/jbpm-docs/html_single/index.html#_maven). All the project's assets are packaged into a Maven project containing a `kmodule` descriptor with the information required by the executors. The generated artifacts are installed in an internal repository in Business Central and made available to all executors.

![Deploy Project]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-11.png)

After we click *Deploy*, we should see the following in the logs:

``` plain
jbpm_1        | 11:46:39,657 INFO  [org.kie.server.controller.websocket.notification.WebSocketNotificationService] (default task-16) WebSocket notification about change requested on server ServerTemplateKey{id='kie-server-4c3043051b7e', name='kie-server-4c3043051b7e'} with container spec ContainerSpec{releasedId=com.myspace:OlderAge:1.0.0-SNAPSHOT, configs={RULE=org.kie.server.controller.api.model.spec.RuleConfig@c81de3a, PROCESS=org.kie.server.controller.api.model.spec.ProcessConfig@bd2a4c03}, status=STARTED} ContainerSpecKey{id='OlderAge_1.0.0-SNAPSHOT', containerName='OlderAge', serverTemplateKey=ServerTemplateKey{id='kie-server-4c3043051b7e', name='kie-server-4c3043051b7e'}} with following result [Container{serverInstanceId='kie-server-4c3043051b7e@kie-server:8080', resolvedReleasedId=com.myspace:OlderAge:1.0.0-SNAPSHOT, messages=[org.kie.server.api.model.Message@6ce5dbd], status=STARTED} ContainerKey{serverTemplateId='kie-server-4c3043051b7e', containerSpecId='OlderAge_1.0.0-SNAPSHOT', containerName='null', url='http://kie-server:8080/kie-server/services/rest/server/containers/OlderAge_1.0.0-SNAPSHOT'}]
```

Note the project URL: `http://kie-server:8080/kie-server/services/rest/server/containers/OlderAge_1.0.0-SNAPSHOT`. We'll use it to run the project with `curl`:

```bash
curl --location --request POST 'http://localhost:8180/kie-server/services/rest/server/containers/instances/OlderAge_1.0.0-SNAPSHOT' \
--header 'Content-Type: application/json' \
--header 'X-KIE-ContentType: JSON' \
-u 'kieserver:kieserver1!' \
--data-raw '{
      "lookup" : null,
      "commands" : [ {
        "insert" : {
	          "object": {
		          "com.myspace.olderage.Person": {
		            "name": "Jose",
		            "age": 25
		          }
		        }
	        }
        },
        {
        "insert" : {
          "object": {
	          "com.myspace.olderage.Person": {
	            "name": "Victor",
	            "age": 26
	          }
	        }
        }
 
      }, {
        "fire-all-rules" : { }
      } ]
    }'
```

Response:

``` json
{
  "type" : "SUCCESS",
  "msg" : "Container OlderAge_1.0.0-SNAPSHOT successfully called.",
  "result" : {
    "execution-results" : {
      "results" : [ ],
      "facts" : [ ]
    }
  }
}
```

If we're using Postman, the `-u` parameter configures basic authentication.

## Process Definitions

So far, we've deployed the project and executed it with REST requests sent directly to a KIE Server node. However, that is not how jBPM is intended to be used. We shouldn't need to know which KIE Server node will execute our logic.

Instead, jBPM lets us compose processes that trigger actions, including manual user tasks:

- Processes can be started manually (through REST or a web form) or automatically (after receiving an event, such as an email or queue message).
- Actions can be manual (user tasks with auto-generated or custom forms) or automatic (such as a Drools rule or decision table).

We'll work with input and output variables and parameters throughout. We orchestrate these processes and actions using business-process flowcharts.

### BPMN

Before going forward, please take a look to BPMN modelling:

<iframe src="https://drive.google.com/file/d/1lc6QE6M_afIEUzQNaDWbiyFIle9ahno6/preview" width="640" height="480"></iframe>

### Business Process Asset

Let's start designing the business process by selecting this asset:

![Updated Rule]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-process-asset.png)

Then add a Start event, a Business Rule task, and an End event:

![Process flowchart]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-process-flowchart.png)

Our business process needs two variables: (1) the person representing Jose, whom we compare against, and (2) the other person. Select the business process properties and add these variables under **Process Data**:

![Process Variables]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-process-variables.png)

This step is important because jBPM auto-generates forms based on these input variables. To customize a form, add a new asset called **Form**:

![Person Form asset]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-process-form.png)

For example, we don't want the `isOld` field to appear in the form because our Drools rule manages it.

Returning to the business process asset, we need to configure the Business Rule component by specifying:

- **Data Assignments:** Select the two variables we added in the process properties:

![Data Assignments]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-process-checkpersons-data.png)

- **Implementation/Execute:** Select the DRL language and create a rule flow group called `checkolder`.

> **Note:** We specified the `checkolder` rule flow group, which means that jBPM will execute all DRL rules in that group. Our rule is not yet registered in this group, so we need to update it:

![Drool Flow group]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-process-script.png)

Now we can build and deploy the project again. That's all! We could add logging or send a notification afterward, but let's keep it simple.

### Process Instance

We now have a business process, but how do we execute it? When we create a business process, jBPM also creates a process definition, which we use to create process instances. It's similar to a method: the process definition is the method, and creating a process instance is like invoking it.

![Project Definition Home]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-definition-home.png)

Click **Process Definitions** to see the following:

![Project Definition Item]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-definition-process.png)

Select the **Check Persons** process definition, then click **New Process Instance**. The person form appears:

![Project Instance Form]({{ site.url }}{{ site.baseurl }}/images/jbpm-bussiness-central-definition-form.png)

After clicking **Run**, the process should complete successfully, and we should see the script trace in the logs:

``` plain
kie-server_1  | 08:29:27,019 INFO  [stdout] (default task-1) Victor is older than Jose
```

## Conclusions

Other features were out of scope for this post, but we'll revisit them soon:

- Pluggable persistence and transactions based on JPA / JTA.
- Pluggable human task service based on WS-HumanTask for including tasks that need to be performed by human actors.
- Management console supporting process instance management, task lists and task form management, and reporting.
- Optional process repository to deploy your process (and other related knowledge).
- History logging (for querying / monitoring / analysis).
- Integration with various frameworks such as CDI/EJB, Spring(Boot), OSGi, etc.

Credits to:
- [mastertheboss](http://www.mastertheboss.com/jboss-jbpm/drools/getting-started-with-business-central-workbench)
- [Red Hat Documentation](https://docs.jboss.org/jbpm/release/7.31.0.Final/jbpm-docs/html_single/index.html#_my_first_business_application)
