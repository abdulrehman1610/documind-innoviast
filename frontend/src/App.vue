<script setup>
/**
 * App.vue — Ultra-Premium Modern Dark UI for DocuMind RAG Assistant
 *
 * Implements strict SVG sizing & robust flex/grid layouts:
 * - Direct width/height attributes & Tailwind sizing on all SVG icons to prevent distortion
 * - Obsidian (#0B0D11) & Charcoal (#13161C) dark theme
 * - Razor-thin borders (rgba(255,255,255,0.07))
 * - Functional Document Management (Upload, Status, Chunk Counts, Delete & Rebuild)
 * - Grounded chat assistant (Grounded vs Fallback badge, Clickable Source Pills)
 * - Monospaced Citation Inspector Modal
 */
import { ref, nextTick, watch, onMounted } from 'vue'
import { useChatStore } from './stores/chatStore'

const chatStore = useChatStore()
const questionText = ref('')
const fileInput = ref(null)
const chatContainer = ref(null)

onMounted(() => {
  chatStore.init()
})

const handleFileSelected = (e) => {
  const files = e.target.files
  if (files && files.length > 0) {
    chatStore.uploadFile(files[0])
    e.target.value = ''
  }
}

const triggerFileInput = () => {
  if (fileInput.value) fileInput.value.click()
}

const handleSendQuestion = async () => {
  if (!questionText.value.trim() || chatStore.isLoading) return
  const q = questionText.value
  questionText.value = ''
  await chatStore.sendMessage(q)
}

const sendQuickQuery = (text) => {
  questionText.value = text
  handleSendQuestion()
}

// Auto-scroll chat stream
watch(
  () => chatStore.messages.length,
  async () => {
    await nextTick()
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  }
)
</script>

