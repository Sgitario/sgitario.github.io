---
layout: post
title: Introduction to Cypress
date: 2020-08-20
tags: [ Cypress, Javascript ]
---

[Cypress](https://www.cypress.io/) is a lightweight framework built by frontend developers for testing UI applications. It is gaining popularity alongside [Selenium](https://www.selenium.dev/) because it is easy to use, fast, and user-friendly.

It supports debugging, test retries, headless mode, and many other features through the Cypress browser. Tests are written in JavaScript and use the [Mocha](https://mochajs.org/) test runner, which should not be a limitation.

## Setting Up Cypress

**1. Install [Node.js](https://nodejs.org/en/) 8 or later.**
**2. Create a _package.json_ file with the following content:**

```json
{
  "name": "tests",
  "version": "1.0.0",
  "description": "",
  "main": "index.js",
  "scripts": {
    "cypress": "cypress open",
    "test": "cypress run"
  },
  "keywords": [],
  "author": "",
  "license": "ISC"
}
```

With this configuration, we can run our tests using either `npm run cypress` or `npm test`.

**3. Install Cypress:**

```sh
npm install cypress
```

Cypress creates the following directory structure:

- `cypress.json`: Cypress configuration.
- `cypress/fixtures`: Static data used by tests.
- `cypress/integration/examples`: Example test files.
- `cypress/plugins`: Customize Cypress behavior (see [the plugin guide](https://docs.cypress.io/guides/tooling/plugins-guide.html#Use-Cases)).
- `cypress/screenshots`: Screenshots or recordings created when tests run.

**4. Run Cypress:**

```sh
npx cypress open
```

This opens a browser where we can run the example tests.

## First Test Case

Let's write our first test in `cypress/integration/<name_of_test>.spec.js`. In Cypress, we use:

- **Actions or commands:** `cy.get(...).type()` or `.click()`.
- **Validations or assertions:** `cy.get(...).should()`.

For this test, we'll visit a TODO app included in the Cypress examples:

`cypress/integration/todoapp.spec.js`:
```js
/// <reference types="cypress" />

describe('todo actions', () => {

  beforeEach(() => {
    // given
    cy.visit('http://todomvc-app-for-testing.surge.sh') // browse to this URL
    cy.get('.new-todo').type("Clean room{enter}") // focus the input with class name new-todo, type some characters and click enter
  })

  it('should add a new element to the list', () => {
    // assert
    cy.get('label').should('have.text', 'Clean room') // validate the label is created with expected content
    cy.get('.toggle').should('not.to.checked') // validate that the toggle is not checked
  })

  it('should mark completed an element', () => {
    // when
    cy.get('.toggle').click() // mark the item as completed
    // assert
    cy.get('label').should('have.css', 'text-decoration-line', 'line-through') // validate the label is updated
  })

  it('should clear completed elements', () => {
    // given
    cy.get('.toggle').click() // mark the item as completed
    // when
    cy.contains('Clear completed').click() // Search an element with a text containing 'Clear completed' and click it.
    // assert
    cy.get('.todo-list').should('not.have.descendants', 'li') // Validate that the are no more items
  })
})
```

> This is only an example. For more commands, see [the official Cypress documentation](https://docs.cypress.io/api/api/table-of-contents.html).

### Run our tests!

Cypress supports two ways to run tests:

**- Interactively:** View the actions in the browser.

```sh
npx cypress open
```

Select the new test file and run it.

**- Non-interactively (headless mode):** View test results in the command line.

```sh
npx cypress run
```

We can also watch a rendered video to see what happened during each test.

### Improve tests using Page Objects

The idea is to replace code like this:

```js
cy.get('.new-todo').type("Clean room{enter}")
```

with a page object like this:

```js
todoPage.addTodo('Clean room')
```

To do this, create the page object class `cypress/page-objects/todo-page.js`:

```js
export class TodoPage {

  // browse to the TODO site
  navigate() {
    cy.visit('http://todomvc-app-for-testing.surge.sh')
  }

  // focus the input with class name new-todo, type some characters and click enter
  addTodo(todoText) {
    cy.get('.new-todo').type(todoText + "{enter}")
  }
}
```

Then our test looks like this:

`cypress/integration/todoapp.spec.js`:
```js
/// <reference types="cypress" />

import { TodoPage } from "../page-objects/todo-page";

describe('todo actions', () => {

  const todoPage = new TodoPage()

  beforeEach(() => {
    // given
    todoPage.navigate()
    todoPage.addTodo('Clean room')
  })

  // ...
})
```

> We could export the functions directly if the page object does not share data between tests.

## Tips

**- Use the Cypress browser to inspect the element you want to test.**

```js
cy.get('<the element that I inspected in the Cypress browser>')
```

**- Delay elements in the UI**

What if the page renders before some of its components load asynchronously? We can simulate this by adding a delay parameter to the URL:

```js
cy.visit('http://todomvc-app-for-testing.surge.sh/?delay-<MY_CLASS_ELEMENT=3000') // 3 sec
```

We can also configure a timeout for waiting until a component appears:

```js
cy.get('.<MY_CLASS_ELEMENT', {timeout: 6000})
```

**- Run only one test in a group**

We can mark a Mocha test with **it.only**:

```js
it.only('should ... 1', () => {
  // ...
})

it('should ... 2', () => {
  // ...
})
```

In this case, only the selected test runs. We can use `.only` on another test to run that one instead.

**- Disable automatic reruns when files change**

Add this setting to `cypress.json`:

```js
{
  "watchForFileChanges": false
}
```

This prevents Cypress from rerunning tests automatically when files change.
