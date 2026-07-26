<script setup>
/**
 * ChatWindow.vue — Main interaction area for messaging
 *
 * Streamlined to fit our Grounded QA project needs:
 * - Center welcome title: "Good Evening, Abdul Rehman"
 * - Compact input card containing placeholder "How can I help you today?"
 * - Input toolbar: '+' button (direct document attachment), 'Grounded Mode' indicator,
 *   and circular send button. (Extra options like mic and model selectors removed).
 * - Under-input suggestions row mapped to actual sample KB documents:
 *   - 'Summarize guide' (documind_guide.md)
 *   - 'Check working hours' (company_policy.txt)
 *   - 'FAQ troubleshooting' (faq.md)
 */
import { ref, nextTick, watch } from 'vue'
import { useChatStore } from '../stores/chatStore'
import MessageBubble from './MessageBubble.vue'

const chatStore = useChatStore()
const inputText = ref('')
const scrollContainer = ref(null)
const fileInput = ref(null)

const handleSend = async () => {
  if (!inputText.value.trim() || chatStore.isLoading) return
  const query = inputText.value
  inputText.value = ''
  await chatStore.sendMessage(query)
}

// Auto-scroll to bottom on new messages
watch(
  () => chatStore.messages.length,
  async () => {
    await nextTick()
    if (scrollContainer.value) {
      scrollContainer.value.scrollTop = scrollContainer.value.scrollHeight
    }
  }
)

const handleQuickQuery = (queryText) => {
  inputText.value = queryText
  handleSend()
}

const triggerFileUpload = () => {
  fileInput.value.click()
}

const handleFileChange = (e) => {
  const files = e.target.files
  if (files && files.length > 0) {
    chatStore.uploadFile(files[0])
  }
}
</script>

<template>
  <div class="chat-window">
    <!-- Clean, clutter-free header bar -->
    <header class="chat-header">
      <div class="header-left">
        <h1 class="chat-title heading-font">DocuMind Assistant</h1>
      </div>
      <div class="header-right">
        <button class="reset-session-btn" @click="chatStore.resetChat" title="Clear current session">
          <svg class="header-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 1121.21 8H18.5" />
          </svg>
          <span>Reset Session</span>
        </button>
      </div>
    </header>

    <!-- Chat Message Log Pane -->
    <div class="message-pane" ref="scrollContainer">
      <!-- Idle Landing State -->
      <div class="idle-state" v-if="chatStore.messages.length === 0">
        
        <!-- Welcome Greeting -->
        <h2 class="welcome-heading heading-font">
          Good Evening, Abdul Rehman
        </h2>

        <!-- Input Container Card -->
        <div class="input-card-wrapper">
          <form class="input-card" @submit.prevent="handleSend">
            <textarea
              v-model="inputText"
              placeholder="How can I help you today?"
              class="chat-textarea"
              rows="2"
              :disabled="chatStore.isLoading"
              @keydown.enter.prevent="handleSend"
            ></textarea>

            <!-- Bottom Toolbar -->
            <div class="input-toolbar">
              <!-- Left: Attach file '+' button & status badge -->
              <div class="toolbar-left">
                <input
                  type="file"
                  ref="fileInput"
                  class="hidden"
                  accept=".pdf,.txt,.md"
                  @change="handleFileChange"
                />
                <button
                  type="button"
                  class="attach-btn"
                  @click="triggerFileUpload"
                  title="Upload & Ingest Document"
                  :disabled="chatStore.isUploading"
                >
                  <svg class="plus-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 4v16m8-8H4" />
                  </svg>
                </button>
                
                <span class="grounding-badge">
                  <span class="status-dot"></span>
                  Grounded Mode
                </span>
              </div>

              <!-- Right: Circular send button -->
              <div class="toolbar-right">
                <button
                  type="submit"
                  class="send-circle-btn"
                  :disabled="!inputText.trim() || chatStore.isLoading"
                  title="Send message"
                >
                  <svg class="send-arrow-icon" fill="currentColor" viewBox="0 0 24 24">
                    <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z" />
                  </svg>
                </button>
              </div>
            </div>
          </form>

          <!-- Upload Status Notice inside landing area -->
          <div class="inline-progress" v-if="chatStore.isUploading">
            <span class="spin-dot"></span>
            <span>Uploading document to local FAISS store...</span>
          </div>

          <div class="warning-caption" v-if="chatStore.documents.length === 0">
            ⚠ Knowledge base is currently empty. Upload PDF, TXT or MD files using the '+' button to begin.
          </div>
        </div>

        <!-- Suggestions Row matching actual sample KB docs -->
        <div class="suggestions-row" v-if="chatStore.documents.length > 0">
          <button
            class="suggestion-pill"
            @click="handleQuickQuery('Summarize all features of DocuMind from the guide.')"
          >
            <svg class="pill-svg" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <span>Summarize guide</span>
          </button>
          <button
            class="suggestion-pill"
            @click="handleQuickQuery('What are the working hours for interns?')"
          >
            <svg class="pill-svg" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <span>Check working hours</span>
          </button>
          <button
            class="suggestion-pill"
            @click="handleQuickQuery('What troubleshooting steps are listed in the FAQ?')"
          >
            <svg class="pill-svg" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
            </svg>
            <span>FAQ troubleshooting</span>
          </button>
        </div>
      </div>

      <!-- Active Message List Stream -->
      <div class="message-list" v-else>
        <MessageBubble
          v-for="(msg, idx) in chatStore.messages"
          :key="idx"
          :message="msg"
        />

        <!-- Loading indicator skeletons -->
        <div class="message-wrapper assistant loading" v-if="chatStore.isLoading">
          <div class="avatar-box">
            <div class="avatar assistant">DM</div>
          </div>
          <div class="bubble-container">
            <div class="bubble-body skeleton-bubble">
              <span class="dot"></span>
              <span class="dot"></span>
              <span class="dot"></span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Active Chat simple input bar at the bottom -->
    <div class="input-pane active-chat" v-if="chatStore.messages.length > 0">
      <div class="input-wrapper">
        <form class="input-form" @submit.prevent="handleSend">
          <input
            type="text"
            v-model="inputText"
            placeholder="Ask a question about your documents..."
            class="chat-textbox"
            :disabled="chatStore.isLoading || chatStore.documents.length === 0"
          />
          <button
            type="submit"
            class="send-btn"
            :disabled="!inputText.trim() || chatStore.isLoading || chatStore.documents.length === 0"
            aria-label="Send message"
          >
            <svg class="send-arrow-icon" fill="currentColor" viewBox="0 0 24 24">
              <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z" />
            </svg>
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<style scoped>
.chat-window {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: #171717; /* Pure Dark Mode charcoal background */
  position: relative;
  overflow: hidden;
}

