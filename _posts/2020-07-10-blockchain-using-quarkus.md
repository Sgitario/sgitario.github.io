---
layout: post
title: Blockchain using Custom Ethereum Network in Quarkus
date: 2020-07-10
tags: [ Blockchain, Quarkus ]
---

We introduced blockchain and Ethereum in [an earlier post](https://sgitario.github.io/ethereum-and-solidity-getting-started/) and built a simple Lottery example [with Spring Boot](https://sgitario.github.io/blockchain-using-springboot/).

In this post, we'll implement the same Lottery example with [Quarkus](https://quarkus.io/), a fast Java framework with a low memory footprint. What if we used a Quarkus application to mine an Ethereum network? We could run **many more** instances with the same resources than with a Spring application.

What will we build? Since the purpose of this blog is learning, we'll:
- Create a custom Web3j Client extension for Quarkus that others can reuse.
- Create a Quarkus Lottery application using the custom extension and Solidity, as we did [with Spring Boot](https://sgitario.github.io/blockchain-using-springboot/).
- Add integration tests to cover the application's functionality.

## Create Custom Web3j Client Extension

Quarkus extensions provide common functionality across Quarkus applications. Here, we want the extension to configure the Web3j client so that an application can inject it like this:

```java
@Inject
Web3j web3j;
``` 

We can then configure the client through properties.

Next, let's look at how Quarkus works. Quarkus does a lot at build time, which is one reason it starts quickly. When we run the application, much of the work is already done. For our Web3j client extension, we want to declare the service at build time and configure it at runtime, so we can change settings without recompiling the entire application.

There are many [guides](https://quarkus.io/guides/writing-extensions) to creating Quarkus extensions, so we won't cover every detail here.

To get started, create the custom extension using the Maven command line:

``` bash
mvn io.quarkus:quarkus-maven-plugin:1.6.0.Final:create-extension -N \
    -Dquarkus.artifactIdBase=web3j-client \
    -Dquarkus.artifactIdPrefix=quarkus- \
    -Dquarkus.nameBase="Web3j Client Extension"
``` 

This creates a parent module with two subfolders:

- **runtime:** Exposes functionality that applications can use.
- **deployment:** Integrates the extension with the Quarkus build.

### Runtime

As mentioned, our goal is to expose the Web3j client, so we need *Web3jClientProducer.java*:

```java
@ApplicationScoped
public class Web3jClientProducer {

	private volatile Web3jConfiguration config;

	void initialize(Web3jConfiguration config) {
		this.config = config;
	}

	@Singleton
	@Produces
	public Web3j web3j() {
		return Web3j.build(new HttpService(config.url));
	}
}
```

The CDI annotations should be familiar, so I won't explain them here. The important point is that the producer expects *Web3jConfiguration.java*:

```java
@ConfigRoot(phase = ConfigPhase.RUN_TIME)
public class Web3jConfiguration {
	/**
	 * Web3j URL to use.
	 */
	@ConfigItem
	public String url;
}
```

The configuration has one parameter: the Ethereum URL to connect to. We mark it as runtime-configurable so Quarkus can verify that everything is configured properly.

We still need a component to inject the configuration into the producer. In Quarkus, this is handled by a recorder. See *Web3jRecorder.java*:

```java
@Recorder
public class Web3jRecorder {

	public void update(BeanContainer beanContainer, Web3jConfiguration configuration) {
		Web3jClientProducer producer = beanContainer.instance(Web3jClientProducer.class);
		producer.initialize(configuration);
	}

}
```

Again, Quarkus uses the **@Recorder** annotation to validate the configuration.

### Deployment

We have all our components and the service to expose, but what calls the recorder? In the deployment module, a Quarkus component called a processor handles this. See *QuarkusWeb3jClientProcessor.java*:

```java
class QuarkusWeb3jClientProcessor {

	private static final String FEATURE = "web3j-client";

	@BuildStep
	void build(BuildProducer<FeatureBuildItem> featureProducer,
			BuildProducer<AdditionalBeanBuildItem> additionalBeanProducer,
			BuildProducer<BeanContainerListenerBuildItem> containerListenerProducer) {

		featureProducer.produce(new FeatureBuildItem(FEATURE));

		additionalBeanProducer.produce(AdditionalBeanBuildItem.unremovableOf(Web3jClientProducer.class));
	}

	@BuildStep
	@Record(ExecutionTime.RUNTIME_INIT)
	void configureProducer(Web3jRecorder recorder, BeanContainerBuildItem beanContainerBuildItem,
			Web3jConfiguration configuration) {
		recorder.update(beanContainerBuildItem.getValue(), configuration);
	}

}
```

Here, we declare a feature called `web3j-client` and specify that its configuration is provided at runtime.

To verify that everything works as expected, let's add an integration test to the deployment module:

```java
public class QuarkusWeb3jClientTest {
	@RegisterExtension
	static final QuarkusUnitTest config = new QuarkusUnitTest()
			.setArchiveProducer(() -> ShrinkWrap.create(JavaArchive.class))
			.withConfigurationResource("application.properties");

	@Inject
	Web3jConfiguration web3j;

	@Test
	public void checkUrlIsLoaded() {
		assertEquals(web3j.url, "http://localhost:8545");
	}
}
```

To use `QuarkusUnitTest`, we need to add this dependency to the deployment module's Maven POM:

```xml
<dependency>
  <groupId>io.quarkus</groupId>
  <artifactId>quarkus-junit5-internal</artifactId>
  <scope>test</scope>
</dependency>
```

## Lottery Application

A good starting point for a Quarkus application is [code.quarkus.io](https://code.quarkus.io/). For this example, I selected the `resteasy-jsonb` and `smallrye-openapi` extensions.

Now let's use our custom extension to create the Quarkus application. We only need to add the Maven dependency to *pom.xml*:

```xml
<dependency>
  <groupId>org.sgitario.quarkus</groupId>
  <artifactId>quarkus-web3j-client</artifactId>
</dependency>
```

Next, we'll implement the same service we created [with Spring Boot](https://sgitario.github.io/blockchain-using-springboot/):

```java
@ApplicationScoped
public class LotteryService {

	private static final Logger LOGGER = Logger.getLogger(LotteryService.class);

	@Inject
	Web3j web3j;
	@Inject
	LotteryProperties config;

	private Map<String, String> lotteryByOwner = new ConcurrentHashMap<>();

	public BigDecimal getBalance(String owner) throws IOException {
		BigInteger wei = web3j.ethGetBalance(lotteryByOwner.get(owner), DefaultBlockParameterName.LATEST).send()
				.getBalance();
		return Convert.fromWei(wei.toString(), Unit.ETHER);
	}

	public void join(String owner, String account, BigDecimal ethers) throws Exception {
		Lottery lottery = loadContract(owner, account);
		TransactionReceipt tx = lottery.enter(Convert.toWei(ethers, Unit.ETHER).toBigInteger()).send();
		tx.getLogs().forEach(LOGGER::info);
	}

	public String deployLottery(String owner) throws Exception {
		LOGGER.info("Deploying Lottery...");
		Lottery contract = Lottery.deploy(web3j, txManager(owner), config.gas()).send();
		LOGGER.info("Deployed new contract with address: " + contract.getContractAddress());
		lotteryByOwner.put(owner, contract.getContractAddress());
		return contract.getContractAddress();
	}

	@SuppressWarnings("unchecked")
	public List<String> getPlayers(String owner) throws Exception {
		Lottery lottery = loadContractFromOwner(owner);
		List<String> players = lottery.getPlayers().send();
		return players;
	}

	public String pickWinner(String owner) throws Exception {
		Lottery lottery = loadContractFromOwner(owner);
		lottery.pickWinner().send();
		lotteryByOwner.remove(owner);
		return lottery.getWinner().send();
	}

	private Lottery loadContractFromOwner(String owner) {
		return loadContract(owner, owner);
	}

	private Lottery loadContract(String owner, String accountAddress) {
		return Lottery.load(lotteryByOwner.get(owner), web3j, txManager(accountAddress), config.gas());
	}

	private TransactionManager txManager(String address) {
		return new ClientTransactionManager(web3j, address);
	}
}
```

This service uses properties specific to our Lottery application:

```java
@ConfigProperties(prefix = "lottery.contract")
public class LotteryProperties {
	private BigInteger gasPrice;
	private BigInteger gasLimit;

	// getters and setters

	@Transient
	public StaticGasProvider gas() {
		return new StaticGasProvider(gasPrice, gasLimit);
	}
}
```

Now let's expose this service through REST:

```java
@Path("/lottery")
@Produces(MediaType.APPLICATION_JSON)
@Consumes(MediaType.APPLICATION_JSON)
@Tags(value = @Tag(name = "lottery", description = "All the Lottery methods"))
public class OwnerResource {

	@Inject
	LotteryService service;

	@POST
	@Path("/{owner}")
	@Operation(summary = "Deploy a new Lottery ")
	@APIResponses(value = { @APIResponse(responseCode = "200", description = "Return the lottery account") })
	public Account deploy(@Parameter(description = "Owner account", required = true) @PathParam("owner") String owner)
			throws Exception {
		Account account = new Account();
		account.setAccount(service.deployLottery(owner));
		return account;
	}

	@GET
	@Path("/{owner}/balance")
	@Operation(summary = "Get the balance of the Lottery contract")
	@APIResponses(value = { @APIResponse(responseCode = "200", description = "Return the lottery balance") })
	public Quantity getBalance(
			@Parameter(description = "Owner account", required = true) @PathParam("owner") String owner)
			throws Exception {
		Quantity quantity = new Quantity();
		quantity.setEthers(service.getBalance(owner));
		return quantity;
	}

	@POST
	@Path("/{owner}/finish")
	@Operation(summary = "Finish the Lottery and pick a winner")
	@APIResponses(value = {
			@APIResponse(responseCode = "200", description = "Return the winner account", content = @Content(schema = @Schema(implementation = Account.class))) })
	public Account pickWinner(
			@Parameter(description = "Owner account", required = true) @PathParam("owner") String owner)
			throws Exception {
		Account winner = new Account();
		winner.setAccount(service.pickWinner(owner));
		return winner;
	}

	@GET
	@Path("/{owner}/players")
	@Operation(summary = "Return all the players in the lottery")
	@APIResponses(value = { @APIResponse(responseCode = "200", description = "Return the list of players") })
	public List<String> getPlayers(
			@Parameter(description = "Owner account", required = true) @PathParam("owner") String owner)
			throws Exception {
		return service.getPlayers(owner);
	}

	@POST
	@Path("/{owner}/players/{account}")
	@Consumes(MediaType.APPLICATION_JSON)
	@Operation(summary = "Join a new player in the lottery")
	public void joinLottery(@Parameter(description = "Owner account", required = true) @PathParam("owner") String owner,
			@Parameter(description = "Player account", required = true) @PathParam("account") String account,
			@Parameter(description = "Quantity", required = true) Quantity quantity) throws Exception {
		service.join(owner, account, quantity.getEthers());
	}
}
```

Note that I'm using [OpenAPI annotations](https://quarkus.io/guides/openapi-swaggerui) to document the REST API.

### Integration Tests

To cover this functionality with integration tests, we need a running Ethereum network and some accounts. I'll use [Testcontainers](https://www.testcontainers.org/), which uses Docker to start containers and works well with [JUnit 5](https://junit.org/junit5/docs/current/user-guide/).

```xml
<dependency>
  <groupId>org.testcontainers</groupId>
  <artifactId>testcontainers</artifactId>
  <scope>test</scope>
</dependency>
```

To run the Ethereum network, we'll use [the Ganache Docker image](https://hub.docker.com/r/trufflesuite/ganache-cli/):

```java
public class GanacheTestResource implements QuarkusTestResourceLifecycleManager {

	public static final String URL_PROPERTY = "quarkus.web3j.url";
	private static final int PORT = 8545;
	private static final Logger LOGGER = LoggerFactory.getLogger(GanacheTestResource.class);

	private final GenericContainer<?> resource;

	@SuppressWarnings("resource")
	public GanacheTestResource() {
    resource = new GenericContainer<>("trufflesuite/ganache-cli")
        .withExposedPorts(PORT)
        .withCommand("--accounts 10")
        .withLogConsumer(new Slf4jLogConsumer(LOGGER))
				.waitingFor(Wait.forLogMessage(".*Listening on 0.0.0.0.*", 1));
	}

	@Override
	public Map<String, String> start() {
		resource.start();
		return Collections.singletonMap(URL_PROPERTY, getNodeUrl());
	}

	@Override
	public void stop() {
		resource.stop();
	}

	private String getNodeUrl() {
		return String.format("http://localhost:%s", resource.getMappedPort(PORT));
	}

}
```

The **QuarkusTestResourceLifecycleManager** interface integrates this test resource with the Quarkus test lifecycle, for example, by injecting properties.

Finally, let's add our integration tests:

```java
@QuarkusTest
@QuarkusTestResource(GanacheTestResource.class)
public class OwnerResourceTest {

	private static final String OWNER_PATH = "/lottery/%s";

	@Inject
	Web3j web3j;

	private String owner;
	private Iterator<String> availableAccounts;
	private Response response;

	@BeforeEach
	public void setup() throws IOException {
		RestAssured.defaultParser = Parser.JSON;
		List<String> accounts = web3j.ethAccounts().send().getAccounts();
		owner = accounts.get(0);
		List<String> players = new ArrayList<>(accounts.size() - 1);
		for (int index = 1; index < accounts.size(); index++) {
			players.add(accounts.get(index));
		}

		availableAccounts = players.iterator();
	}

	@Test
	public void testDeploy() {
		whenDeployLottery();
		thenReturnsOk();
	}

	@Test
	public void testNoPlayers() {
		givenLottery();
		whenGetPlayers();
		thenPlayersIsEmpty();
	}

	@Test
	public void testJoinPlayers() {
		givenLottery();
		String newPlayer = whenJoinNewPlayer(2.0);
		whenGetPlayers();
		thenPlayerIsFound(newPlayer);
	}

	@Test
	public void testBalance() {
		givenLottery();
		givenPlayerInLotteryWithEther(2.0);
		whenGetBalance();
		thenBalanceIs(2.0);
	}

	@Test
	public void testPickWinner() {
		givenLottery();
		String player = givenPlayerInLotteryWithEther(2.0);
		whenPickWinner();
		thenWinnerIs(player);
	}

	// given, when, then methods

}
```

> We intentionally omitted the given/when/then methods. See [my GitHub repository](https://github.com/Sgitario/lottery-web3j-quarkus) for the complete example.

## Demonstration

Let's try the Lottery application. First, start an Ethereum network:

``` bash
docker run --name ganache -p 8545:8545 trufflesuite/ganache-cli:v6.10.0-beta.2 --accounts 2
```

The output should look like this:

``` plain
Available Accounts
==================
(0) 0x1d8ABF1CC1CB2c38F97489805BBD8Ad577B6aD1b (100 ETH)
(1) 0xC51dA14cFb59a91413EaDf08B6f1F8157032e2ad (100 ETH)
...

Listening on 0.0.0.0:8545
```

This is the owner account we're going to use **0x1d8ABF1CC1CB2c38F97489805BBD8Ad577B6aD1b** and the player account **0xC51dA14cFb59a91413EaDf08B6f1F8157032e2ad**.

Now launch the application in development mode:

``` bash
mvn -Dquarkus.web3j.url=http://localhost:8545 compile quarkus:dev
```

Alternatively, we can build the application in native mode:

``` bash
mvn clean package -Pnative
./target/lottery-web3j-app/target/lottery-web3j-app-1.0-SNAPSHOT-runner
```

The output should look like this:

``` plain
Listening for transport dt_socket at address: 5005
__  ____  __  _____   ___  __ ____  ______ 
 --/ __ \/ / / / _ | / _ \/ //_/ / / / __/ 
 -/ /_/ / /_/ / __ |/ , _/ ,< / /_/ /\ \   
--\___\_\____/_/ |_/_/|_/_/|_|\____/___/   
2020-07-10 13:02:48,641 INFO  [io.quarkus] (Quarkus Main Thread) lottery-web3j-app 1.0-SNAPSHOT on JVM (powered by Quarkus 1.6.0.Final) started in 0.994s. Listening on: http://0.0.0.0:8080
2020-07-10 13:02:48,644 INFO  [io.quarkus] (Quarkus Main Thread) Profile dev activated. Live Coding activated.
2020-07-10 13:02:48,644 INFO  [io.quarkus] (Quarkus Main Thread) Installed features: [cdi, resteasy, resteasy-jsonb, smallrye-openapi, swagger-ui, web3j-client]
```

> We can open `http://localhost:8080/swagger-ui` to try the REST API.

- Deploy a Lottery contract.

``` bash
curl -X POST "http://localhost:8080/lottery/0x1d8ABF1CC1CB2c38F97489805BBD8Ad577B6aD1b" -H "accept: application/json" -d ""
```

- Get the balance.

``` bash
curl -X GET "http://localhost:8080/lottery/0x1d8ABF1CC1CB2c38F97489805BBD8Ad577B6aD1b/balance" -H "Content-Type: application/json"
```

- Get the players.

``` bash
curl -X GET "http://localhost:8080/lottery/0x1d8ABF1CC1CB2c38F97489805BBD8Ad577B6aD1b/players" -H "Content-Type: application/json"
```

- Join the lottery.

``` bash
curl -X POST "http://localhost:8080/lottery/0x1d8ABF1CC1CB2c38F97489805BBD8Ad577B6aD1b/players/0xC51dA14cFb59a91413EaDf08B6f1F8157032e2ad" -H "Content-Type: application/json" -d "{\"ethers\":2}"
```

- Pick a winner and check the balance.

``` bash
curl -X POST "http://localhost:8080/lottery/0x1d8ABF1CC1CB2c38F97489805BBD8Ad577B6aD1b/finish" -H "accept: application/json" -d ""
```

## Conclusion

I hope you enjoyed this post as much as I did!

The source code for this example is available [here](https://github.com/Sgitario/lottery-web3j-quarkus).
