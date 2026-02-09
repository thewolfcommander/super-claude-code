export interface WsClientMessage {
  type: string
  payload: Record<string, unknown>
  requestId: string
}

export interface WsServerMessage {
  type: string
  payload: Record<string, unknown>
  requestId?: string
  sessionId: string
  timestamp: string
}

export type ConnectionState = 'connecting' | 'connected' | 'disconnected' | 'reconnecting'

export interface WsMessageHandler {
  (message: WsServerMessage): void
}
