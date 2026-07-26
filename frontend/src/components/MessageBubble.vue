<script setup>
/**
 * MessageBubble.vue — Renders a single conversation message
 *
 * Implements Design.md tokens:
 * - Grounded messages display with a subtle green border accent (#3FCF8E).
 * - Fallback replies display with a distinct amber border/warning accent (#F0A857).
 */
import { useChatStore } from '../stores/chatStore'

const props = defineProps({
  message: {
    type: Object,
    required: true,
  },
})

const chatStore = useChatStore()

const handleCitationClick = (citation) => {
  chatStore.selectedCitation = citation
}
</script>

<template>
  <div
    class="message-wrapper"
    :class="[message.role, { 'ungrounded': message.role === 'assistant' && !message.is_grounded, 'grounded': message.role === 'assistant' && message.is_grounded }]"
  >
    <!-- Avatar Icon -->
    <div class="avatar-box">
      <div class="avatar" :class="message.role">
        <svg
          v-if="message.role === 'user'"
          class="avatar-icon"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"
          />
        </svg>
        <span v-else class="bot-label">DM</span>
      </div>
    </div>

    <!-- Bubble Content -->
    <div class="bubble-container">
      <div class="bubble-body">
        <p class="message-text">{{ message.content }}</p>
      </div>

      <!-- Citation Pill References -->
      <div
        v-if="message.role === 'assistant' && message.sources && message.sources.length > 0"
        class="citations-section"
      >
        <p class="sources-label">Sources cited:</p>
        <div class="citations-list">
          <button
            v-for="(src, idx) in message.sources"
            :key="idx"
            class="citation-pill"
            @click="handleCitationClick(src)"
            :title="`Score: ${(src.similarity_score * 100).toFixed(0)}%`"
          >
            <span class="pill-number">[{{ idx + 1 }}]</span>
            <span class="pill-name">{{ src.filename }}</span>
          </button>
        </div>
      </div>

      <!-- Fallback indicator when answering from outside knowledge -->
      <div
        v-if="message.role === 'assistant' && !message.is_grounded"
        class="fallback-indicator"
      >
        <svg class="info-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        <span>Fallback reply — no relevant content found in knowledge base</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.message-wrapper {
  display: flex;
  gap: 1rem;
  margin-bottom: 1.75rem;
  max-width: 80%;
  transition: all 0.2s ease;
}

.message-wrapper.user {
  flex-direction: row-reverse;
  margin-left: auto;
}

.message-wrapper.assistant {
  margin-right: auto;
}

/* Avatars */
.avatar-box {
  flex-shrink: 0;
}

.avatar {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.75rem;
  font-weight: 700;
}

.avatar.user {
  background: #1F2235;
  border: 1px solid #2E334D;
  color: #8B90A0;
}

.avatar.assistant {
  background: linear-gradient(135deg, #7C6CF0, #C864D8);
  color: #FFFFFF;
  box-shadow: 0 4px 10px rgba(124, 108, 240, 0.15);
}

.avatar-icon {
  width: 16px;
  height: 16px;
}

.bot-label {
  font-size: 0.6875rem;
}

/* Bubbles */
.bubble-container {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  min-width: 0;
}

.bubble-body {
  padding: 0.875rem 1.125rem;
  border-radius: 12px;
  line-height: 1.6;
  font-size: 0.90rem;
}

.user .bubble-body {
  background: #7C6CF0;
  color: #FFFFFF;
  border-top-right-radius: 2px;
}

.assistant .bubble-body {
  background: #12151F;
  border: 1px solid #242836;
  color: #F2F3F7;
  border-top-left-radius: 2px;
}

/* Semantic Grounding status highlight styles */
.message-wrapper.grounded .bubble-body {
  border-left: 3px solid #3FCF8E;
}

.message-wrapper.ungrounded .bubble-body {
  border-left: 3px solid #F0A857; /* Amber fallback accent */
}

.message-text {
  white-space: pre-wrap;
  word-break: break-word;
}

/* Citation Section */
.citations-section {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
  margin-top: 0.25rem;
  padding: 0 0.25rem;
}

.sources-label {
  font-size: 0.6875rem;
  font-weight: 600;
  color: #8B90A0;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.citations-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.citation-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: #191B2D;
  border: 1px solid #252840;
  border-radius: 6px;
  padding: 4px 8px;
  font-size: 0.75rem;
  color: #8C7CF5;
  cursor: pointer;
  transition: all 0.2s ease;
  max-width: 200px;
}

.citation-pill:hover {
  background: #252347;
  border-color: #8C7CF5;
  transform: translateY(-1px);
}

.pill-number {
  font-weight: 700;
}

.pill-name {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Fallback Warning Box (Amber color scheme per Design.md) */
.fallback-indicator {
  display: flex;
  align-items: center;
  gap: 6px;
  background: rgba(240, 168, 87, 0.04);
  border: 1px solid rgba(240, 168, 87, 0.18);
  border-radius: 8px;
  padding: 6px 12px;
  font-size: 0.75rem;
  color: #F0A857;
  width: fit-content;
}

.info-icon {
  width: 14px;
  height: 14px;
  color: #F0A857;
  flex-shrink: 0;
}
</style>
