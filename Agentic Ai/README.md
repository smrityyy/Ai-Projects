# Agentic AI — IT Incident Resolution Assistant

<div align="center">

**Turn incident descriptions into evidence-aware troubleshooting guidance.**

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-RAG-1C3C3C)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Store-5C2D91)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT-412991?logo=openai&logoColor=white)

</div>

## Overview

**Agentic AI** is a retrieval-augmented IT support assistant that combines:

- A local vector index of historical ServiceNow-style incidents
- Semantic retrieval with `sentence-transformers/all-MiniLM-L6-v2`
- Context-aware analysis from OpenAI's `gpt-4o-mini`
- A simple Streamlit interface for interactive troubleshooting
- A CLI for terminal-based incident analysis

The assistant identifies likely causes, investigation areas, and practical next steps while citing relevant historical incidents and preserving uncertainty around unconfirmed root causes.

> This tool provides decision support. It does not replace approved incident response, change-management, or production monitoring procedures.

## What It Does

1. Accepts a category, severity, and incident description.
2. Searches ChromaDB for the three most relevant historical incidents.
3. Supplies the retrieved resolutions and ticket metadata as context.
4. Sends the incident and evidence to `gpt-4o-mini`.
5. Returns structured, practical troubleshooting guidance.

### Example Inputs

```text
Category: Network
Severity: High
Description: All users in the East region cannot reach the payment API.
The API is reachable from the on-call machine, but web requests return timeout errors.
```

```text
Category: Software
Severity: Critical
Description: Production checkout requests begin returning HTTP 500 errors after the latest deployment.
Application logs contain database connection pool exhaustion errors.
```

## Architecture

```mermaid
flowchart LR
    U[Incident description] --> UI[Streamlit UI / CLI]
    UI --> R[Semantic retriever]
    R --> E[Hugging Face embeddings]
    E --> C[(ChromaDB)]
    C --> K[Top 3 incidents]
    K --> P[LangChain prompt]
    U --> P
    P --> L[OpenAI GPT-4o-mini]
    L --> A[IT troubleshooting guidance]
```

## Tech Stack

| Component | Technology |
|---|---|
| UI | Streamlit |
| RAG orchestration | LangChain |
| Language model | OpenAI `gpt-4o-mini` |
| Embeddings | Sentence Transformers — `all-MiniLM-L6-v2` |
| Vector database | ChromaDB |
| Dataset | Hugging Face Datasets |
| Package/runtime | Python 3.13, `uv` |
| Deployment | Docker |

## Project Structure

```text
Agentic Ai/
├── src/agentic_ai/
│   ├── app.py          # Streamlit web interface
│   ├── main.py         # RAG chain and CLI entry point
│   ├── retriever.py    # Semantic incident retrieval
│   ├── vector_store.py # Builds the ChromaDB vector index
│   ├── data_loader.py  # Loads incidents from Hugging Face
│   └── chroma_db/      # Persisted vector database
├── Dockerfile          # Containerized Streamlit deployment
├── requirements.txt    # Runtime dependencies
├── pyproject.toml      # Project metadata and uv dependencies
└── uv.lock             # Reproducible dependency lock
```

## Quick Start

### Prerequisites

- Python 3.13
- An OpenAI API key
- Internet access for first-time model and dataset downloads

### 1. Clone and enter the project

```powershell
git clone <repository-url>
cd "Ai Projects\Agentic Ai"
```

### 2. Create an environment and install dependencies

Using `uv`:

```powershell
uv sync
```

Using Python's standard virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .
```

### 3. Configure OpenAI

Create `src\agentic_ai\.env`:

```dotenv
OPENAI_API_KEY=your-openai-api-key
```

The application loads this file automatically. You can also set the environment variable in PowerShell:

```powershell
$env:OPENAI_API_KEY="your-openai-api-key"
```

> Never commit API keys or `.env` files.

## Run the Application

### Streamlit UI

Using `uv`:

```powershell
uv run streamlit run src/agentic_ai/app.py
```

Using a virtual environment:

```powershell
streamlit run src/agentic_ai/app.py
```

Open the local URL shown in the terminal, typically `http://localhost:8501`.

### Interactive CLI

```powershell
uv run python -m agentic_ai.main
```

Or:

```powershell
python -m agentic_ai.main
```

## Build the Knowledge Base

A ChromaDB index is included in `src/agentic_ai/chroma_db`. To rebuild it from the source dataset:

```powershell
uv run python -m agentic_ai.vector_store
```

This downloads the Hugging Face dataset and regenerates the local incident embeddings. The Hugging Face dataset used by the project is:

```text
6StringNinja/synthetic-servicenow-incidents
```

To verify retrieval independently:

```powershell
uv run python -m agentic_ai.retriever
```

## Docker

Build the image:

```powershell
docker build -t agentic-ai .
```

Run it with an API key:

```powershell
docker run --rm -p 8501:8501 -e OPENAI_API_KEY="your-openai-api-key" agentic-ai
```

The Docker image uses CPU-only PyTorch and downloads the embedding model during the build.

## Programmatic Usage

```python
from agentic_ai.main import analyze_incident

incident = """
Category: Software
Severity: High
Description: The billing API intermittently returns HTTP 500 errors.
The application logs show connection timeouts to the primary database.
"""

analysis = analyze_incident(incident)
print(analysis)
```

`analyze_incident` returns a text response and may raise `ValueError` when `OPENAI_API_KEY` is not configured.

## Retrieved Context

Each knowledge-base record contributes:

- Incident description
- Documented resolution
- Category
- Assignment group
- Urgency
- Impact

The model is instructed not to present a historical resolution as guaranteed to fix the current incident and to avoid confirming a root cause without evidence.

## Troubleshooting

### `OPENAI_API_KEY` is missing

Set the key in `src\agentic_ai\.env` or as a shell environment variable, then restart Streamlit.

### The embedding model cannot download

Confirm internet access and proxy/firewall settings. Sentence Transformers caches the model locally after the first successful download.

### ChromaDB returns no useful matches

Rebuild the vector store:

```powershell
uv run python -m agentic_ai.vector_store
```

### Streamlit cannot import `agentic_ai`

Install the project in editable mode:

```powershell
uv sync
# or
pip install -e .
```

## Contributing

Contributions are welcome. Useful improvements include:

- Filtering and reranking retrieved incidents
- Conversation history across follow-up questions
- Source citation links in the UI
- Safer handling and redaction of sensitive incident details
- Automated tests for retrieval, prompting, and response parsing
- Support for additional model providers

## License

No license is currently specified in this repository. Add a `LICENSE` file before using or distributing the project publicly.