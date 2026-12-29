---
layout: post
title: Using GraphQL as REST API
date: 2018-10-14
tags: [ GraphQL ]
---

[GraphQL](https://graphql.org/) helps define a structure or data model on the server and provides features that clients can use to query and modify the data.

Here's a quick example of what the GraphQL query language can do:

``` graphql
Query:
{ 
    posts {
        id
        title
    }
}
```

Results:

``` plain
{
    posts: [{
        id: "XX",
        title: "YY"
    }, 
    ... ]
}
```

Other features:
- We can mark fields as deprecated
- Properties to limit the output

``` plain
{ 
    posts (first : "10") {
        id
        title
    }
}
```

# Getting started

We followed the instructions in [here](https://graphql.org/graphql-js/):

```bash
npm init
npm install --save graphql
```

## Install dependencies

```bash
npm install --save express express-graphql request request-promise
```

And then we can start writing our graphql application as:

```js
const express = require('express');
const graphqlHTTP = require('express-graphql');
const schema = require('./schema');

const app = express();
app.use(graphqlHTTP({
  schema: schema,
  pretty: true,
  graphiql: true,
}));
app.listen(4000, () => {
  console.log('Server running at http://localhost:4000')
});
```

This will expose graphql via [graphical UI](https://github.com/graphql/express-graphql) using node express.

## Prepare the schema

In our app, we imported the schema module. Now, we need to write it:

```js
const { GraphQLInt,
    GraphQLString,
    GraphQLBoolean,
    GraphQLID,
    GraphQLList,
    GraphQLObjectType,
    GraphQLSchema
 } = require('graphql');

const BASE_URL = 'http://localhost:4000/';

var allAuthors = {
    // INIT YOUR DATA HERE
};

var allPosts = {
    // INIT YOUR DATA HERE
};

// Construct a schema, using GraphQL schema language
const Author = new GraphQLObjectType({
    name: "Author",
    fields: {
        id: { type: GraphQLInt },
        name: { type: GraphQLString }
    }
});

const Post = new GraphQLObjectType({
    name: "Post",
    fields: {
        id: { type: GraphQLInt },
        title: { type: GraphQLString },
        author: {
            type: Author,
            resolve: (rawPostData) => {
                let authorId = rawPostData.authorId;
                return request(BASE_URL + 'authors/${authorId}').then(JSON.parse); // REST Hateos to author entity
            }
        }
    }
});

const QueryType = new GraphQLObjectType({
    name: "Blog",
    fields: {
        title: { type: GraphQLString },
        authors: {
            type: GraphQLList(Author),
            args: {
                id: { type: GraphQLInt }
            },
            resolve: function (_, { id }) {
                return allAuthors[id];
            } 
        },
        posts: {
            type: GraphQLList(Post),
            args: {
                id: { type: GraphQLInt }
            },
            resolve: function (_, { id }) {
                return allPosts[id];
            }
        }
    }
    
});

module.exports = new GraphQLSchema({
    query: QueryType
});
```

Highlights:
- We first declare the GraphQL types
- Then our `Blog` schema contains a list of `Post` objects, and each post is written by an author.
- Finally, we mark the fields that can be queried with resolver functions, as we do for authors in `Post`.

## Create some data:

In the snippet above, we use an in-memory dictionary to store the data. A resolver can also retrieve data from another storage system or make an API call.

Resources I plan to explore in the future:
- [Mutations and Input Types](https://graphql.org/graphql-js/mutations-and-input-types/)
- [Constructors](https://graphql.org/graphql-js/constructing-types/)

# Conclusion

This quick introduction is based on [this InfoQ presentation](https://www.infoq.com/presentations/rest-graphql).

You can find the source code in [my GitHub repository](https://github.com/Sgitario/graphql-as-rest).