<template>
  <div class="app-root">
    
    <!-- Top Header Bar -->
    <header class="app-header">
      <div class="header-brand">
        <div class="logo-mark">
          <svg class="w-4 h-4 text-amber-500 flex-shrink-0" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
          </svg>
        </div>
        <div class="brand-text">
          <h1 class="brand-name">DocuMind</h1>
          <span class="brand-tag">Grounded RAG Engine</span>
        </div>
      </div>

      <div class="header-actions">
        <!-- Live Connection Dot -->
        <div class="connection-status" :class="{ 'connected': chatStore.isBackendConnected }">
          <span class="status-dot"></span>
          <span class="status-text">{{ chatStore.isBackendConnected ? 'Backend Active' : 'Disconnected' }}</span>
        </div>

        <button @click="chatStore.resetChat" class="btn-secondary" title="Clear current session history">
          <svg class="w-3.5 h-3.5 flex-shrink-0" width="14" height="14" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M4 4v5h.582m15.356 2A8.001 8.001 0 1121.21 8H18.5" />
          </svg>
          <span>Reset Session</span>
        </button>
      </div>
    </header>

    <!-- Error Banner -->
    <div v-if="chatStore.error" class="error-toast">
      <span class="error-msg">{{ chatStore.error }}</span>
      <button @click="chatStore.error = null" class="close-toast">&times;</button>
    </div>

    <!-- Main Workspace Grid -->
    <main class="workspace-grid">
      
      <!-- Left Column: Knowledge Base Sidebar -->
      <aside class="sidebar-panel">
        <div class="panel-header">
          <h2 class="panel-title">Knowledge Base</h2>
          <span class="doc-count-badge">{{ chatStore.documents.length }} File{{ chatStore.documents.length === 1 ? '' : 's' }}</span>
        </div>

        <!-- Upload Dropzone Card -->
        <div class="upload-card" :class="{ 'uploading': chatStore.isUploading }" @click="triggerFileInput">
          <input 
            type="file" 
            ref="fileInput" 
            accept=".pdf,.txt,.md" 
            @change="handleFileSelected" 
            class="hidden-input" 
            :disabled="chatStore.isUploading"
          />
          <div class="upload-icon-box">
            <svg class="w-5 h-5 text-gray-400 flex-shrink-0" width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
            </svg>
          </div>
          <div class="upload-text-block">
            <p class="upload-primary">
              <span v-if="!chatStore.isUploading">Click to upload document</span>
              <span v-else class="text-amber">Processing embeddings...</span>
            </p>
            <p class="upload-secondary">PDF, TXT, or MD up to 20MB</p>
          </div>
        </div>

        <!-- Ingested Document Collection -->
        <div class="doc-collection">
          <h3 class="section-label">Ingested Files</h3>
          
          <div v-if="chatStore.documents.length === 0" class="empty-docs-placeholder">
            <svg class="w-6 h-6 text-gray-600 flex-shrink-0" width="24" height="24" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <p>No documents in database.</p>
            <span>Upload a file above to begin grounded QA.</span>
          </div>

          <div v-else class="doc-list">
            <div v-for="doc in chatStore.documents" :key="doc.id" class="doc-card">
              <div class="doc-icon-wrapper">
                <svg class="w-4 h-4 text-gray-400 flex-shrink-0" width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>

              <div class="doc-meta">
                <h4 class="doc-filename" :title="doc.filename">{{ doc.filename }}</h4>
                <div class="doc-submeta">
                  <span class="chunk-badge" v-if="doc.status === 'ready'">{{ doc.num_chunks }} chunks</span>
                  <span class="status-badge" :class="doc.status">{{ doc.status }}</span>
                </div>
              </div>

              <button @click.stop="chatStore.removeDocument(doc.id)" class="doc-delete-btn" title="Delete document & rebuild vector index">
                <svg class="w-4 h-4 text-gray-500 hover:text-red-400 flex-shrink-0" width="15" height="15" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      </aside>

      <!-- Right Column: Grounded Workspace -->
      <section class="main-workspace">
        
        <!-- Stream Pane -->
        <div class="stream-pane" ref="chatContainer">
          
          <!-- Landing Greeting when no messages exist -->
          <div v-if="chatStore.messages.length === 0" class="landing-hero">
            <h2 class="hero-title">Grounded Intelligence Workspace</h2>
            <p class="hero-subtitle">Ask questions directly against your ingested documents. Answers are strictly bounded by context similarity thresholds to eliminate hallucinations.</p>

            <!-- Quick Suggestions -->
            <div class="quick-prompts" v-if="chatStore.documents.length > 0">
              <span class="prompts-label">Suggested Queries</span>
              <div class="prompt-chips">
                <button class="chip-btn" @click="sendQuickQuery('Summarize key policies in the document.')">
                  <span>Summarize key policies</span>
                </button>
                <button class="chip-btn" @click="sendQuickQuery('What are the working hours and leave policy?')">
                  <span>Working hours & leave policy</span>
                </button>
                <button class="chip-btn" @click="sendQuickQuery('What technology stack is used in this system?')">
                  <span>Technology stack details</span>
                </button>
              </div>
            </div>
          </div>

          <!-- Messages Stream List -->
          <div v-else class="message-stream">
            <div 
              v-for="(msg, idx) in chatStore.messages" 
              :key="idx" 
              class="message-row"
              :class="msg.role"
            >
              <div class="avatar-cell">
                <div class="avatar-circle" :class="msg.role">
                  {{ msg.role === 'user' ? 'U' : 'DM' }}
                </div>
              </div>

              <div class="bubble-content">
                <div class="author-bar">
                  <span class="author-name">{{ msg.role === 'user' ? 'You' : 'DocuMind Assistant' }}</span>
                </div>

                <div class="message-body">
                  <p class="formatted-text">{{ msg.content }}</p>
                </div>

                <!-- Grounded vs Fallback Badge -->
                <div v-if="msg.role === 'assistant'" class="meta-row">
                  <span 
                    class="grounding-pill"
                    :class="msg.is_grounded ? 'grounded' : 'fallback'"
                  >
                    <svg class="w-3 h-3 flex-shrink-0" width="12" height="12" fill="none" stroke="currentColor" viewBox="0 0 24 24" v-if="msg.is_grounded">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                    </svg>
                    <svg class="w-3 h-3 flex-shrink-0" width="12" height="12" fill="none" stroke="currentColor" viewBox="0 0 24 24" v-else>
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                    </svg>
                    <span>{{ msg.is_grounded ? 'Grounded in Context' : 'Outside Knowledge Base (Fallback)' }}</span>
                  </span>
                </div>

                <!-- Citation Source Pills -->
                <div v-if="msg.role === 'assistant' && msg.sources && msg.sources.length > 0" class="citations-row">
                  <span class="citations-label">Sources:</span>
                  <button 
                    v-for="(src, sIdx) in msg.sources" 
                    :key="sIdx" 
                    @click="chatStore.selectedCitation = src" 
                    class="citation-pill"
                    :title="`Click to view context snippet (${Math.round(src.similarity_score * 100)}% match)`"
                  >
                    <span class="cit-index">[{{ sIdx + 1 }}]</span>
                    <span class="cit-file">{{ src.filename }}</span>
                    <span class="cit-score">{{ Math.round(src.similarity_score * 100) }}%</span>
                  </button>
                </div>
              </div>
            </div>

            <!-- Loading Spinner Row -->
            <div v-if="chatStore.isLoading" class="message-row assistant loading">
              <div class="avatar-cell">
                <div class="avatar-circle assistant">DM</div>
              </div>
              <div class="bubble-content">
                <div class="loading-pulse">
                  <span class="pulse-dot"></span>
                  <span class="pulse-dot"></span>
                  <span class="pulse-dot"></span>
                  <span class="loading-label">Searching vector index & generating response...</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Input Dock -->
        <div class="input-dock">
          <form @submit.prevent="handleSendQuestion" class="input-card-form">
            <input 
              v-model="questionText" 
              type="text" 
              placeholder="Ask a question about your documents..." 
              class="dock-input" 
              :disabled="chatStore.isLoading || chatStore.documents.length === 0" 
            />
            <button 
              type="submit" 
              class="dock-send-btn" 
              :disabled="!questionText.trim() || chatStore.isLoading || chatStore.documents.length === 0"
            >
              <span>Send</span>
              <svg class="w-3 h-3 flex-shrink-0" width="12" height="12" fill="currentColor" viewBox="0 0 24 24">
                <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z" />
              </svg>
            </button>
          </form>

          <p v-if="chatStore.documents.length === 0" class="input-warning">
            ⚠ Please upload at least one document in the left sidebar to enable grounded search.
          </p>
        </div>
      </section>

    </main>

    <!-- Citation Inspector Drawer Overlay -->
    <div v-if="chatStore.selectedCitation" class="modal-backdrop" @click.self="chatStore.selectedCitation = null">
      <div class="citation-modal">
        <div class="modal-header">
          <div class="modal-title-group">
            <span class="modal-tag">Retrieved Citation</span>
            <h3 class="modal-filename">{{ chatStore.selectedCitation.filename }}</h3>
          </div>
          <button @click="chatStore.selectedCitation = null" class="modal-close-btn">&times;</button>
        </div>

        <div class="metrics-grid">
          <div class="metric-card">
            <span class="metric-label">Similarity Score</span>
            <span class="metric-value green">{{ Math.round(chatStore.selectedCitation.similarity_score * 100) }}%</span>
          </div>
          <div class="metric-card">
            <span class="metric-label">Page Number</span>
            <span class="metric-value">{{ chatStore.selectedCitation.page_number || 'N/A' }}</span>
          </div>
          <div class="metric-card">
            <span class="metric-label">Chunk Index</span>
            <span class="metric-value">#{{ chatStore.selectedCitation.chunk_index + 1 }}</span>
          </div>
        </div>

        <div class="snippet-block">
          <span class="snippet-label">Grounded Text Snippet</span>
          <pre class="snippet-code font-mono">{{ chatStore.selectedCitation.snippet }}</pre>
        </div>

        <div class="modal-footer">
          <button @click="chatStore.selectedCitation = null" class="btn-secondary">Close Citation</button>
        </div>
      </div>
    </div>

  </div>
