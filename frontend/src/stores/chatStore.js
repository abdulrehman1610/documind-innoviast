/**
 * chatStore.js — Pinia store for chat and knowledge base state
 *
 * Manages messages, document list, loading states, error boundaries,
 * and current session history.
 */

import { defineStore } from 'pinia'
import { ref } from 'vue'
import {
  checkHealth,
  ingestDocument,
  queryKnowledgeBase,
  listDocuments,
  deleteDocument,
  getChatHistory,
} from '../api/client'

export const useChatStore = defineStore('chat', () => {
  // State
  const messages = ref([])
  const documents = ref([])
  const sessionId = ref(`session_${Math.random().toString(36).substring(2, 11)}`)
  const isLoading = ref(false)
  const isUploading = ref(false)
  const error = ref(null)
  const isBackendConnected = ref(false)
  const selectedCitation = ref(null)
  const activeTab = ref('chat')

  // Initialize and load baseline data
  const init = async () => {
    try {
      error.value = null
      await checkHealth()
      isBackendConnected.value = true
      await Promise.all([fetchDocuments(), fetchHistory()])
    } catch (err) {
      isBackendConnected.value = false
      error.value = 'Failed to connect to the DocuMind backend.'
      console.error('Initialization error:', err)
    }
  }

  // Fetch document list
  const fetchDocuments = async () => {
    try {
      const data = await listDocuments()
      documents.value = data.documents || []
    } catch (err) {
      console.error('Error fetching documents:', err)
      error.value = 'Failed to fetch document list.'
    }
  }

  // Fetch session chat history
  const fetchHistory = async () => {
    try {
      const data = await getChatHistory(sessionId.value)
      messages.value = data.messages || []
    } catch (err) {
      console.error('Error fetching chat history:', err)
    }
  }

  // Send query question
  const sendMessage = async (text) => {
    if (!text || !text.trim()) return

    const trimmedText = text.trim()
    error.value = null
    isLoading.value = true

    // Add user message turn locally first for instant feedback
    messages.value.push({
      role: 'user',
      content: trimmedText,
      is_grounded: true,
      created_at: new Date().toISOString(),
    })

    try {
      const data = await queryKnowledgeBase(trimmedText, sessionId.value)

      // Add assistant response with citations
      messages.value.push({
        id: messages.value.length + 1,
        role: 'assistant',
        content: data.answer,
        sources: data.sources || [],
        is_grounded: data.grounded,
        created_at: new Date().toISOString(),
      })
    } catch (err) {
      console.error('Error sending message:', err)
      messages.value.push({
        role: 'assistant',
        content: 'I encountered an error communicating with the backend. Please verify your connection.',
        is_grounded: false,
        created_at: new Date().toISOString(),
      })
      error.value = 'Message transmission failed.'
    } finally {
      isLoading.value = false
    }
  }

  // Upload document
  const uploadFile = async (file) => {
    if (!file) return
    error.value = null
    isUploading.value = true

    // Add temporary document object for uploading state representation in UI
    const tempDocId = -Date.now()
    documents.value.unshift({
      id: tempDocId,
      filename: file.name,
      status: 'processing',
      num_chunks: 0,
      uploaded_at: new Date().toISOString(),
    })

    try {
      const data = await ingestDocument(file)
      // Replace the temp doc entry with the real metadata
      const idx = documents.value.findIndex(d => d.id === tempDocId)
      if (idx !== -1) {
        documents.value[idx] = data
      } else {
        documents.value.unshift(data)
      }
    } catch (err) {
      console.error('Error uploading file:', err)
      const idx = documents.value.findIndex(d => d.id === tempDocId)
      if (idx !== -1) {
        documents.value[idx].status = 'error'
        documents.value[idx].error_message = err.response?.data?.detail || 'Upload failed.'
      }
      error.value = err.response?.data?.detail || 'Failed to ingest document.'
    } finally {
      isUploading.value = false
    }
  }

  // Remove document
  const removeDocument = async (documentId) => {
    error.value = null
    try {
      await deleteDocument(documentId)
      documents.value = documents.value.filter(d => d.id !== documentId)
    } catch (err) {
      console.error('Error removing document:', err)
      error.value = err.response?.data?.detail || 'Failed to delete document.'
    }
  }

  // Switch / load a specific session history
  const loadSession = async (newSessionId) => {
    sessionId.value = newSessionId
    messages.value = []
    await fetchHistory()
  }

  // Reset current session chat
  const resetChat = () => {
    sessionId.value = `session_${Math.random().toString(36).substring(2, 11)}`
    messages.value = []
  }

  return {
    messages,
    documents,
    sessionId,
    isLoading,
    isUploading,
    error,
    isBackendConnected,
    selectedCitation,
    init,
    fetchDocuments,
    fetchHistory,
    sendMessage,
    uploadFile,
    removeDocument,
    loadSession,
    resetChat,
    activeTab,
  }
})
