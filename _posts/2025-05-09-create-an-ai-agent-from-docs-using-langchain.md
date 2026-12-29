---
layout: post
title: Creating your own AI agent/bot using a local folder as input
date: 2025-05-09
tags: [ AI, Java ]
---

This is my first post about artificial intelligence, although I've been exploring the topic a lot lately.
I want to build an AI agent that uses documents from a set of folders to answer questions grounded in those documents.
The idea came from collaborating with another team at my organization. When someone posted a message in the team's Slack channel, an automated bot responded with a proposed solution. I wanted to understand how that system worked and how it was built.

Let's start with a high-level introduction to AI services, inspired by modern Retrieval-Augmented Generation (RAG) architectures.

# Introduction to AI services

At a high level, AI services perform a few tasks:

- Embeddings
Embeddings convert text into vectors (lists of numbers) that capture its semantic meaning.
For example, "The capital of France is Paris." might be embedded as `[0.13, -0.22, ..., 0.08]` (typical dimensions include 384, 768, and 1,024).
This lets us compare texts by semantic rather than exact similarity, using metrics such as cosine similarity.
In this project, we'll split local files into smaller text chunks and send them to the AI service for embedding.

- LLM (large language model)
An LLM understands natural language and generates coherent responses.
Examples include GPT-3 and GPT-4 from OpenAI, LLaMA, Mistral, Phi, and others. Some models run locally, while others are available through hosted services such as Gemini and Claude.

To sum up:
1. A user asks a question.
2. The AI service uses embeddings to find the most relevant document segments and adds them as context.
3. The LLM receives the context and question, then generates a natural-language answer.

# Architecture

Let's enumerate the components that we'll need:

- **Input:**
  We'll use local files from several folders.

- **Embeddings service**: 
  Converts document text chunks into high-dimensional vectors (embeddings).
  We'll use `nomic-embed-text` through Ollama because it runs locally without dependencies on third-party services.

- **LLM (Large Language Model)**: 
  Runs locally using Ollama (for example, Llama 2).

- **Vector Store**
  Stores embeddings and text as JSON in `/app/vectorstore/store.json`, then loads the data into memory at startup.

- **LangChain4j**:
  This Java framework integrates with the embedding service and Ollama and provides clean interfaces for managing them.

- **UI**:
  Uses Vaadin to build the UI.

- **API**:
  Quarkus WebSocket service.

More specifically, I'll use the Quarkiverse LangChain4j extension, which makes these integrations easy to understand and use.

# Getting Started

