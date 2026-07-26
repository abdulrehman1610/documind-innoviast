import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useChatStore } from './chatStore'

// Mock the API client modules
vi.mock('../api/client', () => {
  return {
    checkHealth: vi.fn(() => Promise.resolve({ status: 'ok' })),
    ingestDocument: vi.fn((file) => Promise.resolve({
      id: 1,
      filename: file.name,
      status: 'ready',
      num_chunks: 3,
      uploaded_at: new Date().toISOString(),
    })),
    queryKnowledgeBase: vi.fn((question, sessionId) => Promise.resolve({
      answer: 'This is a mock answer grounded in test guide.',
      sources: [
        {
          document_id: 1,
          filename: 'test_guide.md',
          chunk_index: 0,
          snippet: 'Grounded content matches this test.',
          page_number: 1,
          similarity_score: 0.85,
        }
      ],
      grounded: true,
      session_id: sessionId,
    })),
    listDocuments: vi.fn(() => Promise.resolve({
      documents: [
        { id: 1, filename: 'test_guide.md', status: 'ready', num_chunks: 3 }
      ],
      total: 1,
    })),
    deleteDocument: vi.fn(() => Promise.resolve({ detail: 'Deleted successfully' })),
    getChatHistory: vi.fn(() => Promise.resolve({ messages: [] })),
  }
})

describe('Pinia Chat Store', () => {
  beforeEach(() => {
    // Create and activate a fresh Pinia container for each test
    setActivePinia(createPinia())
  })

  it('initializes store state and fetches data successfully', async () => {
    const store = useChatStore()
    
    // Initial states
    expect(store.messages).toEqual([])
    expect(store.documents).toEqual([])
    expect(store.isBackendConnected).toBe(false)

    // Run init
    await store.init()

    expect(store.isBackendConnected).toBe(true)
    expect(store.documents.length).toBe(1)
    expect(store.documents[0].filename).toBe('test_guide.md')
    expect(store.error).toBeNull()
  })

  it('sends message and updates conversation log with answer and citation sources', async () => {
    const store = useChatStore()
    
    await store.sendMessage('How does DocuMind work?')

    // User message and assistant response must be populated
    expect(store.messages.length).toBe(2)
    expect(store.messages[0].role).toBe('user')
    expect(store.messages[0].content).toBe('How does DocuMind work?')
    
    expect(store.messages[1].role).toBe('assistant')
    expect(store.messages[1].content).toBe('This is a mock answer grounded in test guide.')
    expect(store.messages[1].is_grounded).toBe(true)
    expect(store.messages[1].sources.length).toBe(1)
    expect(store.messages[1].sources[0].filename).toBe('test_guide.md')
  })

  it('uploads document and prepends metadata correctly', async () => {
    const store = useChatStore()
    const fakeFile = new File(['text content'], 'new_doc.txt', { type: 'text/plain' })

    await store.uploadFile(fakeFile)

    expect(store.documents.length).toBe(1)
    expect(store.documents[0].filename).toBe('new_doc.txt')
    expect(store.documents[0].status).toBe('ready')
    expect(store.error).toBeNull()
  })

  it('deletes document and filters store document list', async () => {
    const store = useChatStore()
    
    // Seed store document list
    store.documents = [
      { id: 1, filename: 'test_guide.md', status: 'ready' },
      { id: 2, filename: 'test_policy.txt', status: 'ready' }
    ]

    await store.removeDocument(1)

    expect(store.documents.length).toBe(1)
    expect(store.documents[0].id).toBe(2)
    expect(store.error).toBeNull()
  })
})
