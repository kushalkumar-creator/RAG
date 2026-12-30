# PDF RAG Assistant

A retrieval-augmented generation (RAG) project that lets you ask
questions about the contents of a PDF. It extracts text from the
document, splits it into smaller chunks, retrieves the most relevant
chunks from a Qdrant vector database, and uses Google Gemini to generate
an answer grounded in the retrieved context.

The project is built with **LangChain**, **Qdrant**, and the **Google
Gemini API**. It is a small, practical implementation of the core RAG
pipeline.

## How it works

The application has two main stages:

1.  **Document preparation** -- load the PDF, split its text into
    chunks, generate embeddings, and store those embeddings in Qdrant.
2.  **Question answering** -- embed the user's question, retrieve
    similar document chunks, and pass the retrieved context to Gemini to
    generate an answer.

## Architecture

The flowchart below shows the document-ingestion and question-answering
paths.

```mermaid
flowchart TD
    subgraph Ingestion["Document ingestion"]
        A["PDF data source"] --> B["Load PDF and split into chunks"]
        B --> C["Generate document embeddings"]
        C --> D[("Qdrant vector store")]
    end

    subgraph Retrieval["Question answering"]
        E["User question"] --> F["Generate question embedding"]
        F --> G["Similarity search"]
        D --> G
        G --> H["Relevant document chunks"]
        H --> I["Build context and prompt"]
        E --> I
        I --> J["Google Gemini 2.5 Flash"]
        J --> K["JSON response"]
        K --> L["Display answer"]
    end
```

## Tech stack

- **Python** -- application logic
- **LangChain Community** -- PDF loading with `PyPDFLoader`
- **LangChain Text Splitters** -- recursive text chunking
- **Google Gemini Embeddings** -- `models/gemini-embedding-001`
- **Qdrant** -- vector storage and similarity search
- **Gemini 2.5 Flash** -- answer generation
- **python-dotenv** -- environment variable loading

## Project structure

```text
.
├── rag1.py
├── example.pdf
├── .env
└── README.md
```

`example.pdf` is the document the application reads. Keep your own PDF
in the project directory and update the filename in the script if
needed.

## Prerequisites

- Python 3.10 or later
- A Google API key with access to the Gemini embedding and generation
  models
- A running Qdrant instance, available at `http://localhost:6333`

## Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd <your-repository-folder>
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install langchain-community langchain-text-splitters langchain-google-genai langchain-qdrant qdrant-client google-genai python-dotenv pypdf
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
GEMINI_API_KEY=your_gemini_api_key
```

The script uses `GOOGLE_API_KEY` for the embedding model and
`GEMINI_API_KEY` for Gemini answer generation. Do not commit your `.env`
file or expose your API keys.

### 5. Start Qdrant

For a local Qdrant instance using Docker:

```bash
docker run -p 6333:6333 -p 6334:6334 \
  -v "$(pwd)/qdrant_storage:/qdrant/storage" \
  qdrant/qdrant
```

On Windows PowerShell, you can run:

```powershell
docker run -p 6333:6333 -p 6334:6334 -v "${PWD}/qdrant_storage:/qdrant/storage" qdrant/qdrant
```

## Important: prepare the vector collection

The current script connects to an **existing** Qdrant collection named
`learning_langchain`. The code that creates the collection and uploads
the PDF chunks is currently commented out.

Before running the question-answering script for the first time, create
the collection and insert the document chunks. The relevant code in
`rag1.py` is:

```python
vector_store = QdrantVectorStore.from_documents(
    documents=split_docs,
    url="http://localhost:6333",
    collection_name="learning_langchain",
    embedding=embedder
)
```

Run this ingestion step once for the PDF. After the collection has been
populated, use `QdrantVectorStore.from_existing_collection(...)` in the
query application to connect to it. If you change the PDF, run ingestion
again so the vector store contains the updated document content.

## Run the application

Place your PDF in the project directory with the filename `example.pdf`,
then run:

```bash
python rag1.py
```

Enter a question when prompted. The application retrieves relevant
chunks, prints the retrieved text and page metadata, checks the
retrieved chunks for a small set of configured keywords, and asks Gemini
to generate a structured answer.

Type `bye` to exit the question loop.

## Current implementation

- Loads a PDF using `PyPDFLoader`.
- Splits extracted text into chunks of **1,000 characters** with **200
  characters** of overlap.
- Generates document and query embeddings using
  `models/gemini-embedding-001`.
- Retrieves relevant content using Qdrant similarity search.
- Sends the retrieved context and user question to `gemini-2.5-flash`.
- Requests a JSON response with a `content` field.
- Prints retrieved chunks with their page metadata for inspection.

## Notes

- The Qdrant collection name is currently `learning_langchain`.
- The Qdrant URL is currently set to `http://localhost:6333`.
- The PDF path is currently set to `example.pdf` relative to the
  Python script.
- The keyword check currently uses `Designs Act`, `2000`, `Design`,
  and `2001`. These are example terms in the current script; update
  them to match the document or remove the check if it is not needed.
- The answer is generated from the retrieved context. The quality of
  retrieval depends on the PDF text extraction, chunking, embeddings,
  and contents of the vector collection.

## Future improvements

- Add a separate ingestion command so the PDF does not need to be
  processed as part of every application run.
- Add source citations or page references to the generated answer.
- Make the number of retrieved chunks configurable.
- Add conversation history for follow-up questions.
- Improve error handling for missing PDFs, API failures, and
  unavailable Qdrant instances.
- Move model names, collection settings, and chunk parameters into
  configuration.

## License

Add a license before making the repository public. If you intend others
to reuse the project, the [MIT
License](https://choosealicense.com/licenses/mit/) is a common
permissive option.
