<script setup>
/**
 * SourceCitation.vue — Slide-out detail drawer for exploring citations
 *
 * Shows full snippet content, document name, page number, and similarity score.
 */
import { useChatStore } from '../stores/chatStore'

const chatStore = useChatStore()

const close = () => {
  chatStore.selectedCitation = null
}
</script>

<template>
  <transition name="slide">
    <div class="drawer-overlay" v-if="chatStore.selectedCitation" @click.self="close">
      <div class="drawer-panel">
        <!-- Header -->
        <div class="drawer-header">
          <div class="title-section">
            <span class="badge">Citation Details</span>
            <h3 class="doc-title">{{ chatStore.selectedCitation.filename }}</h3>
          </div>
          <button class="close-btn" @click="close" aria-label="Close panel">
            <svg class="close-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <!-- Body content -->
        <div class="drawer-body">
          <!-- Metadata Stats Card -->
          <div class="stats-card">
            <div class="stat-item">
              <span class="stat-label">Similarity Score</span>
              <span class="stat-val score">
                {{ (chatStore.selectedCitation.similarity_score * 100).toFixed(1) }}%
              </span>
            </div>
            <div class="stat-item" v-if="chatStore.selectedCitation.page_number">
              <span class="stat-label">Page Number</span>
              <span class="stat-val">Page {{ chatStore.selectedCitation.page_number }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">Chunk Index</span>
              <span class="stat-val">Chunk #{{ chatStore.selectedCitation.chunk_index + 1 }}</span>
            </div>
          </div>

          <!-- Snippet Content Area -->
          <div class="snippet-section">
            <h4 class="section-title">Context Snippet Text</h4>
            <div class="snippet-box">
              <p class="snippet-text font-mono">{{ chatStore.selectedCitation.snippet }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </transition>
</template>

<style scoped>
.drawer-overlay {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  left: 0;
  background: rgba(7, 9, 15, 0.6);
  backdrop-filter: blur(4px);
  z-index: 100;
  display: flex;
  justify-content: flex-end;
}

.drawer-panel {
  width: 100%;
  max-width: 460px;
  background: #11131E;
  border-left: 1px solid #1E2235;
  box-shadow: -10px 0 30px rgba(0, 0, 0, 0.4);
  display: flex;
  flex-direction: column;
  height: 100%;
}

/* Header section */
.drawer-header {
  padding: 1.5rem;
  border-bottom: 1px solid #1E2235;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
}

.title-section {
  min-width: 0;
}

.badge {
  display: inline-block;
  font-size: 0.6875rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  background: rgba(140, 124, 245, 0.1);
  color: #8C7CF5;
  padding: 4px 8px;
  border-radius: 6px;
  margin-bottom: 0.5rem;
}

.doc-title {
  font-size: 1rem;
  font-weight: 600;
  color: #F2F3F7;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.close-btn {
  background: #1E2235;
  border: 1px solid #2A2F4A;
  color: #8B90A0;
  border-radius: 8px;
  padding: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.close-btn:hover {
  color: #F2F3F7;
  background: #252A42;
}

.close-icon {
  width: 16px;
  height: 16px;
}

/* Body and stats layout */
.drawer-body {
  padding: 1.5rem;
  overflow-y: auto;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.stats-card {
  background: #151826;
  border: 1px solid #20243B;
  border-radius: 12px;
  padding: 1rem;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.75rem;
  text-align: center;
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.stat-item:not(:last-child) {
  border-right: 1px solid #242940;
}

.stat-label {
  font-size: 0.6875rem;
  color: #8B90A0;
}

.stat-val {
  font-size: 0.8125rem;
  font-weight: 600;
  color: #E2E4E9;
}

.stat-val.score {
  color: #3FCF8E;
}

/* Snippet rendering */
.snippet-section {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  flex: 1;
  min-height: 0;
}

.section-title {
  font-size: 0.8125rem;
  font-weight: 600;
  color: #8B90A0;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.snippet-box {
  background: #0B0E14;
  border: 1px solid #1C1F30;
  border-radius: 12px;
  padding: 1.25rem;
  flex: 1;
  overflow-y: auto;
}

.snippet-text {
  font-size: 0.875rem;
  line-height: 1.7;
  color: #BDC1D1;
  white-space: pre-wrap;
  word-break: break-word;
}

/* Transitions animation */
.slide-enter-active,
.slide-leave-active {
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}

.slide-enter-active .drawer-panel,
.slide-leave-active .drawer-panel {
  transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}

.slide-enter-from,
.slide-leave-to {
  background: rgba(0, 0, 0, 0);
}

.slide-enter-from .drawer-panel {
  transform: translateX(100%);
}

.slide-leave-to .drawer-panel {
  transform: translateX(100%);
}
</style>
