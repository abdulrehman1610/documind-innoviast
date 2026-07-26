<script setup>
/**
 * KnowledgeBasePanel.vue — Sidebar component for managing uploaded documents
 *
 * Shows list of ingested documents, size, chunks, and deletion options.
 */
import { useChatStore } from '../stores/chatStore'
import UploadDropzone from './UploadDropzone.vue'

const chatStore = useChatStore()

const formatBytes = (bytes, decimals = 1) => {
  if (!bytes) return '0 Bytes'
  const k = 1024
  const dm = decimals < 0 ? 0 : decimals
  const sizes = ['Bytes', 'KB', 'MB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i]
}
</script>

<template>
  <div class="kb-panel">
    <div class="header-section">
      <h2 class="panel-title">Knowledge Base</h2>
      <p class="panel-subtitle">Upload documents for grounded generation</p>
    </div>

    <!-- Upload Dropzone -->
    <div class="upload-wrapper">
      <UploadDropzone />
    </div>

    <!-- Error message display inside the dropzone area -->
    <transition name="fade">
      <div class="error-banner" v-if="chatStore.error">
        <svg class="error-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
        </svg>
        <span>{{ chatStore.error }}</span>
        <button class="close-error" @click="chatStore.error = null">&times;</button>
      </div>
    </transition>

    <!-- Document List Container -->
    <div class="list-section">
      <div class="section-meta">
        <span class="count-label">Documents ({{ chatStore.documents.length }})</span>
      </div>

      <div class="empty-state" v-if="chatStore.documents.length === 0">
        <div class="empty-icon-circle">
          <svg class="empty-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
        </div>
        <p class="empty-title">Knowledge base is empty</p>
        <p class="empty-desc">Upload PDF, TXT, or MD to begin chatting.</p>
      </div>

      <div class="doc-list" v-else>
        <div
          v-for="doc in chatStore.documents"
          :key="doc.id"
          class="doc-item"
          :class="doc.status"
        >
          <!-- Document Icon & Meta -->
          <div class="doc-details">
            <div class="doc-icon-box">
              <svg class="doc-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
              </svg>
            </div>
            <div class="meta-content">
              <p class="doc-name" :title="doc.filename">{{ doc.filename }}</p>
              <div class="stats-row">
                <span class="file-size" v-if="doc.file_size_bytes">{{ formatBytes(doc.file_size_bytes) }}</span>
                <span class="separator" v-if="doc.file_size_bytes && doc.num_chunks">•</span>
                <span class="chunk-count" v-if="doc.status === 'ready'">{{ doc.num_chunks }} chunks</span>
                <span class="status-indicator" :class="doc.status" v-else>
                  {{ doc.status }}
                </span>
              </div>
            </div>
          </div>

          <!-- Deletion Action Button -->
          <button
            class="delete-btn"
            @click.stop="chatStore.removeDocument(doc.id)"
            title="Delete document and rebuild index"
            :disabled="doc.id < 0"
          >
            <svg class="delete-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
            </svg>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.kb-panel {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: #171717;
  border-right: 1px solid rgba(255, 255, 255, 0.05);
  padding: 1.5rem;
  overflow-y: auto;
}

.header-section {
  margin-bottom: 1.5rem;
}

.panel-title {
  font-size: 1.125rem;
  font-weight: 700;
  color: #F2F3F7;
}

.panel-subtitle {
  font-size: 0.75rem;
  color: #8B90A0;
  margin-top: 0.25rem;
}

.upload-wrapper {
  margin-bottom: 1rem;
}

.error-banner {
  background: rgba(239, 68, 68, 0.08);
  border: 1px solid rgba(239, 68, 68, 0.2);
  border-radius: 8px;
  padding: 0.75rem;
  font-size: 0.75rem;
  color: #F87171;
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
  margin-bottom: 1rem;
  position: relative;
}

.error-icon {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
  margin-top: 2px;
}

.close-error {
  position: absolute;
  top: 0.5rem;
  right: 0.5rem;
  background: none;
  border: none;
  font-size: 1rem;
  color: #F87171;
  cursor: pointer;
}

.list-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.section-meta {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.75rem;
}

.count-label {
  font-size: 0.75rem;
  font-weight: 600;
  color: #8B90A0;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

/* Empty State Styling */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  flex: 1;
  padding: 2rem 1rem;
  border: 1px dashed rgba(255, 255, 255, 0.04);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.01);
}

.empty-icon-circle {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: #212121;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(255, 255, 255, 0.05);
  margin-bottom: 1rem;
}

.empty-icon {
  width: 22px;
  height: 22px;
  color: #535876;
}

.empty-title {
  font-size: 0.875rem;
  font-weight: 600;
  color: #E2E4E9;
}

.empty-desc {
  font-size: 0.75rem;
  color: #8B90A0;
  text-align: center;
  margin-top: 0.25rem;
}

/* Document Item Card */
.doc-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  overflow-y: auto;
  flex: 1;
  padding-right: 2px;
}

.doc-item {
  background: #212121;
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  padding: 0.75rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  transition: all 0.2s ease;
}

.doc-item:hover {
  border-color: rgba(255, 255, 255, 0.15);
  background: rgba(255, 255, 255, 0.03);
}

.doc-item.processing {
  border-color: rgba(124, 108, 240, 0.2);
}

.doc-item.error {
  border-color: rgba(239, 68, 68, 0.2);
}

.doc-details {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  min-width: 0;
  flex: 1;
}

.doc-icon-box {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: #171717;
  border: 1px solid rgba(255, 255, 255, 0.05);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.doc-icon {
  width: 16px;
  height: 16px;
  color: #ECECEC;
}

.meta-content {
  min-width: 0;
  flex: 1;
}

.doc-name {
  font-size: 0.8125rem;
  font-weight: 500;
  color: #E2E4E9;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.stats-row {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 0.6875rem;
  color: #8B90A0;
  margin-top: 0.125rem;
}

.separator {
  color: #8E8E8E;
}

.status-indicator {
  font-weight: 600;
}

.status-indicator.processing {
  color: #C864D8;
}

.status-indicator.error {
  color: #EF4444;
}

/* Action Delete Button */
.delete-btn {
  background: none;
  border: none;
  color: #535876;
  cursor: pointer;
  padding: 4px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.delete-btn:hover:not(:disabled) {
  color: #EF4444;
  background: rgba(239, 68, 68, 0.08);
}

.delete-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.delete-icon {
  width: 16px;
  height: 16px;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
