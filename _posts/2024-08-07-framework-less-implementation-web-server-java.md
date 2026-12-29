---
layout: post
title: Simple REST server written in native Java
date: 2024-08-07
tags: [ Java ]
---

Sometimes it's useful to see how things work without a framework hiding or simplifying the details. That's why I wanted to write a simple REST service in Java with these goals:
- Use no framework.
- Follow TDD, clean-code, and SOLID principles.
- Consider how many concurrent users it can support.

I won't use a data layer; instead, I'll store data in memory.

# Starting point

I'll use Maven to build the application and these test dependencies:
- JUnit 5, a standard choice for writing Java unit tests.
- REST Assured, for testing REST interfaces.

The source code is available [here](https://github.com/Sgitario/rest-server-java).

The main class is `org.sgitario.Application`:

```java
package org.sgitario;

public class Application {
    public static void main(String[] args) {
        System.out.println("Hello World!");
    }
}
```

Build the application with `mvn clean install`, then run `java -jar target/pure-java-rest-api-1.0-SNAPSHOT.jar`. It should print `Hello World!`.

# 1: Functional Requirements

What do we want to build?

- `GET /api/books`: Returns the list of books in the store.
- `PUT /api/books/{title}`: Adds a book and its author.
- `GET /api/books/{title}`: Returns the book's author.
- `DELETE /api/books/{title}`: Deletes a book.
- `POST /api/books`: Creates or updates a book's author.

# 2: Implement GET method `/api/books`

First, let's write the test:

```java
class GetBooksIntegrationTest extends BaseIntegrationTest {

    @Test
    void testGetBooksWhenNoBooksThenItShouldReturnEmptyList() {
        get("/api/books")
                .then()
                .statusCode(200)
                .body(is("[]"));
    }
}
```

Update the application to start the server:

```java
public class Application {

    public static final int SERVER_PORT = 8000;

    private HttpServer server;

    public void start() throws IOException {
        var controllers = ServiceLoader.load(RestController.class);
        server = HttpServer.create(new InetSocketAddress(SERVER_PORT), 0);
        server.createContext("/", (exchange -> {
            boolean handled = false;
            for (var controller : controllers) {
                if (exchange.getRequestURI().getPath().matches(controller.path())
                        && exchange.getRequestMethod().equalsIgnoreCase(controller.method().name())) {
                    String response = controller.handle(exchange);
                    if (response != null) {
                        OutputStream output = exchange.getResponseBody();
                        output.write(response.getBytes());
                        output.flush();
                    }

                    exchange.close();
                    handled = true;
                    break;
                }
            }

            if (!handled) {
                exchange.sendResponseHeaders(404, -1);
            }
        }));

        server.setExecutor(Executors.newCachedThreadPool()); // creates a default executor
        server.start();
    }

    public void stop() {
        if (server != null) {
            server.stop(0);
            server = null;
        }
    }

    public static void main(String[] args) throws IOException {
        new Application().start();
    }
}
```

Notes:
- We use Java's ServiceLoader API so we can easily add or modify the REST controllers we support.
- We implemented `start` and `stop` methods so the tests can start and stop the server.

Next, implement the controller:

```java
public class GetBooksRestController implements RestController {

    private final BookService bookService;

    public GetBooksRestController() {
        this(new BookService());
    }

    public GetBooksRestController(BookService bookService) {
        this.bookService = bookService;
    }

    @Override
    public String path() {
        return "/api/books$";
    }

    @Override
    public Method method() {
        return Method.GET;
    }

    @Override
    public String handle(HttpExchange exchange) throws IOException {
        String response = bookService.getBooks().stream().map(Book::title).toList().toString();
        exchange.sendResponseHeaders(200, response.getBytes().length);
        return response;
    }
}
```

Notes:
- This is the simplest approach I could think of for implementing the REST controller.
- There are two constructors: one for the application and one for tests, since we're not using a CDI framework.

Next, implement the repository:

```java
public class BookRepository {
    private static final Map<String, Book> BOOKS = new ConcurrentHashMap<>();

    public List<Book> getBooks() {
        return new ArrayList<>(BOOKS.values());
    }
}
```

Notes:
- As mentioned earlier, we're not using a database, so we'll store the books in an in-memory collection.
- `ConcurrentHashMap` avoids the locking required by a synchronized map for reads and updates.

With these changes, the test should pass.

# 3: Implement PUT method `/api/books/{title}`

The test:

```java
class AddBookByTitleIntegrationTest extends BaseIntegrationTest {

    @Test
    void testAddBookWhenEmptyRequestShouldReturn400() {
        RestAssured.given()
                .put("/api/books/Quijote")
                .then()
                .statusCode(400);
    }

    @Test
    void testAddBookShouldReturn201() {
        RestAssured.given().body("Cervantes")
                .put("/api/books/Quijote")
                .then()
                .statusCode(201);
    }
}
```

The controller:

```java
public class AddBookByTitleRestController implements RestController {

    private final BookService bookService;

    public AddBookByTitleRestController() {
        this(new BookService());
    }

    public AddBookByTitleRestController(BookService bookService) {
        this.bookService = bookService;
    }

    @Override
    public String path() {
        return "/api/books/(\\w)+$";
    }

    @Override
    public Method method() {
        return Method.PUT;
    }

    @Override
    public String handle(HttpExchange exchange) throws IOException {
        var parts = exchange.getRequestURI().getPath().split("/");
        String title = parts[parts.length - 1];
        String author = new String(exchange.getRequestBody().readAllBytes());
        if (author.isEmpty()) {
            exchange.sendResponseHeaders(400, 0);
            return null;
        }

        bookService.addBook(new Book(title, author));
        exchange.sendResponseHeaders(201, 0);
        return null;
    }
}
```

The "addBook" in the book service:

```java
public void addBook(Book book) {
    bookRepository.addBook(book);
}
```

And the one in the book repository:

```java
public void addBook(Book book) {
    BOOKS.put(book.title(), book);
}
```

With these changes, the test will now pass. 

# 4: Implement GET method `/api/books/{title}`

The test:

```java
class GetAuthorByBookIntegrationTest extends BaseIntegrationTest {

    @Test
    void testWhenBookDoesNotExistThenReturns404() {
        get("/api/books/Quijote")
                .then()
                .statusCode(404);
    }

    @Test
    void testWhenBookExistsThenReturnsAuthor() {
        givenExistingBook("Quijote", "Cervantes");
        get("/api/books/Quijote")
                .then()
                .statusCode(200)
                .body(is("Cervantes"));
    }
}
```

The controller:

```java
public class GetAuthorByBookRestController implements RestController {

    private final BookService bookService;

    public GetAuthorByBookRestController() {
        this(new BookService());
    }

    public GetAuthorByBookRestController(BookService bookService) {
        this.bookService = bookService;
    }

    @Override
    public String path() {
        return "/api/books/(\\w)+$";
    }

    @Override
    public Method method() {
        return Method.GET;
    }

    @Override
    public String handle(HttpExchange exchange) throws IOException {
        var parts = exchange.getRequestURI().getPath().split("/");
        String title = parts[parts.length - 1];
        String response = bookService.getAuthorByBook(title);
        if (response == null) {
            exchange.sendResponseHeaders(404, -1);
        } else {
            exchange.sendResponseHeaders(200, response.getBytes().length);
        }

        return response;
    }
}
```

And the new method "getAuthorByBook" in the service:

```java
public String getAuthorByBook(String title) {
    return getBooks().stream().filter(book -> book.title().equals(title))
            .map(Book::author)
            .findFirst()
            .orElse(null);
}
```

With these changes, the test will now pass. 

# 5: Implement DELETE method `/api/books/{title}`

The integration test:

```java
class DeleteBookByTitleIntegrationTest extends BaseIntegrationTest {

    @Test
    void testWhenBookDoesNotExistThenReturns404() {
        RestAssured.given()
                .delete("/api/books/Quijote")
                .then()
                .statusCode(404);
    }

    @Test
    void testWhenBookExistsThenReturn204() {
        RestAssured.given()
                .delete("/api/books/Quijote")
                .then()
                .statusCode(204);
    }
}
```

The controller:

```java
public class DeleteAuthorByBookRestController implements RestController {

    private final BookService bookService;

    public DeleteAuthorByBookRestController() {
        this(new BookService());
    }

    public DeleteAuthorByBookRestController(BookService bookService) {
        this.bookService = bookService;
    }

    @Override
    public String path() {
        return "/api/books/(\\w)+$";
    }

    @Override
    public Method method() {
        return Method.DELETE;
    }

    @Override
    public String handle(HttpExchange exchange) throws IOException {
        var parts = exchange.getRequestURI().getPath().split("/");
        String title = parts[parts.length - 1];
        boolean deleted = bookService.deleteBookByTitle(title);
        if (deleted) {
            exchange.sendResponseHeaders(204, -1);
        } else {
            exchange.sendResponseHeaders(404, -1);
        }

        return null;
    }
}
```

The new method "deleteBookByTitle" in the service:

```java
public boolean deleteBookByTitle(String title) {
    return bookRepository.deleteBookByTitle(title);
}
```

And the one in the repository:

```java
public boolean deleteBookByTitle(String title) {
    var book = BOOKS.remove(title);
    return book != null;
}
```

# 6: Implement POST method `/api/books`

The integration test:

```java
class AddBooksIntegrationTest extends BaseIntegrationTest {

    @Test
    void testAddBookWhenEmptyRequestShouldReturn400() {
        RestAssured.given()
                .post("/api/books/Quijote")
                .then()
                .statusCode(400);
    }

    @Test
    void testAddBookWhenWrongRequestShouldReturn400() {
        RestAssured.given().body("Quijote")
                .post("/api/books")
                .then()
                .statusCode(400);
    }

    @Test
    void testAddBookShouldReturn201() {
        RestAssured.given().body("Quijote-Cervantes")
                .post("/api/books")
                .then()
                .statusCode(201);
    }
}
```

The new controller:

```java
public class AddBooksRestController implements RestController {

    private final BookService bookService;

    public AddBooksRestController() {
        this(new BookService());
    }

    public AddBooksRestController(BookService bookService) {
        this.bookService = bookService;
    }

    @Override
    public String path() {
        return "/api/books$";
    }

    @Override
    public Method method() {
        return Method.POST;
    }

    @Override
    public String handle(HttpExchange exchange) throws IOException {
        String request = new String(exchange.getRequestBody().readAllBytes());
        String[] parts = request.split("-");
        if (parts.length != 2 || parts[0].isEmpty() || parts[1].isEmpty()) {
            exchange.sendResponseHeaders(400, 0);
            return null;
        }

        bookService.addBook(new Book(parts[0], parts[1]));
        exchange.sendResponseHeaders(201, 0);
        return null;
    }
}
```

With these changes, the test now will pass.

# Conclusion

There is plenty of room for improvement, but I wanted to show a simple framework-less REST server built with TDD and clean-code principles.

The source code is available [here](https://github.com/Sgitario/rest-server-java).
