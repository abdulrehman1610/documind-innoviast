<script setup>
/**
 * UploadDropzone.vue — Drag and drop file ingestion area
 *
 * Implements validation for file size (max 20MB) and formats (PDF, TXT, MD)
 * with animated drop target borders and clean feedback states.
 */
import { ref } from 'vue'
import { useChatStore } from '../stores/chatStore'

const chatStore = useChatStore()
const isDragging = ref(false)
const fileInput = ref(null)

const ALLOWED_EXTENSIONS = ['.pdf', '.txt', '.md']
const MAX_FILE_SIZE = 20 * 1024 * 1024 // 20 MB

const handleDragOver = (e) => {
  e.preventDefault()
  isDragging.value = true
}

const handleDragLeave = () => {
  isDragging.value = false
}

const triggerFileInput = () => {
  fileInput.value.click()
}

const handleFileChange = (e) => {
  const files = e.target.files
  if (files && files.length > 0) {
    processFile(files[0])
  }
}

const handleDrop = (e) => {
  e.preventDefault()
  isDragging.value = false
  const files = e.dataTransfer.files
  if (files && files.length > 0) {
    processFile(files[0])
  }
}

const processFile = (file) => {
  const extension = '.' + file.name.split('.').pop().toLowerCase()
  
  if (!ALLOWED_EXTENSIONS.includes(extension)) {
    chatStore.error = `Unsupported file type. Allowed formats: ${ALLOWED_EXTENSIONS.join(', ')}`
    return
  }
  
  if (file.size > MAX_FILE_SIZE) {
    chatStore.error = `File is too large. Maximum size allowed is 20MB.`
    return
  }
  
  chatStore.uploadFile(file)
}
</script>

<template>
  <div
    class="dropzone-container"
    :class="{ 'dragging': isDragging, 'uploading': chatStore.isUploading }"
    @dragover="handleDragOver"
    @dragleave="handleDragLeave"
    @drop="handleDrop"
    @click="triggerFileInput"
  >
    <input
      type="file"
      ref="fileInput"
      class="hidden"
      accept=".pdf,.txt,.md"
      @change="handleFileChange"
      :disabled="chatStore.isUploading"
    />

    <div class="dropzone-content">
      <!-- Upload Icon with Micro-animation -->
      <div class="icon-circle">
        <svg
          class="upload-icon"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="1.5"
            d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
          />
        </svg>
      </div>

      <div class="text-block" v-if="!chatStore.isUploading">
        <p class="main-instruction">
          Drag & drop file or <span class="highlight">browse</span>
        </p>
        <p class="sub-instruction">PDF, TXT, or MD up to 20MB</p>
      </div>

      <div class="text-block" v-else>
        <p class="main-instruction uploading-text">Ingesting document...</p>
        <div class="progress-bar-container">
          <div class="progress-bar-fill"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dropzone-container {
  border: 1px dashed rgba(255, 255, 255, 0.15);
  background: #171717;
  border-radius: 12px;
  padding: 1.5rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
}

.dropzone-container:hover {
  border-color: #8C7CF5;
  background: rgba(255, 255, 255, 0.02);
}

.dropzone-container.dragging {
  border-color: #C864D8;
  background: rgba(255, 255, 255, 0.04);
  transform: scale(0.99);
}

.dropzone-container.uploading {
  pointer-events: none;
  border-color: rgba(255, 255, 255, 0.08);
  background: #171717;
}

.dropzone-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.75rem;
}

.icon-circle {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  background: #212121;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(255, 255, 255, 0.05);
  transition: all 0.3s ease;
}

.dropzone-container:hover .icon-circle {
  background: rgba(255, 255, 255, 0.04);
  border-color: #8C7CF5;
}

.upload-icon {
  width: 20px;
  height: 20px;
  color: #8E8E8E;
  transition: color 0.3s ease;
}

.dropzone-container:hover .upload-icon {
  color: #8C7CF5;
}

.main-instruction {
  font-size: 0.875rem;
  color: #E2E4E9;
  font-weight: 500;
}

.highlight {
  color: #8C7CF5;
  text-decoration: underline;
}

.sub-instruction {
  font-size: 0.75rem;
  color: #8B90A0;
  margin-top: 0.25rem;
}

/* Upload Progress Loading Animation */
.uploading-text {
  color: #8C7CF5;
}

.progress-bar-container {
  width: 140px;
  height: 4px;
  background: #212121;
  border-radius: 99px;
  overflow: hidden;
  margin-top: 0.5rem;
}

.progress-bar-fill {
  height: 100%;
  width: 40%;
  background: linear-gradient(90deg, #7C6CF0, #C864D8);
  border-radius: 99px;
  animation: progress-pulse 1.8s ease-in-out infinite;
}

@keyframes progress-pulse {
  0% {
    transform: translateX(-100%);
  }
  50% {
    transform: translateX(150%);
  }
  100% {
    transform: translateX(-100%);
  }
}
</style>
