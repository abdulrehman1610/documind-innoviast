# DocuMind User Guide

## What is DocuMind?

DocuMind is a Retrieval-Augmented Generation (RAG) knowledge assistant that answers user questions strictly from a curated set of uploaded or predefined documents. It combines a FastAPI backend with a Vue 3 frontend chat interface, and enforces grounded, source-cited answers with an explicit fallback when the knowledge base doesn't contain the answer.

## How Does It Work?

DocuMind uses a multi-step pipeline to answer questions:

1. **Document Ingestion**: Users upload PDF, TXT, or Markdown documents through the web interface. Each document is processed, split into small text chunks, and converted into numerical embeddings using a local sentence-transformers model.

2. **Vector Storage**: The embeddings are stored in a FAISS (Facebook AI Similarity Search) index, which enables fast nearest-neighbor search across all document chunks.

3. **Question Answering**: When a user asks a question, DocuMind embeds the question using the same model, searches the FAISS index for the most relevant chunks, and uses a Groq-hosted LLM to generate a grounded answer based only on the retrieved context.

4. **Source Citations**: Every answer includes references to the specific document and chunk that the answer was drawn from, so users can verify the information.

5. **Fallback Behavior**: If no relevant content is found in the knowledge base (below the similarity threshold), DocuMind returns an honest "I don't know" message instead of fabricating an answer.

## Supported File Types

- **PDF** (.pdf) — Text is extracted page by page using PyMuPDF
- **Plain Text** (.txt) — Read directly
- **Markdown** (.md) — Read directly

Maximum file size: 20 MB per upload.

## Key Features

- Upload and manage documents in your knowledge base
- Ask natural language questions and get source-cited answers
- Automatic fallback for out-of-knowledge-base questions
- Session-based chat history
- Dark-themed, accessible user interface

## Technical Details

DocuMind uses the `all-MiniLM-L6-v2` model from sentence-transformers for generating 384-dimensional embeddings locally on CPU. The FAISS index uses `IndexFlatIP` (inner product) with L2-normalized vectors, which is equivalent to cosine similarity search.

The similarity threshold is configurable (default: 0.35). Chunks scoring below this threshold are not used for answer generation, and the system returns a fallback message instead.

## Getting Started

1. Upload one or more documents to the knowledge base
2. Wait for processing to complete (status changes from "processing" to "ready")
3. Ask a question in the chat interface
4. Review the answer and its source citations
5. Click on source citations to see the original text chunk
