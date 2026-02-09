import { useChatStore } from '@/stores/chat'
import { useSettingsStore } from '@/stores/settings'
import { useWebSocket } from './useWebSocket'
import type { WsServerMessage } from '@/types/websocket'

export function useChat() {
  const chatStore = useChatStore()
  const settingsStore = useSettingsStore()
  const { send, onMessage, generateRequestId, connectionState } = useWebSocket()

  function sendMessage(prompt: string) {
    const requestId = generateRequestId()

    // Add user message to store
    chatStore.addUserMessage(prompt)
    chatStore.setStreaming(true)

    send({
      type: 'chat.send',
      payload: {
        prompt,
        sessionId: chatStore.activeSessionId,
        projectDir: settingsStore.projectDir,
        model: settingsStore.model,
        permissionMode: settingsStore.permissionMode,
        systemPrompt: settingsStore.systemPrompt || undefined,
        allowedTools: settingsStore.allowedTools.length > 0 ? settingsStore.allowedTools : undefined,
        maxTurns: undefined,
        maxBudgetUsd: settingsStore.maxBudgetUsd || undefined,
      },
      requestId,
    })
  }

  function interruptChat() {
    if (chatStore.activeSessionId) {
      send({
        type: 'chat.interrupt',
        payload: { session_id: chatStore.activeSessionId },
        requestId: generateRequestId(),
      })
    }
    chatStore.setStreaming(false)
  }

  function resumeSession(sessionId: string, prompt: string) {
    const requestId = generateRequestId()
    chatStore.setStreaming(true)

    send({
      type: 'session.resume',
      payload: {
        sessionId,
        prompt,
        forkSession: false,
      },
      requestId,
    })
  }

  // Register message handler
  onMessage((message: WsServerMessage) => {
    chatStore.handleServerMessage(message)
  })

  return {
    sendMessage,
    interruptChat,
    resumeSession,
    connectionState,
  }
}
