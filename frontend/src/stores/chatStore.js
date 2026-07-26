/**
 * chatStore.js — Pinia store for chat and knowledge base state
 *
 * Stub for Phase 0. Full implementation in Phase 6.
 * Manages: message list, document list, loading/error state,
 * selected source detail panel state.
 */

import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useChatStore = defineStore('chat', () => {
  /** @type {import('vue').Ref<Array<{role: string, content: string, sources?: Array}>>} */
  const messages = ref([])

  /** @type {import('vue').Ref<Array<{id: number, filename: string, status: string, num_chunks: number}>>} */
  const documents = ref([])

  /** @type {import('vue').Ref<boolean>} */
  const isLoading = ref(false)

  /** @type {import('vue').Ref<string|null>} */
  const error = ref(null)

  return {
    messages,
    documents,
    isLoading,
    error,
  }
})
