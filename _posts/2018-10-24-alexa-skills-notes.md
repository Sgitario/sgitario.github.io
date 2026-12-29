---
layout: post
title: Alexa Skill for Notes
date: 2018-10-23
tags: [ Alexa ]
---

Let's build a simple Alexa skill for taking notes. Although the feature itself is simple, it exercises many of Alexa's capabilities.

Here's an example of a request Alexa can handle:

"Alexa, open restaurant finder for breakfast"

- *Alexa*: wakes up the Alexa device
- *Open*: the command (start, launch, begin, resume, ask, or tell)
- *Restaurant Finder*: the invocation name
- *For Breakfast*: the utterance

Slots:
``` plain
"I want a {pet} that's {size}, {energy} energy, for my {temperament}"
          -----        –-----  --------                -------------
           dog         tiny
                       small
                       medium
                       large
```

This post summarizes the tutorial in the [Amazon documentation](https://developer.amazon.com/es/docs/sdk/alexa-skills-kit-sdk-for-java.html).

# Create Amazon Accounts

- Use [Amazon Developer](https://developer.amazon.com/es/alexa) to register and deploy your skills.
- Use the [AWS Console](https://aws.amazon.com/) to deploy the backend as an AWS Lambda function.

# Create Alexa Skill

- Go to the [Alexa Developer Console](https://developer.amazon.com/alexa/console/ask) and click **Create Skill**.
- Enter a skill name and choose the **Custom** interaction model:

![Create a new Skill form]({{ site.url }}{{ site.baseurl }}/images/alexa-create-new-skill-1.png)

The name uniquely identifies your skill. The interaction model defines how your skill interacts with customers. Amazon provides built-in models for smart homes, video, and other use cases; here, we'll use **Custom**.

Choose the primary language for the skill. We can add more languages later.

- Click **Create Skill**.

Amazon provides a UI for configuring your skill, but the settings are stored in a JSON definition. You can view and edit this definition in the **JSON Editor** on the left side of the **Build** tab:

![JSON Editor]({{ site.url }}{{ site.baseurl }}/images/alexa-json-editor-1.png)

We'll edit the JSON definition directly.

## JSON Definition

By default, this is the definition:

```json
{
    "interactionModel": {
        "languageModel": {
            "invocationName": "",
            "intents": [
                {
                    "name": "AMAZON.FallbackIntent",
                    "slots": [],
                    "samples": []
                },
                {
                    "name": "AMAZON.CancelIntent",
                    "samples": []
                },
                {
                    "name": "AMAZON.HelpIntent",
                    "samples": []
                },
                {
                    "name": "AMAZON.StopIntent",
                    "samples": []
                },
                {
                    "name": "AMAZON.NavigateHomeIntent",
                    "samples": []
                }
            ],
            "types": []
        }
    }
}
```

The most important field is *invocationName*, the entry point for your skill. We'll use "abre mis notas." Intents represent the actions our skill can handle. For example:

``` plain
User: "Alexa, abre mis notas"
Alexa will start up our skill and we'll wait for the next action.
User: "Ayuda"
Alexa will detect "Ayuda" as a "HelpIntent" and we'll configure our skill to provide the options:
Alexa: "Puedes guardar una nota diciendo, 'La nota es: Trabaja duro'".
```

In addition to the existing intents, we'll add a custom intent for creating notes, another for listing them (`ListNotesIntent`), and intents for navigating through a user's notes:

```json
{
    "interactionModel": {
        "languageModel": {
            "invocationName": "mis notas",
            "intents": [
                {
                    "name": "AMAZON.CancelIntent",
                    "samples": []
                },
                {
                    "name": "AMAZON.HelpIntent",
                    "samples": []
                },
                {
                    "name": "AMAZON.StopIntent",
                    "samples": []
                },
                {
                    "name": "AMAZON.NavigateHomeIntent",
                    "samples": []
                },
                {
                    "name": "NewNoteIntent",
                    "slots": [
                        {
                            "name": "note",
                            "type": "AMAZON.SearchQuery"
                        }
                    ],
                    "samples": [
                        "pon {note}",
                        "escribe {note}",
                        "añade {note}"
                    ]
                },
                {
                    "name": "ListNotesIntent",
                    "slots": [],
                    "samples": [
                        "dime mis notas",
                        "lista"
                    ]
                },
                {
                    "name": "AMAZON.MoreIntent",
                    "samples": []
                },
                {
                    "name": "AMAZON.NextIntent",
                    "samples": []
                },
                {
                    "name": "AMAZON.PreviousIntent",
                    "samples": []
                }
            ],
            "types": []
        }
    }
}
```

Notice that we've declared sample utterances for invoking each intent.

We also declared a slot called `note`. It acts as a placeholder for the note we'll save.

- Finally, click **Save Model** and then **Build Model**:

![Click on Save and Build Model]({{ site.url }}{{ site.baseurl }}/images/alexa-json-editor-2.png)

# Create the Endpoint (AWS Lambda)

We'll build an AWS Lambda function in Java 8 and deploy it through the [AWS Console](https://aws.amazon.com/).

- Create the Maven project with the *pom.xml* file:

```xml
<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/maven-v4_0_0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <groupId>org.sgitario.alexa</groupId>
  <artifactId>notefacs</artifactId>
  <version>1.0</version>
  <packaging>jar</packaging>
  
  <properties>
    <maven.compiler.source>1.8</maven.compiler.source>
    <maven.compiler.target>1.8</maven.compiler.target>
  </properties>
 
  <dependencies>
    <dependency>
      <groupId>com.amazon.alexa</groupId>
      <artifactId>ask-sdk</artifactId>
      <version>2.5.5</version>
    </dependency>
  </dependencies>
  
</project>
```

## Request Handlers

The *RequestHandler* interface handles one or more conditions. We'll create a base request handler that uses predicates to match intents or request types.

It also builds responses using *input.getResponseBuilder()*. This utility can return speech, images, prompts, and more. For our purposes, we'll return text only.

Here's the completed base request handler:

```java
import com.amazon.ask.dispatcher.request.handler.HandlerInput;
import com.amazon.ask.dispatcher.request.handler.RequestHandler;
import com.amazon.ask.model.Response;

public abstract class BaseRequestHandler implements RequestHandler {

	protected abstract String handleInput(NotesHandlerInput input);

	protected abstract Predicate<HandlerInput> canHandle();

	@Override
	public boolean canHandle(HandlerInput input) {
		return input.matches(canHandle());
	}

	@Override
	public Optional<Response> handle(HandlerInput input) {
		String speechText = handleInput(new NotesHandlerInput(input));
		return input.getResponseBuilder().withSpeech(speechText)
				.withSimpleCard("Notes", speechText).withReprompt(speechText)
				.build();
	}

}
```

For more information about `ResponseBuilder` and `RequestHandler`, see the [Alexa Java SDK](https://github.com/alexa/alexa-skills-kit-sdk-for-java).

We wrap `HandlerInput` in a *NotesHandlerInput* class, which holds logic shared by intents, such as retrieving a user's notes and saving the current note position for pagination:

```java
public class NotesHandlerInput {

	public static final String LIST = "list";
	private static final String NOTE_POSITION = "noteCurrentPos";

	private final HandlerInput input;

	public NotesHandlerInput(HandlerInput input) {
		this.input = input;
	}

	public Optional<String> getSlot(String key) {
		String value = null;
		Request request = input.getRequestEnvelope().getRequest();
		if (request instanceof IntentRequest) {
			IntentRequest intentRequest = (IntentRequest) request;
			value = intentRequest.getIntent().getSlots().get(key).getValue();
		}

		return Optional.ofNullable(value);
	}

	@SuppressWarnings("unchecked")
	public List<String> getUserNotes() {
		Map<String, Object> userData = input.getAttributesManager()
				.getPersistentAttributes();
		return (List<String>) userData.computeIfAbsent(LIST,
				k -> new LinkedList<>());
	}

	public void addUserNote(String newNote) {
		getUserNotes().add(newNote);
		persistAttributes();
	}

	public void setNotePositionAt(int pos) {
		input.getAttributesManager().getSessionAttributes().put(NOTE_POSITION,
				pos);
	}

	public int getNotePosition() {
		Map<String, Object> sessionData = input.getAttributesManager()
				.getSessionAttributes();
		return Optional.ofNullable(sessionData.get(NOTE_POSITION))
				.map(v -> (Integer) v).orElse(-1);
	}

	private void persistAttributes() {
		input.getAttributesManager().savePersistentAttributes();
	}

}
```

- The *getSlot* method retrieves the intent's slots. We'll use it to get the new note.
- The *getNotePosition* and *setNotePositionAt* methods use session attributes, which last until the user session ends. We store the current note position there.
- The *getUserNotes* and *persistAttributes* methods read and write user data in the persistence layer. We'll use DynamoDB, which integrates well with the Alexa Skills SDK.

### Persistence: Setting Up DynamoDB

[DynamoDB](https://aws.amazon.com/es/dynamodb/) is an easy-to-use, high-performance NoSQL database from Amazon. Here's how to configure it for our skill:

- In the [AWS DynamoDB Console](https://eu-west-1.console.aws.amazon.com/dynamodb), click **Create table**.
- Name the table `usernotes`.
- Set `id` as the primary key; this is the user ID provided by Alexa.
- Click **Create table**.

![Create DynamoDB Table]({{ site.url }}{{ site.baseurl }}/images/alexa-dynamodb-1.png)

For more information about how the Alexa SDK integrates with DynamoDB, see [the adapter source code](https://github.com/alexa/alexa-skills-kit-sdk-for-java/blob/2.7.2/ask-sdk-dynamodb-persistence-adapter/src/com/amazon/ask/attributes/persistence/impl/DynamoDbPersistenceAdapter.java).

We're now ready to start working on our intents.

## Launch Request Intent

Besides intents, we can handle other input types, such as launch requests. The handler works like the other request handlers:

```java
public class LaunchRequestHandler extends BaseRequestHandler {

	@Override
	protected Predicate<HandlerInput> canHandle() {
		return requestType(LaunchRequest.class);
	}

	@Override
	protected String handleInput(NotesHandlerInput input) {
		return "Bienvenido a tu lista de notas";
	}

}
```

## Default Intents

As we said above, we'll support some default intents: Help, Stop and Cancel.

- Help Intent

```java
public class HelpIntentHandler extends BaseRequestHandler {

	@Override
	protected Predicate<HandlerInput> canHandle() {
		return intentName("AMAZON.HelpIntent");
	}

	@Override
	protected String handleInput(NotesHandlerInput input) {
		return "Puedo guardar tus notas. Prueba a decir, guarda, y seguidamente, esta nueva nota.";
	}

}
```

- Stop or Cancel Intents

```java
public class CancelandStopIntentHandler extends BaseRequestHandler {

	@Override
	protected Predicate<HandlerInput> canHandle() {
		return intentName("AMAZON.StopIntent")
				.or(intentName("AMAZON.CancelIntent"))
				.or(intentName("AMAZON.NoIntent"));
	}

	@Override
	protected String handleInput(NotesHandlerInput input) {
		return "Adiós";
	}
}
```

## Custom Intents

This is where we implement our business logic:

- Create New Notes

```java
public class NewNoteIntentHandler extends BaseRequestHandler {

	public static final String SLOT_NEW_NOTE = "note";

	@Override
	protected Predicate<HandlerInput> canHandle() {
		return intentName("NewNoteIntent");
	}

	@Override
	protected String handleInput(NotesHandlerInput input) {
		input.getSlot(SLOT_NEW_NOTE).ifPresent(input::addUserNote);
		return "Guardado";
	}

}
```

- List Your Notes

```java
public class ListNotesIntentHandler extends BaseRequestHandler {

	@Override
	protected Predicate<HandlerInput> canHandle() {
		return intentName("ListNotesIntent").or(intentName("AMAZON.NextIntent"))
				.or(intentName("AMAZON.MoreIntent"));
	}

	@Override
	protected String handleInput(NotesHandlerInput input) {
		List<String> list = input.getUserNotes();
		if (list.isEmpty()) {
			return "No tiene ninguna nota";
		}

		int currentPosition = input.getNotePosition() + 1;
		if (currentPosition >= list.size()) {
			return "No hay más notas";
		}

		input.setNotePositionAt(currentPosition);
		return list.get(currentPosition);
	}

}
```

Here, we combine our custom `ListNotesIntent` with the built-in `AMAZON.NextIntent` and `AMAZON.MoreIntent` intents.

- Previous Note

```java
public class PreviousIntentHandler extends BaseRequestHandler {

	@Override
	protected Predicate<HandlerInput> canHandle() {
		return intentName("AMAZON.PreviousIntent");
	}

	@Override
	protected String handleInput(NotesHandlerInput input) {
		List<String> list = input.getUserNotes();
		if (list.isEmpty()) {
			return "No tiene ninguna nota";
		}

		int currentPosition = input.getNotePosition();
		if (currentPosition < 0) {
			return "No hay ninguna nota anterior";
		}

		String previousNote = list.get(currentPosition);
		input.setNotePositionAt(--currentPosition);
		return previousNote;
	}

}
```

Here, we override the built-in `AMAZON.PreviousIntent`.

## Main Stream Handler

After adding all our handlers, we need to register them with *SkillStreamHandler*:

```java
public class NotesStreamHandler extends SkillStreamHandler {

	public NotesStreamHandler() {
		super(Skills
				.standard()
					.withTableName("usernotes")
					.withDynamoDbClient(AmazonDynamoDBClientBuilder.defaultClient())
					.addRequestHandlers(new LaunchRequestHandler(),
							new HelpIntentHandler(),
							new CancelandStopIntentHandler(),
                            new NewNoteIntentHandler(),
							new ListNotesIntentHandler(),
							new PreviousIntentHandler())
				.build());
	}

}
```

This class is the entry point for AWS Lambda. Now let's build and deploy the function.

## Build

To compile and package our Lambda application, run:

``` bash
mvn clean assembly:assembly -DdescriptorId=jar-with-dependencies package
```

This generates the *notefacs-1.0-jar-with-dependencies.jar* file.

## Deployment

- In the [AWS Lambda Console](https://eu-west-1.console.aws.amazon.com/lambda/home?region=eu-west-1#/functions), click **Create function**.

- Name the function, select Java 8, and assign a role with only the permissions the Lambda needs:

![Create Lambda Form]({{ site.url }}{{ site.baseurl }}/images/alexa-create-lambda-1.png)

- Click **Create function**.

- Add **Alexa Skills Kit** from the list on the right:

![Add Alexa Skills Kit]({{ site.url }}{{ site.baseurl }}/images/alexa-create-lambda-2.png)

- Then enter your Skill ID in the Alexa Skills Kit configuration:

![Add Skill ID]({{ site.url }}{{ site.baseurl }}/images/alexa-create-lambda-3.png)

**Find your Skill ID in [your Alexa developer account](https://developer.amazon.com/alexa/console/ask):**

![Find Skill ID]({{ site.url }}{{ site.baseurl }}/images/alexa-find-skill-id.png)

This ensures our Lambda function can be invoked only by our skill.

- Finally, upload your application JAR, set the handler to `org.sgitario.alexa.notes.NotesStreamHandler::handleRequest`, and click **Save**.

![Upload Lambda]({{ site.url }}{{ site.baseurl }}/images/alexa-create-lambda-4.png)

# Testing

Let's test our skill end to end with the backend.

- Go to the [Alexa Developer Console](https://developer.amazon.com/alexa/console/ask) and select your skill.
- Click **Endpoint** and enter your AWS Lambda details:

![Add endpoint]({{ site.url }}{{ site.baseurl }}/images/alexa-testing-endpoint.png)

**You can find the AWS Lambda ARN in the top-right corner of the Lambda form.**

- Go to the **Test** tab and enable testing for this skill:

![Skill Test Tab]({{ site.url }}{{ site.baseurl }}/images/alexa-test-page-1.png)

# Conclusion

We've been using Alexa Skills Kit SDK v2, which includes many improvements over v1. However, the SDK still has room for refactoring. I'll attend an Alexa workshop in Barcelona led by an Alexa developer who has said that the team is focusing more on the Node.js SDK.

I haven't covered [utterances, custom slot types](https://developer.amazon.com/es/docs/custom-skills/best-practices-for-sample-utterances-and-custom-slot-type-values.html), or other advanced Alexa features. I'll explore them in future posts.

See [my GitHub repository](https://github.com/Sgitario/skill-notes-java) for a complete example.
