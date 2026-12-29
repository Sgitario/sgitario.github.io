---
layout: post
title: How to develop a RAG application with Podman AI Lab
date: 2025-09-28
tags: [ AI, Podman ]
---

This post introduces Large Language Models (LLMs), their Transformer architecture, limitations such as hallucinations, and customization techniques such as fine-tuning and RAG. It also provides a practical guide to building a Retrieval-Augmented Generation (RAG) application with Podman Desktop and Podman AI Lab.

# Introduction to Large Language Models (LLMs)

A Large Language Model (LLM) is an AI program designed to recognize and generate human-like text, among other tasks. LLMs are called "large" because they are trained on massive datasets, often containing vast amounts of text collected from the internet.

LLMs are part of the broader fields of machine learning (ML) and deep learning (DL). Machine learning develops statistical algorithms that learn from data and generalize to unseen data without explicit programming. Deep learning is a branch of ML that uses multi-layer neural networks.

Because LLMs create new content, they are a form of Generative Artificial Intelligence (GenAI). GenAI uses deep neural networks to produce content such as text, images, audio, and synthetic media.

## LLM Architecture Fundamentals
Modern LLMs are based on the Transformer architecture, a deep neural network used to process and generate text. The original Transformer has two main components:

- **Encoder:** Processes the input text into numerical representations.
- **Decoder:** Generates translated or other output text sequentially.

Before processing, raw text must be converted into a format a neural network can understand. This involves two key steps:
- **Word embeddings:** Convert words into dense, continuous-valued vectors that neural networks can process.
- **Tokenization:** Breaks text into individual units, or "tokens." Techniques such as Byte Pair Encoding (BPE) efficiently manage a large vocabulary by merging frequent character pairs until a target vocabulary size is reached.

A critical limitation is the context length, which refers to the maximum number of tokens the model can process in a single input.

## Limitations of LLMs
Despite their power, LLMs have notable drawbacks:
- Reliability: The output quality is dependent on the quality of the ingested training data.
- Hallucination: LLMs can generate fake or inaccurate information when they lack accurate answers.
- Vulnerability: LLM-based applications are susceptible to bugs and malicious inputs, potentially leading to dangerous or unethical responses.
- Data Privacy: Users risk exposing confidential data, as LLMs may use inputs to train their models and are not designed as secure data vaults.

## Advanced Techniques for Customizing LLMs
Customization is key to turning a generic LLM into a powerful, specialized tool. The most advanced techniques include:

| Technique | Description |
| -------- | ------- |
| Fine-Tuning | Adapting a general-purpose model to a specific task or dataset by making small adjustments to its parameters. |
| Retrieval-Augmented Generation (RAG) | Adds external, up-to-date context (for example, from a database) to create domain-specific applications and address gaps in a model's training data. |
| Prompt Engineering | Crafts effective prompts to guide the LLM toward a desired output. |
| Prompt Tuning | Uses optimization techniques to find effective prompt parameters for a given task. |
| Parameter-Efficient Fine-Tuning (PEFT) | Techniques that efficiently fine-tune large models by modifying only a small subset of the model's parameters, reducing computational costs. |
| Quantization | Reducing the computational and memory requirements of an LLM by converting its weights from high-precision (e.g., 32-bit floating point) to lower-precision formats (e.g., 8-bit integers). |
| Reinforcement Learning with Human Feedback (RLHF) | Fine-tunes a pre-trained model using human feedback (such as ratings or rankings) to train a reward model that guides the LLM toward human preferences. |

# Introduction to Generative AI
Generative AI (GenAI) models learn patterns from training data and use them to create new content.

## Generative Models and Architectures

| Model/Architecture | Function | Example |
| -------- | ------- | ------- |
| LLM | Understands, generates, and manipulates human language. | GPT-3, BERT |
| Generative Adversarial Network (GAN) | Creates data using two competing neural networks: a generator and a discriminator. | Image generation |
| Convolutional Neural Network (CNN) | Recognizes patterns in data, such as objects in images. | Image recognition |
| Variational Autoencoder (VAE) | Generates content, detects anomalies, and removes noise; useful for signal analysis and medical imaging. | Medical imaging analysis |
| Diffusion Model | Generates content by progressively denoising data. | Stable Diffusion, DALL-E 2 |
| Autoregressive Model (AR) | Uses previous values to predict the next value; commonly used for time-series analysis. | Stock market forecasting |

## Key Tools and Frameworks
**TensorFlow:** An open-source deep learning framework from Google, known for its broad ecosystem, pre-trained models (TensorFlow Hub), and integration with the Keras API.

**PyTorch:** An open-source deep learning framework from Facebook's AI Research lab, favored by researchers for its flexibility and dynamic computational graph.

**GPT-3:** OpenAI's model with 175 billion parameters, known for its human-like text generation.

**BERT:** Google's NLP model that advanced tasks such as text classification and question answering.

# A Practical Guide to Building a RAG Application

Here's a step-by-step guide to building a RAG application with Podman Desktop and Podman AI Lab.

### Step 1: Understand the Goal
The goal is to build a context-aware AI application that uses current information instead of relying only on its original training data. This is important for enterprise or specialized applications where facts change frequently.

### Step 2: Set Up the Architecture
RAG requires three connected components:

**LLM (model service):** The model that generates text. It runs on an inference server (often in a container) and receives prompts to answer.

**Knowledge base (vector database):** Stores custom, private, or current data, such as company documents, news articles, or financial reports. The data is converted into numerical vectors and stored in a specialized database such as ChromaDB. This enables semantic search, so the system can quickly find documents relevant to the user's question.

**Interface (AI application frontend):** The part users interact with. Tools such as Streamlit can quickly create a simple web application where users enter questions.

### Step 3: Connect and Run the RAG Flow
The tutorial uses Podman AI Lab's pre-packaged RAG recipe to deploy these three components as connected containers.

1. **Ask:** A user enters a question in the Streamlit frontend.

2. **Retrieve:** The application sends the question to ChromaDB, which finds relevant text snippets from the custom data based on the question's meaning.

3. **Augment:** The retrieved snippets are added to the original question to create a context-rich prompt.

4. **Generate:** The augmented prompt is sent to the model service (LLM), which uses the context to generate a relevant, up-to-date answer.

This process uses containerization through Podman Desktop to deploy the AI workflow while keeping control of the model and data.

## Tools

- **Podman Desktop:** Develop, run, and manage containers locally, simplifying the setup of AI components.

- **Podman AI Lab:** Provides pre-packaged recipes for common AI use cases and simplifies infrastructure deployment.

- **Model service (inference server):** Hosts the LLM that generates text.

- **Vector database (ChromaDB):** Stores embeddings of custom data and enables fast semantic search for relevant context.

- **AI application frontend (Streamlit):** A Python library for quickly building a user-friendly interface to the RAG application.

## Recipe

To try this example, install the **RAG Chatbot** recipe from Podman AI Lab and follow its instructions.

Enjoy!











