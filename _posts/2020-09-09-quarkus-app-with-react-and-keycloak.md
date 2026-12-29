---
layout: post
title: Quarkus with React frontend secured with Keycloak
date: 2020-09-09
tags: [ Keycloak, Quarkus ]
---

I remember working as a full-time frontend developer and feeling confident with CSS, JavaScript, HTML, and [jQuery](https://jquery.com/). I know that sounds old-fashioned now! As a backend developer, I've kept an eye on how frontend frameworks have evolved: [Angular](https://angular.io/), [React](https://reactjs.org/), [Vue.js](https://vuejs.org/), and others. I also tried Angular 2.x and 4.x and enjoyed them. Now let's try React!

To be honest, I don't really like React's component-based development model, which is why I've always preferred Angular. However, React integrates well with [Quarkus](https://quarkus.io/), and I wanted to demonstrate how to secure these applications with [Keycloak](https://www.keycloak.org/).

## Requirements
- [Node.js](https://nodejs.org/en/) 12.x or later.
- [Java](https://openjdk.java.net/) 17 or later
- [Maven](https://maven.apache.org/).

## 1. Create a Quarkus Application

Let's create a Quarkus application using the [OIDC](https://quarkus.io/guides/security-openid-connect) extension for security and the [RESTEasy JSON-B](https://quarkus.io/guides/rest-json) extension to serialize endpoint responses as JSON.

```sh
mvn io.quarkus:quarkus-maven-plugin:2.16.2.Final:create \
     -DprojectGroupId=org.sgitario.quarkus \
     -DprojectArtifactId=quarkus-react \
     -DclassName="org.sgitario.quarkus.GreetingResource" \
     -Dpath="/hello" \
     -Dextensions="oidc, resteasy-reactive-jsonb"
cd quarkus-react
```

Our application will also have a REST endpoint at `/hello`. Before running it, we need to configure the OIDC provider.

## 2. Configure the OIDC Provider

We'll use a Keycloak instance running in Docker:

``` bash
docker run -e KEYCLOAK_USER=admin -e KEYCLOAK_PASSWORD=admin -p 8280:8080 jboss/keycloak
```

Then, we need to create the client and we'll be using the default "admin" user and the role "create-realm".

- Get an access token:
```sh
> export TKN=$(curl -X POST http://localhost:8280/auth/realms/master/protocol/openid-connect/token \
 -H "Content-Type: application/x-www-form-urlencoded" \
 -d "username=admin" \
 -d 'password=admin' \
 -d 'grant_type=password' \
 -d 'client_id=admin-cli' | jq -r '.access_token')
```

- Create a client called "react-client":

```sh
> curl -X POST http://localhost:8280/auth/admin/realms/master/clients \
 -H "authorization: Bearer $TKN" \
 -H "Content-Type: application/json" \
 --data \
 '{
    "id": "react-client",
    "name": "react-client",
    "redirectUris": ["*"],
    "publicClient": true
 }' 
```

With Keycloak running and the client configured, update the Quarkus application's *application.properties*:

``` properties
quarkus.oidc.application-type=web-app
quarkus.oidc.auth-server-url=http://localhost:8280/auth/realms/master
quarkus.oidc.client-id=react-client
quarkus.oidc.roles.source=accesstoken

quarkus.http.auth.permission.authenticated.paths=/*
quarkus.http.auth.permission.authenticated.policy=authenticated
```

> Note that `quarkus.oidc.roles.source` is set to `accesstoken`, so Quarkus gets the user's roles from the access token.

## 3. Expose User Information

Let's create a new User resource in the Quarkus application:

```java
@Path("/api/user")
public class UserResource {

    @Inject
    SecurityIdentity identity;

    @GET
    @Path("/me")
    @Produces(MediaType.APPLICATION_JSON)
    @NoCache
    public User me() {
        return new User(identity);
    }

    public static class User {

        private final String userName;
        private final Set<String> roles;

        User(SecurityIdentity identity) {
            this.userName = identity.getPrincipal().getName();
            this.roles = identity.getRoles();
        }

        public String getUserName() {
            return userName;
        }
        
        public Set<String> getRoles() {
			      return roles;
		    }
    }
}
```

Now we can try the Quarkus application:

```sh
mvn clean compile quarkus:dev
```

Then, when you visit [http://localhost:8080/api/user/me](http://localhost:8080/api/user/me), you'll be redirected to Keycloak to sign in, then shown the user data:

```json
{"roles":["create-realm","offline_access","admin","uma_authorization"],"userName":"admin"}
```

## 4. Create the React Application

Let's create the React application using the `npx` npm tool:

```sh
> mkdir src/main/webapp && cd src/main/webapp/
> npx create-react-app .
```

Next, we need to integrate the React web application with Quarkus and Maven so that every Quarkus build also packages the React app. We can use the [Quinoa Quarkus extension](https://quarkiverse.github.io/quarkiverse-docs/quarkus-quinoa/dev/#getting-started); add it to *pom.xml*:

```xml
<dependency>
    <groupId>io.quarkiverse.quinoa</groupId>
    <artifactId>quarkus-quinoa</artifactId>
    <version><!-- use compatible version with your Quarkus version --></version>
</dependency>
```

Then configure Quinoa to use the web app directory, `src/main/webapp`, by adding this property:

``` properties
quarkus.quinoa.ui-dir=src/main/webapp
```

Now, if we run the Quarkus application again and visit [http://localhost:8080/](http://localhost:8080/), we'll be redirected to Keycloak to authenticate and then see the React application.

## 5. Configure React to Get the Logged-In User

What if our React app needs to show functionality based on user roles? We could expose a Quarkus endpoint such as `user/roles/XXX` that returns `true` when the logged-in user has the `XXX` role. Instead, let's update **src/main/webapp/src/App.js**:

```js
import React from 'react';
import logo from './logo.svg';
import './App.css';

function App() {

  const [userLogged, setUserLogged] = React.useState({});

  fetch('/api/user/me')
    .then(res => res.json())
	.then((data) => {
	  setUserLogged(data)
	})
	.catch(console.log);
	  
  const getUserName = () => {
    return userLogged.userName;
  }
	
  const isAuthenticated = () => {
    return userLogged != null && userLogged.userName != null;
  }
	  
  const hasRole = (roles) => {
    return userLogged != null && userLogged.roles != null && roles.some(role => userLogged.roles.includes(role));
  }

  return (
    <div className="App">
      <header className="App-header">
        <img src={logo} className="App-logo" alt="logo" />
        {!isAuthenticated() && <p><h2>You are not authenticated</h2></p>}
        {isAuthenticated() && <p>
          <h2>Hello {getUserName()}!</h2>
          {hasRole(['create-realm']) && <p>You have the Create Realm role, congratulations!</p>}
          {!hasRole(['create-realm']) && <p>You don't have the Create Realm role, sorry!</p>}        
        </p>}
      </header>
    </div>
  );
}

export default App;
```

We use the `/api/user/me` endpoint to fetch the logged-in user from Quarkus and define methods to check whether the user is authenticated and has specific roles.

When we run the application, we should see something like this:

![Travel Site]({{ site.url }}{{ site.baseurl }}/images/react_quarkus_keycloak_1.png)

Happy coding!

## Conclusions

Source code can be found [here](https://github.com/Sgitario/quarkus-react-keycloak).
