<script setup>
/**
 * App.vue — Root application shell
 *
 * Phase 0: minimal shell confirming the Vue app boots.
 * Phase 6+ will add the sidebar, chat panel, and KB manager layout.
 */
</script>

<template>
  <div class="app-shell">
    <!-- Gradient orb — signature brand element -->
    <div class="orb-container">
      <div class="orb" aria-hidden="true"></div>
    </div>

    <!-- Hero greeting (idle state) -->
    <main class="hero">
      <h1 class="hero-title">
        Welcome to
        <span class="brand-gradient-text">DocuMind</span>
      </h1>
      <p class="hero-subtitle">
        Your grounded knowledge assistant — answers only from your documents,
        with source citations you can trust.
      </p>
      <div class="status-badge">
        <span class="status-dot"></span>
        Backend connected
      </div>
    </main>
  </div>
</template>

<style scoped>
.app-shell {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 2rem;
  position: relative;
  overflow: hidden;
}

/* ── Gradient Orb ── */
.orb-container {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  z-index: 0;
  pointer-events: none;
}

.orb {
  width: 280px;
  height: 280px;
  border-radius: 50%;
  background: linear-gradient(135deg, #7C6CF0, #C864D8, #F0708F);
  opacity: 0.15;
  filter: blur(80px);
  animation: orb-pulse 6s ease-in-out infinite;
}

@keyframes orb-pulse {
  0%, 100% {
    transform: scale(1);
    opacity: 0.15;
  }
  50% {
    transform: scale(1.15);
    opacity: 0.22;
  }
}

/* ── Hero ── */
.hero {
  position: relative;
  z-index: 1;
  text-align: center;
  max-width: 560px;
}

.hero-title {
  font-size: 2.25rem;
  font-weight: 700;
  line-height: 1.2;
  margin-bottom: 1rem;
  color: #F2F3F7;
}

.hero-subtitle {
  font-size: 1rem;
  color: #8B90A0;
  line-height: 1.6;
  margin-bottom: 2rem;
}

/* ── Status Badge ── */
.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: #12151F;
  border: 1px solid #242836;
  border-radius: 9999px;
  font-size: 0.8125rem;
  color: #8B90A0;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #3FCF8E;
  box-shadow: 0 0 6px rgba(63, 207, 142, 0.5);
}

/* ── Reduced motion ── */
@media (prefers-reduced-motion: reduce) {
  .orb {
    animation: none;
    opacity: 0.15;
  }
}
</style>
