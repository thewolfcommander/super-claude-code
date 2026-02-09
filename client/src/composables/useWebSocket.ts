import { ref, onUnmounted } from 'vue'
import type { ConnectionState, WsClientMessage, WsServerMessage, WsMessageHandler } from '@/types/websocket'

const WS_URL = `${window.location.protocol === 'https:' ? 'wss:' : 'ws:'}//${window.location.host}/ws/chat`

export function useWebSocket() {
  const connectionState = ref<ConnectionState>('disconnected')
  const lastError = ref<string | null>(null)

  let ws: WebSocket | null = null
  let reconnectTimer: ReturnType<typeof setTimeout> | null = null
  let reconnectAttempts = 0
  const maxReconnectAttempts = 10
  const handlers = new Set<WsMessageHandler>()
  let pingInterval: ReturnType<typeof setInterval> | null = null

  function connect() {
    if (ws && (ws.readyState === WebSocket.OPEN || ws.readyState === WebSocket.CONNECTING)) {
      return
    }

    connectionState.value = reconnectAttempts > 0 ? 'reconnecting' : 'connecting'
    lastError.value = null

    ws = new WebSocket(WS_URL)

    ws.onopen = () => {
      connectionState.value = 'connected'
      reconnectAttempts = 0
      startPing()
    }

    ws.onmessage = (event) => {
      try {
        const message: WsServerMessage = JSON.parse(event.data)
        handlers.forEach((handler) => handler(message))
      } catch (e) {
        console.error('Failed to parse WebSocket message:', e)
      }
    }

    ws.onerror = (event) => {
      lastError.value = 'WebSocket connection error'
      console.error('WebSocket error:', event)
    }

    ws.onclose = () => {
      connectionState.value = 'disconnected'
      stopPing()
      scheduleReconnect()
    }
  }

  function disconnect() {
    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
      reconnectTimer = null
    }
    stopPing()
    reconnectAttempts = maxReconnectAttempts // Prevent auto-reconnect
    if (ws) {
      ws.close()
      ws = null
    }
    connectionState.value = 'disconnected'
  }

  function send(message: WsClientMessage) {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(message))
    } else {
      console.warn('WebSocket not connected, cannot send message')
    }
  }

  function onMessage(handler: WsMessageHandler) {
    handlers.add(handler)
    return () => handlers.delete(handler)
  }

  function scheduleReconnect() {
    if (reconnectAttempts >= maxReconnectAttempts) return

    const delay = Math.min(1000 * Math.pow(2, reconnectAttempts), 30000)
    reconnectAttempts++

    reconnectTimer = setTimeout(() => {
      connect()
    }, delay)
  }

  function startPing() {
    pingInterval = setInterval(() => {
      send({ type: 'ping', payload: {}, requestId: '' })
    }, 30000)
  }

  function stopPing() {
    if (pingInterval) {
      clearInterval(pingInterval)
      pingInterval = null
    }
  }

  function generateRequestId(): string {
    return crypto.randomUUID()
  }

  onUnmounted(() => {
    disconnect()
  })

  return {
    connectionState,
    lastError,
    connect,
    disconnect,
    send,
    onMessage,
    generateRequestId,
  }
}
