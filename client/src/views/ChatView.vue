<script setup lang="ts">
import ChatContainer from '@/components/chat/ChatContainer.vue'
import ChatInput from '@/components/chat/ChatInput.vue'
import { useChat } from '@/composables/useChat'

const { sendMessage, interruptChat } = useChat()
</script>

<template>
  <div class="h-full flex flex-col">
    <ChatContainer />
    <ChatInput @send="sendMessage" @interrupt="interruptChat" />
  </div>
</template>
