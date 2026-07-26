# Frequently Asked Questions (FAQ)

## General Questions

### Q: What programming languages does DocuMind support for document ingestion?
A: DocuMind currently supports PDF (.pdf), plain text (.txt), and Markdown (.md) files. The system extracts text content from these formats and processes them into searchable chunks.

### Q: How large can uploaded documents be?
A: The maximum file size for a single upload is 20 MB. For larger documents, consider splitting them into smaller files before uploading.

### Q: Can I upload multiple documents at once?
A: Currently, documents must be uploaded one at a time through the upload interface. Each document is processed independently and added to the shared knowledge base.

## Technical Questions

### Q: What embedding model does DocuMind use?
A: DocuMind uses the `all-MiniLM-L6-v2` model from the sentence-transformers library. This model produces 384-dimensional embeddings and runs locally on CPU, requiring no external API calls for embedding generation.

### Q: How does the similarity search work?
A: DocuMind uses FAISS (Facebook AI Similarity Search) with an IndexFlatIP (Inner Product) index. Since embeddings are L2-normalized, inner product search is equivalent to cosine similarity. The system retrieves the top-k most similar chunks to the user's query.

### Q: What happens when the knowledge base doesn't have the answer?
A: When the similarity scores of retrieved chunks fall below the configured threshold (default: 0.35), DocuMind returns a fallback message stating that the information is not available in the knowledge base. This prevents hallucination and ensures users are not misled by fabricated answers.

### Q: Which LLM is used for generating answers?
A: DocuMind uses the Groq API with the Llama 3.1 8B Instant model for answer generation. The model receives the user's question along with retrieved context chunks and is instructed to answer only from the provided context.

## Troubleshooting

### Q: Why is my document stuck in "processing" status?
A: This can happen if the document contains no extractable text (e.g., scanned images without OCR), or if there was an error during processing. Check the document's error message field for details. Try re-uploading the document.

### Q: Why am I getting "fallback" answers for questions that should be answerable?
A: This may indicate that the similarity threshold is too high, or the chunk size is too large for the specific content. You can adjust the SIMILARITY_THRESHOLD and CHUNK_SIZE settings in the backend .env file.

### Q: Can I delete documents from the knowledge base?
A: Yes, documents can be deleted through the Knowledge Base management panel. When a document is deleted, all its chunks are removed from the database and the FAISS index is rebuilt to exclude the deleted content.