/* Top bar header */
.chat-header {
  height: 56px;
  padding: 0 2rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #171717;
  border-bottom: 1px solid rgba(255, 255, 255, 0.03);
  flex-shrink: 0;
  z-index: 10;
}

.chat-title {
  font-size: 0.9375rem;
  font-weight: 600;
  color: #ECECEC;
}

.reset-session-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: none;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 8px;
  font-size: 0.75rem;
  color: #8E8E8E;
  cursor: pointer;
  transition: all 0.2s ease;
}

.reset-session-btn:hover {
  color: #FFFFFF;
  border-color: rgba(255, 255, 255, 0.15);
  background: rgba(255, 255, 255, 0.02);
}

.header-icon {
  width: 14px;
  height: 14px;
}

/* Message pane view log */
.message-pane {
  flex: 1;
  overflow-y: auto;
  padding: 2rem 4rem;
  display: flex;
  flex-direction: column;
  z-index: 5;
}

.message-list {
  display: flex;
  flex-direction: column;
  max-width: 800px;
  width: 100%;
  margin: 0 auto;
}

/* Landing state styling (Lumen design) */
.idle-state {
  margin: auto;
  max-width: 680px;
  width: 100%;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 1rem 0;
}

.welcome-heading {
  font-size: 2.25rem;
  font-weight: 600;
  color: #ECECEC;
  margin-bottom: 2rem;
  letter-spacing: -0.02em;
}

/* Input Container Card */
.input-card-wrapper {
  width: 100%;
  max-width: 640px;
  margin-bottom: 1.5rem;
}

.input-card {
  background: #212121; /* Charcoal input area card background */
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 20px; /* Highly rounded corners */
  padding: 1.125rem 1.25rem;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}

.chat-textarea {
  width: 100%;
  background: transparent;
  border: none;
  resize: none;
  color: #ECECEC;
  font-size: 0.9375rem;
  outline: none;
  font-family: inherit;
  line-height: 1.5;
}

.chat-textarea::placeholder {
  color: #8E8E8E;
}

/* Card Inner toolbar layout */
.input-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 0.5rem;
}

