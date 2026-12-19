# Enterprise AI Knowledge Management System (KMS)

An intelligent, AI-powered Knowledge Management System designed to transform fragmented organisational information into a searchable knowledge base using Retrieval-Augmented Generation (RAG), Natural Language Processing (NLP), semantic search and locally hosted Large Language Models (LLMs).

## Technology Stack

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Ollama](https://img.shields.io/badge/Ollama-000000?style=for-the-badge)
![Notion](https://img.shields.io/badge/Notion-000000?style=for-the-badge&logo=notion&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

## Project Overview

Organisations frequently store information across multiple documents,
knowledge bases and digital platforms, making information retrieval
time-consuming and inefficient.

This project addresses that challenge by combining automated data
processing, semantic retrieval and generative AI to enable users
to access relevant organisational knowledge through natural-language
questions.

The system is designed to generate context-aware responses supported
by retrieved source information, improving knowledge accessibility
and supporting informed decision-making.

## Project Objectives

- Centralise fragmented organisational knowledge.
- Automate document ingestion and preprocessing.
- Enable intelligent semantic information retrieval.
- Generate context-aware, source-grounded responses.
- Reduce manual document searching.
- Support knowledge-driven business decision-making.
- Demonstrate locally hosted generative AI capabilities.

## Key Features

### Data Engineering and Processing

- Notion API integration for document extraction.
- Document cleaning and preprocessing.
- Text chunking and metadata processing.
- Vector embedding generation.
- Creation of a structured, searchable knowledge base.

### Artificial Intelligence and NLP

- Retrieval-Augmented Generation (RAG).
- Transformer-based semantic embeddings.
- Cosine similarity-based information retrieval.
- Cross-encoder reranking for document relevance.
- Context-aware response generation.
- Source-grounded question answering.
- Local LLM inference using Llama 3.2 and Ollama.

### Application Development

- FastAPI backend and REST API integration.
- React-based user interface.
- Session and category-based filtering.
- Conversation history management.
- JWT-based authentication configuration.
- Modular application architecture.

## System Architecture

```mermaid
flowchart TD
    A[Knowledge Sources / Notion API] --> B[Document Ingestion]
    B --> C[Data Cleaning and Preprocessing]
    C --> D[Text Chunking]
    D --> E[Sentence Transformer Embeddings]
    E --> F[Searchable Knowledge Base]

    G[React User Interface] --> H[FastAPI Backend]
    H --> I[Semantic Search]
    F --> I
    I --> J[Cross-Encoder Reranking]
    J --> K[Relevant Context]
    K --> L[Llama 3.2 via Ollama]
    L --> M[Generated Answer with Source References]
    M --> G
```

## Technical Implementation

| Component | Technology |
|---|---|
| Programming Language | Python, JavaScript |
| Backend Framework | FastAPI |
| Frontend Framework | React |
| Large Language Model | Llama 3.2 3B |
| Local LLM Runtime | Ollama |
| Embedding Model | all-MiniLM-L6-v2 |
| Reranking Model | cross-encoder/ms-marco-MiniLM-L-6-v2 |
| Retrieval Method | Semantic Search and Cosine Similarity |
| AI Architecture | Retrieval-Augmented Generation |
| Data Integration | Notion API |
| Authentication | JWT |
| Database | SQLite |
| Configuration | Pydantic Settings |
| Version Control | Git and GitHub |

## Data Processing and Retrieval Workflow

1. Extract documents from the knowledge source.
2. Clean and standardise the extracted information.
3. Divide documents into smaller text chunks.
4. Generate semantic vector embeddings.
5. Store embeddings alongside document metadata.
6. Retrieve relevant chunks based on the user's question.
7. Rerank retrieved content using a cross-encoder model.
8. Provide relevant context to the local language model.
9. Generate a response supported by source references.

## Repository Structure

```text
AI-Knowledge-Management-System/
|
|-- apps/             # Frontend and backend applications
|-- connectors/       # External data source integrations
|-- core/             # Shared configuration and core logic
|-- docs/             # Project documentation
|-- intelligence/     # AI and intelligent retrieval components
|-- observability/    # Logging and monitoring components
|-- pipeline/         # Data ingestion and processing
|-- screenshots/      # Application screenshots
|-- scripts/          # Supporting automation scripts
|-- storage/          # Data storage and database components
|-- tests/            # Testing components
|-- workers/          # Background processing structure
|-- workflows/        # Workflow structure
|-- requirements.txt  # Python dependencies
|-- .gitignore        # Version control exclusions
|-- README.md         # Project documentation
```

## My Contributions

This project was developed during my AI and Data Analyst internship
at Risidio, contributing to the Lunim Knowledge Management System.

My contributions included:

- Developing data ingestion and preprocessing workflows to transform
  organisational documents into searchable knowledge resources.

- Implementing semantic retrieval using Sentence Transformers,
  vector embeddings and similarity-based search.

- Contributing to a Retrieval-Augmented Generation pipeline that
  combines retrieved document context with AI-generated responses.

- Developing FastAPI backend functionality and React interface
  components to support natural-language information retrieval.

- Implementing session and category-based filtering, conversation
  functionality and source-grounded question answering.

- Translating business requirements into practical AI and data
  processing solutions.

## Business Value

The system is designed to support:

- Faster access to relevant organisational information.
- Reduced manual document searching.
- Improved knowledge accessibility.
- More efficient information discovery.
- Evidence-informed business decisions.
- Improved traceability through source references.

## Local Setup and Demonstration

The application uses Python, Node.js, Ollama and a locally configured
knowledge base.

Python dependencies are listed in `requirements.txt`, while frontend
dependencies are managed through `apps/web/package.json`.

The current portfolio repository excludes original organisational
datasets, API credentials and local databases.

A synthetic demonstration dataset and verified end-to-end installation
instructions will be added to support independent testing.

Before running the application, configure the required environment
variables and use a secure JWT signing secret.

## Data Privacy and Security

This portfolio repository excludes:

- Original organisational datasets.
- Private Notion documents.
- API keys and authentication credentials.
- Generated embeddings containing organisational content.
- Local databases and conversation history.
- Environment configuration files containing secrets.

The project is presented for professional portfolio and technical
demonstration purposes.

## Future Enhancements

- Introduce synthetic demonstration datasets.
- Evaluate retrieval accuracy and response quality.
- Implement automated RAG evaluation metrics.
- Improve document ingestion scalability.
- Expand automated testing.
- Improve authentication configuration and access controls.
- Complete containerised deployment configuration.

## Skills Demonstrated

- Python Programming
- Data Engineering
- Data Extraction and Transformation
- Natural Language Processing
- Generative AI
- Retrieval-Augmented Generation
- Semantic Search
- Transformer Models
- Large Language Models
- REST API Development
- Full-Stack Application Development
- Business Requirements Analysis
- Database Management
- Git and Version Control

## Author

**Sanduni Nimesha Gunasekara**

MSc Big Data Analytics (Distinction)

Data Analytics | Applied AI | Machine Learning | NLP

GitHub: [Nimesha27](https://github.com/Nimesha27)

Developed as part of an AI and Data Analyst internship at Risidio,
contributing to the Lunim Knowledge Management System.
