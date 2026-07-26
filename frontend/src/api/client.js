/**
 * client.js — Axios instance + API endpoint helpers
 *
 * All backend communication goes through this module.
 * Vue components must never call axios directly (Rules.md).
 */

import axios from 'axios'

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 60000, // 60s timeout for model loading/embeddings
})

/**
 * Health check — verify backend connectivity.
 * @returns {Promise<{status: string}>}
 */
export async function checkHealth() {
  const { data } = await apiClient.get('/health')
  return data
}

/**
 * Ingest / upload a document to the knowledge base.
 * @param {File} file - The file to upload.
 * @returns {Promise<object>} Document details.
 */
export async function ingestDocument(file) {
  const formData = new FormData()
  formData.append('file', file)
  const { data } = await apiClient.post('/ingest', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
  return data
}

/**
 * Query the knowledge base with a question.
 * @param {string} question - User question.
 * @param {string} sessionId - Chat session identifier.
 * @returns {Promise<object>} Answer, sources, and grounding status.
 */
export async function queryKnowledgeBase(question, sessionId) {
  const { data } = await apiClient.post('/query', {
    question,
    session_id: sessionId,
  })
  return data
}

/**
 * Retrieve the list of all uploaded documents.
 * @returns {Promise<{documents: Array, total: number}>}
 */
export async function listDocuments() {
  const { data } = await apiClient.get('/documents')
  return data
}

/**
 * Delete a document from the knowledge base and rebuild the index.
 * @param {number} documentId - ID of the document to delete.
 * @returns {Promise<{detail: string}>}
 */
export async function deleteDocument(documentId) {
  const { data } = await apiClient.delete(`/documents/${documentId}`)
  return data
}

/**
 * Get conversation history for a given session.
 * @param {string} sessionId - Chat session identifier.
 * @returns {Promise<{session_id: string, messages: Array}>}
 */
export async function getChatHistory(sessionId) {
  const { data } = await apiClient.get(`/chat/${sessionId}`)
  return data
}

export default apiClient
