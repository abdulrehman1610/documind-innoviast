/**
 * client.js — Axios instance + API endpoint helpers
 *
 * Stub for Phase 0. Full implementation in Phase 6.
 * All backend communication goes through this module;
 * Vue components must never call axios directly (Rules.md).
 */

import axios from 'axios'

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
})

/**
 * Health check — verify backend connectivity.
 * @returns {Promise<{status: string}>}
 */
export async function checkHealth() {
  const { data } = await apiClient.get('/health')
  return data
}

export default apiClient
