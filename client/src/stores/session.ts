import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { SessionInfo, SessionCreate } from '@/types/session'
import { sessionService } from '@/services/sessionService'

export const useSessionStore = defineStore('session', () => {
  const sessions = ref<SessionInfo[]>([])
  const activeSession = ref<SessionInfo | null>(null)
  const isLoading = ref(false)
  const total = ref(0)

  async function fetchSessions(limit = 50, offset = 0) {
    isLoading.value = true
    try {
      const res = await sessionService.list(limit, offset)
      sessions.value = res.sessions
      total.value = res.total
    } catch (e) {
      console.error('Failed to fetch sessions:', e)
    } finally {
      isLoading.value = false
    }
  }

  async function createSession(data: SessionCreate) {
    isLoading.value = true
    try {
      const res = await sessionService.create(data)
      await fetchSessions()
      return res.sessionId
    } catch (e) {
      console.error('Failed to create session:', e)
      throw e
    } finally {
      isLoading.value = false
    }
  }

  async function deleteSession(sessionId: string) {
    try {
      await sessionService.delete(sessionId)
      sessions.value = sessions.value.filter((s) => s.session_id !== sessionId)
      if (activeSession.value?.session_id === sessionId) {
        activeSession.value = null
      }
    } catch (e) {
      console.error('Failed to delete session:', e)
    }
  }

  async function forkSession(sessionId: string) {
    try {
      const res = await sessionService.fork(sessionId)
      await fetchSessions()
      return res.newSessionId
    } catch (e) {
      console.error('Failed to fork session:', e)
      throw e
    }
  }

  function setActiveSession(session: SessionInfo | null) {
    activeSession.value = session
  }

  return {
    sessions,
    activeSession,
    isLoading,
    total,
    fetchSessions,
    createSession,
    deleteSession,
    forkSession,
    setActiveSession,
  }
})