</template>

<style scoped>
/* Reset & Layout Containers */
.app-root {
  display: flex;
  flex-direction: column;
  height: 100vh;
  width: 100vw;
  background-color: #0B0D11;
  color: #ECECEC;
  position: relative;
  overflow: hidden;
}

/* Explicit SVG Size Resets */
svg {
  display: inline-block;
  vertical-align: middle;
  flex-shrink: 0;
  max-width: 100%;
}

.logo-mark svg {
  width: 16px !important;
  height: 16px !important;
  max-width: 16px !important;
}

.btn-secondary svg {
  width: 14px !important;
  height: 14px !important;
  max-width: 14px !important;
}

.upload-icon-box svg {
  width: 20px !important;
  height: 20px !important;
  max-width: 20px !important;
}

.empty-docs-placeholder svg {
  width: 24px !important;
  height: 24px !important;
  max-width: 24px !important;
}

.doc-icon-wrapper svg {
  width: 16px !important;
  height: 16px !important;
  max-width: 16px !important;
}

.doc-delete-btn svg {
  width: 15px !important;
  height: 15px !important;
  max-width: 15px !important;
}

.grounding-pill svg {
  width: 12px !important;
  height: 12px !important;
  max-width: 12px !important;
}

.dock-send-btn svg {
  width: 12px !important;
  height: 12px !important;
  max-width: 12px !important;
}

