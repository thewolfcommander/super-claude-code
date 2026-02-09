import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { ChatMessage, ContentBlock, TextBlock, ToolUseBlock, ToolResultBlock, ThinkingBlock } from '@/types/chat'
import type { WsServerMessage } from '@/types/websocket'

export const useChatStore = defineStore('chat', () => {
  const messages = ref<ChatMessage[]>([])
  const isStreaming = ref(false)
  const activeSessionId = ref<string | null>(null)
  const totalCostUsd = ref(0)

  const lastMessage = computed(() =>
    messages.value.length > 0 ? messages.value[messages.value.length - 1] : null
  )

  function addUserMessage(text: string) {
    messages.value.push({
      id: crypto.randomUUID(),
      role: 'user',
      content: [{ type: 'text', text }],
      timestamp: new Date().toISOString(),
    })
  }

  function setStreaming(value: boolean) {
    isStreaming.value = value
  }

  function handleServerMessage(msg: WsServerMessage) {
    const { type, payload, sessionId } = msg

    // Track active session
    if (sessionId && !activeSessionId.value) {
      activeSessionId.value = sessionId
    }

    switch (type) {
      case 'session.init':
        activeSessionId.value = payload.sessionId as string
        break

      case 'assistant.text': {
        const text = (payload.text as string) || ''
        _appendOrCreateAssistantBlock({ type: 'text', text })
        break
      }

      case 'assistant.thinking': {
        _appendOrCreateAssistantBlock({
          type: 'thinking',
          thinking: payload.thinking as string,
        })
        break
      }

      case 'tool.use': {
        _appendOrCreateAssistantBlock({
          type: 'tool_use',
          toolUseId: payload.toolUseId as string,
          toolName: payload.toolName as string,
          input: payload.input as Record<string, unknown>,
        })
        break
      }

      case 'tool.result': {
        _appendOrCreateAssistantBlock({
          type: 'tool_result',
          toolUseId: payload.toolUseId as string,
          content: typeof payload.content === 'string' ? payload.content : JSON.stringify(payload.content),
          isError: payload.isError as boolean,
        })
        break
      }

      case 'chat.result': {
        isStreaming.value = false
        if (payload.totalCostUsd) {
          totalCostUsd.value = payload.totalCostUsd as number
        }
        // Mark last assistant message as done streaming
        const last = _getLastAssistantMessage()
        if (last) {
          last.isStreaming = false
          last.costUsd = payload.totalCostUsd as number | undefined
        }
        break
      }

      case 'error': {
        isStreaming.value = false
        messages.value.push({
          id: crypto.randomUUID(),
          role: 'system',
          content: [{ type: 'text', text: `Error: ${payload.message}` }],
          timestamp: new Date().toISOString(),
        })
        break
      }

      case 'chat.interrupted': {
        isStreaming.value = false
        break
      }
    }
  }

  function _getLastAssistantMessage(): ChatMessage | null {
    for (let i = messages.value.length - 1; i >= 0; i--) {
      if (messages.value[i].role === 'assistant') {
        return messages.value[i]
      }
    }
    return null
  }

  function _appendOrCreateAssistantBlock(block: ContentBlock) {
    const last = _getLastAssistantMessage()
    if (last && last.isStreaming) {
      last.content.push(block)
    } else {
      messages.value.push({
        id: crypto.randomUUID(),
        role: 'assistant',
        content: [block],
        timestamp: new Date().toISOString(),
        isStreaming: true,
      })
    }
  }

  function clearMessages() {
    messages.value = []
    activeSessionId.value = null
    totalCostUsd.value = 0
  }

  function setActiveSession(sessionId: string | null) {
    activeSessionId.value = sessionId
  }

  return {
    messages,
    isStreaming,
    activeSessionId,
    totalCostUsd,
    lastMessage,
    addUserMessage,
    setStreaming,
    handleServerMessage,
    clearMessages,
    setActiveSession,
  }
})
