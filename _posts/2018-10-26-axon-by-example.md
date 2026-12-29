---
layout: post
title: Axon - CQRS with Spring Boot by examples
date: 2018-10-23
tags: [ Axon, Spring, Design Patterns ]
---

We introduced [CQRS](https://martinfowler.com/bliki/CQRS.html) architectures in an earlier post [here](https://sgitario.github.io/applying-event-sourcing-and-qcrs-in/), focusing on migrating a legacy monolith to a CQRS architecture. However, we didn't explore the implementation in code. Let's do that with [Axon Framework](https://axoniq.io/) and Spring Boot by building a library application from scratch.

# Some Concepts First

[Axon](https://axoniq.io/) is more than a framework: its infrastructure also includes Axon Server. The server manages the event bus and the mechanisms used to handle commands and queries:

![Axon Architecture]({{ site.url }}{{ site.baseurl }}/images/axon-architecture-1.png)

This image is taken from [the official Axon documentation](https://docs.axoniq.io/reference-guide/architecture-overview) for version 4.

## Event Store

Where will our events be stored? In the event store running on Axon Server (see *AxonServerEventStore.java* for more information). If we want to use an embedded event store in an RDBMS or MongoDB, Axon provides custom implementations. See [the documentation](https://docs.axoniq.io/reference-guide/1.3-infrastructure-components/repository-and-event-store#jdbceventstorageengine) for more information. We'd like to explore this further in the future.

## Aggregates

Aggregates are the domain objects in Axon. We can configure the application to map an aggregate to an entity in our database.

When the application connects, events are read on demand whenever a command targets an existing aggregate. To improve efficiency when processing multiple commands for the same aggregate, Axon supports caching repositories that keep aggregates in memory and avoid rereading the same events. Once an aggregate is synchronized, it is ready to use. See [*AggregateLifecycle.java*](https://axoniq.io/apidocs/3.1/org/axonframework/commandhandling/model/AggregateLifecycle.html).

# Getting Started

## Run Axon Server

We'll use [the official Docker image](https://hub.docker.com/r/axoniq/axonserver/) to start an Axon Server instance:

``` bash
docker run -d --name axonserver -p 8024:8024 -p 8124:8124 axoniq/axonserver
```

You can also start a server instance yourself by downloading the binaries [here](http://www.axonframework.org/download).

To verify that the installation succeeded, open `http://localhost:8024/` and check that the Axon dashboard appears:

![Axon Dashboard]({{ site.url }}{{ site.baseurl }}/images/axon-installation-1.png)

## Axon Framework: Maven Dependencies

We'll add the [Axon Spring Boot Starter Maven dependency](https://mvnrepository.com/artifact/org.axonframework/axon-core/4.0-M2) to the *pom.xml* file in each project:

```xml
<dependency>
    <groupId>org.axonframework</groupId>
    <artifactId>axon-spring-boot-starter</artifactId>
    <version>4.0</version>
</dependency>

<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-web</artifactId>
    <version>2.0.6.RELEASE</version>
</dependency>
```

This is the easiest way to get started with Axon. Spring Boot simplifies configuration by using Axon's default components. For more information, see [the documentation](https://docs.axoniq.io/reference-guide/1.3-infrastructure-components/spring-boot-autoconfiguration).

Axon also provides a useful [Spring Boot tutorial](https://docs.axoniq.io/axon-cookbook/basic-recipes/simple-application-using-axon-framework-and-spring-boot).

# The Library Application

Let's start coding! We'll build a library application that organizes books into different libraries.

![Diagram]({{ site.url }}{{ site.baseurl }}/images/axon-bookstore-diagram.jpg)

Let's think in terms of events. What is a library? In object-oriented programming, a library is a set of books. In event-driven programming, we can describe it as a series of events:

- Event 1: A library named "My Library" is created.
- Event 2: Book "x" is added to "My Library."
- Event 3: Book "y" is added to "My Library."

We can change how we define a library at any time by adding a new event. More importantly, events give us a history of the library over time.

Commands represent use cases in our application and can result in a set of events that define the current state.

With that in mind, let's continue building the application.

## Application: Spring Boot

We'll use Spring Boot, which is an easy way to start our application:

```java
@SpringBootApplication
public class Application {

	public static void main(String[] args) {
		SpringApplication.run(Application.class, args);
	}
}
```

**This is for testing only.** In production, we'd need a persistent event store and a distributed queue. We'll cover these refinements in a future post.

## Commands: Use Cases

Commands represent use cases in our application and must verify that the data is correct before adding an event. Therefore, we don't need to validate the events afterward.

**- Register a Library**

Let's define a command for registering a new library:

```java
public class RegisterLibraryCommand {
	@TargetAggregateIdentifier
	private final Integer libraryId;

	private final String name;

    // Constructor and getters
}
```

We'll identify each library by an integer ID and a name.

Let's create the `Library` aggregate:

```java
@Aggregate
public class Library {

	@AggregateIdentifier
	private Integer libraryId;
	private String name;
	private List<String> isbnBooks;

	protected Library() {
		// For Axon instantiation
	}

	@CommandHandler
	public Library(RegisterLibraryCommand cmd) {
		Assert.notNull(cmd.getLibraryId(), "ID should not be null");
		Assert.notNull(cmd.getName(), "Name should not be null");

		AggregateLifecycle.apply(new LibraryCreatedEvent(cmd.getLibraryId(), cmd.getName()));
	}

	// getters
}
```

The Axon Spring Boot starter scans for classes annotated with *@Aggregate* and registers them with the Axon application. It also finds methods annotated with *@CommandHandler* and invokes them when a command of the matching type is dispatched.

The constructor that takes a *RegisterLibraryCommand* indicates that this command creates the aggregate. We can also do this with:

```java
AggregateLifecycle.createNew(Library.class, Library::new);
```

Axon uses the other protected constructor to instantiate existing aggregates from events.

As mentioned earlier, events define the state of aggregates, so we need to record this creation as a new event:

```java
public class BookCreatedEvent {
	@TargetAggregateIdentifier
	private final Integer libraryId;
	private final String isbn;
	private final String title;

    // constructor and getters
}
```

Hold on—where do we set the library data? Not in the command handler: it validates the command data, but it should not update the aggregate state directly. When the application connects to Axon Server, it synchronizes the events and recreates the required aggregates. Therefore, we update the state while handling events:

```java
@Aggregate
public class Library {

	@AggregateIdentifier
	private Integer libraryId;
	private String name;
	private List<String> isbnBooks;

	protected Library() {
		// For Axon instantiation
	}

	@CommandHandler
	public Library(RegisterLibraryCommand cmd) {
		Assert.notNull(cmd.getLibraryId(), "ID should not be null");
		Assert.notNull(cmd.getName(), "Name should not be null");

		AggregateLifecycle.apply(new LibraryCreatedEvent(cmd.getLibraryId(), cmd.getName()));
	}

	// getters

	@EventSourcingHandler
	private void handleCreatedEvent(LibraryCreatedEvent event) {
		libraryId = event.getLibraryId();
		name = event.getName();
		isbnBooks = new ArrayList<>();
	}

}
```

We annotate methods with *@EventSourcingHandler* to handle events of a specific type and update the aggregate. **Don't confuse this with *@EventHandler*, which is used outside an aggregate class. We'll see an example later.**

**- Register a Book**

"I want to add a new book to my library." Let's write this command:

```java
public class RegisterBookCommand {
	@TargetAggregateIdentifier
	private final Integer libraryId;
	private final String isbn;
	private final String title;

    // constructor and getters
}
```

Now let's update our aggregate:

```java
@Aggregate
public class Library {

	@AggregateIdentifier
	private Integer libraryId;
	private String name;
	private List<String> isbnBooks;

	// constructors

	// getters

    // handleCreatedEvent command

	@CommandHandler
	public void addBook(RegisterBookCommand cmd) {
		Assert.notNull(cmd.getLibraryId(), "ID should not be null");
		Assert.notNull(cmd.getIsbn(), "Book ISBN should not be null");

		AggregateLifecycle.apply(new BookCreatedEvent(cmd.getLibraryId(), cmd.getIsbn(), cmd.getTitle()));
	}

	@EventSourcingHandler
	private void addBook(BookCreatedEvent event) {
		isbnBooks.add(event.getIsbn());
	}

}
```

Here's the *BookCreatedEvent* class:

```java
public class BookCreatedEvent {
	@TargetAggregateIdentifier
	private final Integer libraryId;
	private final String isbn;
	private final String title;

    // constructor and getters
}
```

Nothing new so far—but wait a second: we're using only the book's ISBN in the aggregate, so are we losing the title? Not exactly. We store the book data in another repository by listening for the *BookCreatedEvent* outside the aggregate.

We'll use a JPA repository and H2 as an in-memory database. We only need to add these two Maven dependencies:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-data-jpa</artifactId>
    <version>2.0.6.RELEASE</version>
</dependency>

<dependency>
    <groupId>com.h2database</groupId>
    <artifactId>h2</artifactId>
    <version>1.4.197</version>
</dependency>
```

Then create the repository with Spring Data:

```java
@Repository
public interface BookRepository extends CrudRepository<BookEntity, String> {
	List<BookEntity> findByLibraryId(Integer libraryId);
}
```

Finally, add a service that listens for events using the *@EventHandler* annotation:

```java
@Service
public class BookRepositoryProjector {

	private final BookRepository bookRepository;

	public BookRepositoryProjector(BookRepository bookRepository) {
		this.bookRepository = bookRepository;
	}

	@EventHandler
	public void addBook(BookCreatedEvent event) throws Exception {
		BookEntity book = new BookEntity();
		book.setIsbn(event.getIsbn());
		book.setLibraryId(event.getLibraryId());
		book.setTitle(event.getTitle());
		bookRepository.save(book);
	}
}
```

And that's all!

## Queries

We've implemented the use cases and commands. Now let's expose the data using the *@QueryHandler* annotation.

**Important: *@QueryHandler* annotations do not work on aggregate classes.**

**- Query List of Books**

If we own the repository where our data is stored, we can read directly from the Spring Data repository:

```java
@Service
public class BookRepositoryProjector {

	private final BookRepository bookRepository;

	// constructor

	// add book method

	@QueryHandler
	public List<BookBean> getBooks(GetBooksQuery query) {
		return bookRepository.findByLibraryId(query.getLibraryId()).stream()
            .map(e -> {
                BookBean book = new BookBean();
                book.setIsbn(e.getIsbn());
                book.setTitle(e.getTitle());
                return book;
            }).collect(Collectors.toList());
	}
}
```

Here's the *GetBooksQuery* class:

```java
public class GetBooksQuery {
	private final Integer libraryId;

    // constructor and getter
}
```

**- Get Library aggregate**

However, most of the time we'll want the current state of an aggregate because it represents our business view. We need to access the event store's *Repository*, where the aggregates are stored. Spring already provides the correct implementation in the application context; we only need to:

```java
@Service
public class LibraryProjector {
	private final Repository<Library> libraryRepository;

	public LibraryProjector(Repository<Library> libraryRepository) {
		this.libraryRepository = libraryRepository;
	}

	@QueryHandler
	public Library getLibrary(GetLibraryQuery query) throws InterruptedException, ExecutionException {
		CompletableFuture<Library> future = new CompletableFuture<Library>();
		libraryRepository.load("" + query.getLibraryId()).execute(future::complete);
		return future.get();
	}

}
```

Here's the *GetLibraryQuery* class:

```java
public class GetLibraryQuery {
	private final Integer libraryId;

    // constructor and getter
}
```

One oddity is that the *load* method accepts only strings as aggregate identifiers, while we use an integer. That's why we need to cast it to a string.

## REST layer

We now know how to handle commands and queries, but how do we invoke them?

Axon provides a *CommandGateway* interface for dispatching commands:

```java
commandGateway.send(new MyCommand(...));
```

It also provides a *QueryGateway* interface for dispatching queries:

```java
CompletableFuture<Library> future = queryGateway.query(new MyQuery(...), Library.class);
return future.get();
```

Here's what our REST API looks like:

```java
@RestController
public class LibraryRestController {

	private final CommandGateway commandGateway;
	private final QueryGateway queryGateway;

	@Autowired
	public LibraryRestController(CommandGateway commandGateway, QueryGateway queryGateway) {
		this.commandGateway = commandGateway;
		this.queryGateway = queryGateway;
	}

	@PostMapping("/api/library")
	public String addLibrary(@RequestBody LibraryBean library) {
		commandGateway.send(new RegisterLibraryCommand(library.getLibraryId(), library.getName()));
		return "Saved";
	}

	@GetMapping("/api/library/{library}")
	public Library getLibrary(@PathVariable Integer library) throws InterruptedException, ExecutionException {
		return queryGateway.query(new GetLibraryQuery(library), Library.class).get();
	}

	@PostMapping("/api/library/{library}/book")
	public String addBook(@PathVariable Integer library, @RequestBody BookBean book) {
		commandGateway.send(new RegisterBookCommand(library, book.getIsbn(), book.getTitle()),
				LoggingCallback.INSTANCE);
		return "Added";
	}

	@GetMapping("/api/library/{library}/book")
	public List<BookBean> addBook(@PathVariable Integer library) throws InterruptedException, ExecutionException {
		return queryGateway.query(new GetBooksQuery(library), ResponseTypes.multipleInstancesOf(BookBean.class)).get();
	}

}
```

## Run

We can run the application like any Spring Boot application. If the output includes the following:

``` plain
**********************************************
*                                            *
*  !!! UNABLE TO CONNECT TO AXON SERVER !!!  *
*                                            *
* Are you sure it's running?                 *
* If you haven't got Axon Server yet, visit  *
*       https://axoniq.io/download           *
*                                            *
**********************************************
```

This message means that the application cannot connect to Axon Server. Check that Axon Server is running, and then inspect the Axon dashboard in your browser.

- Add a library:

``` json
POST: http://localhost:8080/api/library
BODY:
{
	"libraryId": 1,
	"name": "My Library"
}
```

- Add a book:

``` json
POST: http://localhost:8080/api/library/1/book
BODY:
{
	"isbn":"123460",
	"title": "My Title",
	"author": "Jose Carvajal"
}
```

- Get books in a library:

``` plain
GET: http://localhost:8080/api/library/1/book
```

- Get Library:

``` plain
GET: http://localhost:8080/api/library/1
```

# Conclusion

We've introduced some of Axon's key features and how the framework works. Axon Framework makes it easy to implement a CQRS architecture and integrates well with Spring and Spring Cloud, including for service discovery. Axon is also highly customizable: we can refine even the smallest components of our architecture, which demonstrates how well designed the framework is.

On the other hand, although the documentation is extensive and useful, I would have appreciated more working examples of basic functionality for version 4. It also doesn't help when a Google search for a topic redirects to the first chapter of the Axon documentation.

See [my GitHub repository](https://github.com/Sgitario/axon-getting-started) for a complete example.