.toolbar-left,
.toolbar-right {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.attach-btn {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.05);
  border: none;
  color: #8E8E8E;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s ease;
}

.attach-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #FFFFFF;
}

.plus-icon {
  width: 15px;
  height: 15px;
}

.grounding-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: rgba(63, 207, 142, 0.04);
  border: 1px solid rgba(63, 207, 142, 0.15);
  color: #3FCF8E;
  border-radius: 99px;
  font-size: 0.6875rem;
  font-weight: 600;
  padding: 4px 10px;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #3FCF8E;
}

.send-circle-btn {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: #FFFFFF;
  border: none;
  color: #171717;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s ease;
}

.send-circle-btn:hover:not(:disabled) {
  transform: scale(1.04);
  background: #F0F0F0;
}

.send-circle-btn:disabled {
  opacity: 0.2;
  background: rgba(255, 255, 255, 0.05);
  color: #8E8E8E;
  cursor: not-allowed;
}

.send-arrow-icon {
  width: 14px;
  height: 14px;
}

.inline-progress {
  font-size: 0.75rem;
  color: #8C7CF5;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  margin-top: 0.5rem;
}

.spin-dot {
  width: 10px;
  height: 10px;
  border: 2px solid rgba(140, 124, 245, 0.2);
  border-top-color: #8C7CF5;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.warning-caption {
  font-size: 0.75rem;
  color: #F0A857;
  margin-top: 0.75rem;
}

/* Bottom Suggestion pills row */
.suggestions-row {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.75rem;
  width: 100%;
  max-width: 640px;
}

.suggestion-pill {
  display: flex;
  align-items: center;
  gap: 6px;
  background: #171717;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 20px;
  padding: 6px 14px;
  font-size: 0.75rem;
  color: #B4B4B4;
  cursor: pointer;
  transition: all 0.2s ease;
}

.suggestion-pill:hover {
  background: rgba(255, 255, 255, 0.04);
  border-color: rgba(255, 255, 255, 0.15);
  color: #FFFFFF;
}

.pill-svg {
  width: 14px;
  height: 14px;
  color: #8E8E8E;
}

/* Typing skeleton bubbles */
.message-wrapper.loading {
  display: flex;
  gap: 1rem;
  margin-bottom: 1.5rem;
  max-width: 800px;
  width: 100%;
  margin: 0 auto 1.5rem auto;
}

.avatar-box {
  flex-shrink: 0;
}

.avatar.assistant {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: #1E2235;
  border: 1px solid #2C3045;
  color: #FFFFFF;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.6875rem;
  font-weight: 700;
}

.skeleton-bubble {
  background: #212121;
  border: 1px solid rgba(255, 255, 255, 0.05);
  padding: 0.875rem 1.25rem;
  border-radius: 12px;
  border-top-left-radius: 2px;
  display: flex;
  align-items: center;
  gap: 5px;
}

.skeleton-bubble .dot {
  width: 6px;
  height: 6px;
  background: #8E8E8E;
  border-radius: 50%;
  animation: bounce 1.4s infinite ease-in-out;
}

.skeleton-bubble .dot:nth-child(2) { animation-delay: 0.2s; }
.skeleton-bubble .dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes bounce {
  0%, 80%, 100% { transform: scale(0.6); }
  40% { transform: scale(1.1); }
}

/* Simple input pill bar visible during active conversation flow */
.input-pane.active-chat {
  padding: 1.5rem 3rem 2rem 3rem;
  background: #171717;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
  flex-shrink: 0;
}

.input-wrapper {
  max-width: 800px;
  margin: 0 auto;
  position: relative;
}

.input-form {
  position: relative;
  display: flex;
  align-items: center;
}

.chat-textbox {
  width: 100%;
  background: #212121;
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 9999px;
  padding: 0.875rem 3.75rem 0.875rem 1.5rem;
  color: #ECECEC;
  font-size: 0.875rem;
  outline: none;
  transition: all 0.25s ease;
}

.chat-textbox:focus {
  border-color: rgba(255, 255, 255, 0.2);
}

.chat-textbox:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  background: #171717;
}

.send-btn {
  position: absolute;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #FFFFFF;
  border: none;
  color: #171717;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s ease;
}

.send-btn:hover:not(:disabled) {
  background: #F0F0F0;
}

.send-btn:disabled {
  opacity: 0.2;
  background: rgba(255, 255, 255, 0.05);
  color: #8E8E8E;
  cursor: not-allowed;
}

.hidden {
  display: none;
}
</style>