Start by cloning the [GitHub repository](https://github.com/Sgitario/docbot). It's a Maven project that uses these extensions:
- `quarkus-websockets-next`: Connects the UI to LangChain4j.
- `quarkus-langchain4j-ollama`: Configures the Ollama model for LangChain4j.
- `langchain4j-embeddings-bge-small-en-q`: Embeds files using Hugging Face's [bge-small-en-v1.5](https://huggingface.co/RedHatAI/bge-small-en-v1.5-quant) model.
- `quarkus-langchain4j-pgvector`: Stores embeddings in PostgreSQL.
- Import Maps and Vaadin: Build the UI.

Thanks to the [Quarkus LangChain4j workshop](https://quarkus.io/quarkus-workshop-langchain4j).

First, pull the Ollama container image:
``` bash
docker pull ollama/ollama:latest
```

When the Quarkus service starts, it uses this image to interact with the Ollama model.

What does the AI service look like? Here's its implementation:

```java
@SessionScoped
@RegisterAiService
public interface CustomerSupportAgent {
    @SystemMessage("""
            Use a super informal language.
            """)
    Multi<String> chat(String userMessage);
}
```

That's all there is to it. The Quarkus LangChain4j extension generates the service, which uses LangChain4j and Ollama internally.
The `@SystemMessage` annotation lets us configure the AI bot's tone and general instructions.

Now let's configure the folder where we'll add the files:

``` properties
# use the bge-small-en-q embedding model:
quarkus.langchain4j.embedding-model.provider=dev.langchain4j.model.embedding.onnx.bgesmallenq.BgeSmallEnQuantizedEmbeddingModel
# size of the embeddings that will be stored:
quarkus.langchain4j.pgvector.dimension=384
```

## Ingestor

We've configured the Hugging Face embedding model, but which files should it ingest? We need another component:

```java
@ApplicationScoped
public class RagIngestion {

    /**
     * Ingests the documents from the given location into the embedding store.
     *
     * @param ev             the startup event to trigger the ingestion when the application starts
     * @param store          the embedding store the embedding store (PostGreSQL in our case)
     * @param embeddingModel the embedding model to use for the embedding (BGE-Small-EN-Quantized in our case)
     * @param documents      the location of the documents to ingest
     */
    public void ingest(@Observes StartupEvent ev,
                       EmbeddingStore store, EmbeddingModel embeddingModel,
                       @ConfigProperty(name = "rag.location") Path documents) {
        store.removeAll(); // cleanup the store to start fresh (just for demo purposes)
        List<Document> list = FileSystemDocumentLoader.loadDocumentsRecursively(documents);
        EmbeddingStoreIngestor ingestor = EmbeddingStoreIngestor.builder()
                .embeddingStore(store)
                .embeddingModel(embeddingModel)
                .documentSplitter(recursive(100, 25,
                        new HuggingFaceTokenizer()))
                .build();
        ingestor.ingest(list);
        Log.info("Documents ingested successfully");
    }
}
```

We can configure which documents to ingest with the `rag.location` property.

## Retrieval

Now that the embeddings are in our PostgreSQL vector store, we need a retriever to find the most relevant segments for a given query:

```java
public class RagRetriever {

    @Produces
    @ApplicationScoped
    public RetrievalAugmentor create(EmbeddingStore store, EmbeddingModel model) {
        var contentRetriever = EmbeddingStoreContentRetriever.builder()
                .embeddingModel(model)
                .embeddingStore(store)
                .maxResults(3)
                .build();

        return DefaultRetrievalAugmentor.builder()
                .contentRetriever(contentRetriever)
                .build();
    }
}
```

## Start application

Running `mvn quarkus:dev` pulls the Ollama model, starts PostgreSQL, and launches our service at `http://localhost:8080`, ready to answer questions.
We can also inspect the embedding store at `http://localhost:8080/q/dev-ui`.

# What's next

We can add other retrieval augmentors and even define a repository that lets the model query our database directly. For example:

```java
@SessionScoped
@RegisterAiService
public interface CustomerSupportAgent {

    @SystemMessage("""
            You are a customer support agent of a car rental company 'Miles of Smiles'.
            You are friendly, polite and concise.
            If the question is unrelated to car rental, you should politely redirect the customer to the right department.

            Today is {current_date}.
            """)
    @ToolBox(BookingRepository.class)
    String chat(String userMessage);
}
```

Here, `BookingRepository` is a regular Panache repository:

```java
@ApplicationScoped
public class BookingRepository implements PanacheRepository<Booking> {

    @Tool("List booking for a customer")
    @Transactional
    public List<Booking> listBookingsForCustomer(String customerName, String customerSurname) {
        var found = Customer.findByFirstAndLastName(customerName, customerSurname);

        return found
          .map(customer -> list("customer", customer))
          .orElseThrow(() -> new CustomerNotFoundException(customerName, customerSurname));
    }


    // ...
}
```

The `@ToolBox` and `@Tool` annotations expose these methods as tools the model can use.

# Conclusion

Thanks to the Quarkus community, especially the [Quarkus LangChain4j workshop](https://quarkus.io/quarkus-workshop-langchain4j) and [this article about building AI-ready applications with Quarkus](https://developers.redhat.com/articles/2025/04/07/how-build-ai-ready-applications-quarkus), for more information about how this works internally.