/* Header */
.app-header {
  height: 60px;
  padding: 0 1.5rem;
  background: #121419;
  border-bottom: 1px solid rgba(255, 255, 255, 0.07);
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-shrink: 0;
}

.header-brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-mark {
  width: 34px;
  height: 34px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.brand-name {
  font-family: 'Outfit', sans-serif;
  font-size: 1.125rem;
  font-weight: 700;
  color: #F3F4F6;
  margin: 0;
  line-height: 1.1;
}

.brand-tag {
  font-size: 0.6875rem;
  color: #8B90A0;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.connection-status {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 99px;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.2);
  color: #F87171;
  font-size: 0.75rem;
  font-weight: 500;
}

.connection-status.connected {
  background: rgba(34, 197, 94, 0.08);
  border-color: rgba(34, 197, 94, 0.2);
  color: #4ADE80;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
}

.btn-secondary {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  color: #D1D5DB;
  font-size: 0.75rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-secondary:hover {
  background: rgba(255, 255, 255, 0.08);
  color: #FFFFFF;
  border-color: rgba(255, 255, 255, 0.15);
}

/* Toast */
.error-toast {
  background: rgba(239, 68, 68, 0.15);
  border-bottom: 1px solid rgba(239, 68, 68, 0.3);
  color: #FCA5A5;
  padding: 8px 1.5rem;
  font-size: 0.8125rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.close-toast {
  background: none;
  border: none;
  color: #FCA5A5;
  cursor: pointer;
  font-size: 1.1rem;
}

/* Workspace Grid */
.workspace-grid {
  display: grid;
  grid-template-columns: 320px 1fr;
  flex: 1;
  height: calc(100vh - 60px);
  overflow: hidden;
}

/* Sidebar */
.sidebar-panel {
  background: #111318;
  border-right: 1px solid rgba(255, 255, 255, 0.07);
  display: flex;
  flex-direction: column;
  padding: 1.25rem;
  gap: 1.25rem;
  overflow-y: auto;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.panel-title {
  font-family: 'Outfit', sans-serif;
  font-size: 0.9375rem;
  font-weight: 600;
  color: #F3F4F6;
  margin: 0;
}

.doc-count-badge {
  font-size: 0.6875rem;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.08);
  color: #9CA3AF;
  padding: 2px 8px;
  border-radius: 99px;
}

/* Upload Card */
.upload-card {
  border: 1px dashed rgba(255, 255, 255, 0.15);
  background: rgba(255, 255, 255, 0.02);
  border-radius: 12px;
  padding: 1.25rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  text-align: center;
  cursor: pointer;
  transition: all 0.25s ease;
}

.upload-card:hover {
  border-color: #E5A93C;
  background: rgba(229, 169, 60, 0.04);
}

.upload-card.uploading {
  pointer-events: none;
  border-color: rgba(255, 255, 255, 0.1);
  opacity: 0.7;
}

.hidden-input {
  display: none;
}

.upload-icon-box {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.upload-primary {
  font-size: 0.8125rem;
  font-weight: 500;
  color: #E5E7EB;
  margin: 0;
}

.upload-secondary {
  font-size: 0.6875rem;
  color: #6B7280;
  margin: 2px 0 0 0;
}

.text-amber {
  color: #E5A93C;
}

/* Document Collection */
.doc-collection {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.section-label {
  font-size: 0.6875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #6B7280;
  margin: 0 0 4px 2px;
}

.empty-docs-placeholder {
  margin: auto 0;
  padding: 2rem 1rem;
  text-align: center;
  border: 1px dashed rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.empty-docs-placeholder p {
  font-size: 0.8125rem;
  color: #9CA3AF;
  margin: 0;
}

.empty-docs-placeholder span {
  font-size: 0.6875rem;
  color: #6B7280;
}

.doc-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  overflow-y: auto;
}

.doc-card {
  background: #171A21;
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 10px;
  padding: 10px 12px;
  display: flex;
  align-items: center;
  gap: 10px;
  transition: all 0.2s ease;
}

.doc-card:hover {
  border-color: rgba(255, 255, 255, 0.12);
  background: #1C2029;
}

.doc-icon-wrapper {
  width: 30px;
  height: 30px;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.04);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.doc-meta {
  flex: 1;
  min-width: 0;
}

.doc-filename {
  font-size: 0.8125rem;
  font-weight: 500;
  color: #E5E7EB;
  margin: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.doc-submeta {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 2px;
}

.chunk-badge {
  font-size: 0.625rem;
  color: #9CA3AF;
}

.status-badge {
  font-size: 0.625rem;
  text-transform: capitalize;
  color: #4ADE80;
}

.doc-delete-btn {
  background: none;
  border: none;
  color: #6B7280;
  padding: 4px;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
  flex-shrink: 0;
}

.doc-delete-btn:hover {
  color: #F87171;
  background: rgba(239, 68, 68, 0.1);
}

/* Main Workspace */
.main-workspace {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: #0B0D11;
  position: relative;
  overflow: hidden;
}

.stream-pane {
  flex: 1;
  overflow-y: auto;
  padding: 2rem 4rem;
  display: flex;
  flex-direction: column;
}

/* Landing Hero */
.landing-hero {
  margin: auto;
  max-width: 620px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.hero-title {
  font-family: 'Outfit', sans-serif;
  font-size: 2rem;
  font-weight: 700;
  color: #F3F4F6;
  margin: 0 0 0.75rem 0;
  letter-spacing: -0.02em;
}

.hero-subtitle {
  font-size: 0.875rem;
  color: #9CA3AF;
  line-height: 1.6;
  margin: 0 0 2rem 0;
}

.quick-prompts {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  width: 100%;
}

.prompts-label {
  font-size: 0.6875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #6B7280;
}

.prompt-chips {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
}

.chip-btn {
  background: #13161C;
  border: 1px solid rgba(255, 255, 255, 0.08);
  color: #D1D5DB;
  font-size: 0.75rem;
  padding: 8px 14px;
  border-radius: 99px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.chip-btn:hover {
  background: rgba(255, 255, 255, 0.06);
  border-color: rgba(255, 255, 255, 0.18);
  color: #FFFFFF;
}

/* Stream Messages */
.message-stream {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  max-width: 800px;
  width: 100%;
  margin: 0 auto;
}

.message-row {
  display: flex;
  gap: 14px;
  align-items: flex-start;
}

.avatar-cell {
  flex-shrink: 0;
}

.avatar-circle {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #D1D5DB;
  font-size: 0.75rem;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-circle.assistant {
  background: #1C1915;
  border-color: rgba(229, 169, 60, 0.3);
  color: #E5A93C;
}

.bubble-content {
  flex: 1;
  min-width: 0;
}

.author-bar {
  margin-bottom: 4px;
}

.author-name {
  font-size: 0.75rem;
  font-weight: 600;
  color: #9CA3AF;
}

.message-body {
  background: #13161C;
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 12px;
  padding: 0.875rem 1.125rem;
}

.message-row.user .message-body {
  background: #1A1D26;
  border-color: rgba(255, 255, 255, 0.1);
}

.formatted-text {
  font-size: 0.875rem;
  line-height: 1.6;
  color: #ECECEC;
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
}

.meta-row {
  margin-top: 8px;
  display: flex;
  align-items: center;
}

.grounding-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 0.6875rem;
  font-weight: 600;
  padding: 3px 10px;
  border-radius: 99px;
}

.grounding-pill.grounded {
  background: rgba(34, 197, 94, 0.08);
  border: 1px solid rgba(34, 197, 94, 0.2);
  color: #4ADE80;
}

.grounding-pill.fallback {
  background: rgba(245, 158, 11, 0.08);
  border: 1px solid rgba(245, 158, 11, 0.2);
  color: #FBBF24;
}

.citations-row {
  margin-top: 8px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}

.citations-label {
  font-size: 0.6875rem;
  color: #6B7280;
}

.citation-pill {
  background: #171A22;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 6px;
  padding: 3px 8px;
  font-size: 0.6875rem;
  color: #D1D5DB;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  transition: all 0.2s ease;
}

.citation-pill:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(255, 255, 255, 0.18);
  color: #FFFFFF;
}

.cit-index {
  color: #E5A93C;
  font-weight: 600;
}

.cit-score {
  color: #4ADE80;
  font-weight: 500;
  margin-left: 2px;
}

/* Loading state */
.loading-pulse {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 0.5rem 0;
}

.pulse-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #E5A93C;
  animation: pulse 1.4s infinite ease-in-out;
}

.pulse-dot:nth-child(2) { animation-delay: 0.2s; }
.pulse-dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes pulse {
  0%, 80%, 100% { opacity: 0.3; transform: scale(0.8); }
  40% { opacity: 1; transform: scale(1.1); }
}

.loading-label {
  font-size: 0.75rem;
  color: #8B90A0;
  margin-left: 4px;
}

/* Input Dock */
.input-dock {
  padding: 1.25rem 4rem 1.75rem 4rem;
  background: #0B0D11;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
  flex-shrink: 0;
}

.input-card-form {
  max-width: 800px;
  margin: 0 auto;
  background: #13161C;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  padding: 6px 6px 6px 16px;
  display: flex;
  align-items: center;
  gap: 10px;
  transition: all 0.2s ease;
}

.input-card-form:focus-within {
  border-color: rgba(255, 255, 255, 0.2);
}

.dock-input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  color: #ECECEC;
  font-size: 0.875rem;
}

.dock-input::placeholder {
  color: #6B7280;
}

.dock-send-btn {
  background: #F3F4F6;
  color: #111318;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  font-size: 0.75rem;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.dock-send-btn:hover:not(:disabled) {
  background: #FFFFFF;
  transform: translateY(-1px);
}

.dock-send-btn:disabled {
  opacity: 0.3;
  background: rgba(255, 255, 255, 0.08);
  color: #6B7280;
  cursor: not-allowed;
}

.input-warning {
  font-size: 0.6875rem;
  color: #FBBF24;
  text-align: center;
  margin: 8px 0 0 0;
}

/* Citation Inspector Drawer Modal */
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1.5rem;
  z-index: 100;
}

.citation-modal {
  background: #13161C;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 1.5rem;
  max-width: 580px;
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5);
}

.modal-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  padding-bottom: 1rem;
}

.modal-tag {
  font-size: 0.6875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #E5A93C;
}

.modal-filename {
  font-family: 'Outfit', sans-serif;
  font-size: 1.125rem;
  font-weight: 600;
  color: #F3F4F6;
  margin: 2px 0 0 0;
}

.modal-close-btn {
  background: none;
  border: none;
  color: #9CA3AF;
  font-size: 1.5rem;
  line-height: 1;
  cursor: pointer;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}

.metric-card {
  background: #171A22;
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  padding: 10px;
  text-align: center;
}

.metric-label {
  display: block;
  font-size: 0.6875rem;
  color: #6B7280;
}

.metric-value {
  display: block;
  font-size: 0.9375rem;
  font-weight: 600;
  color: #F3F4F6;
  margin-top: 2px;
}

.metric-value.green {
  color: #4ADE80;
}

.snippet-block {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.snippet-label {
  font-size: 0.6875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #6B7280;
}

.snippet-code {
  background: #0B0D11;
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 8px;
  padding: 1rem;
  font-size: 0.75rem;
  color: #D1D5DB;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
  max-height: 220px;
  overflow-y: auto;
  margin: 0;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
}
</style>
