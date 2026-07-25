import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react'
import type { ReactNode } from 'react'

import { getProblemMessage, isNetworkError } from '@/api/client'
import * as chatSession from '@/services/chatSession'
import type { ChatSessionState, LocalChatMessage } from '@/types/domain'
import { genId, withMinDelay } from '@/utils/id'

export interface ProjectContext {
  slug: string
  name: string
}

interface ChatContextValue {
  isOpen: boolean
  isConnecting: boolean
  isSending: boolean
  isOffline: boolean
  error: string | null
  messages: LocalChatMessage[]
  profileCompleteness: number
  reachedAdvisorStage: boolean
  activeProject: ProjectContext | null
  openChat: () => void
  closeChat: () => void
  toggleChat: () => void
  sendMessage: (text: string) => void
  retryLastMessage: () => void
  dismissError: () => void
  setActiveProject: (project: ProjectContext | null) => void
}

const ChatContext = createContext<ChatContextValue | null>(null)

const ADVISOR_STAGE_ANNOUNCEMENT =
  '🎉 ¡Buenas noticias! Con la información que me compartiste ya puedo conectarte con uno de nuestros asesores humanos, quien se pondrá en contacto contigo muy pronto para acompañarte en el resto del proceso.'

export function ChatProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<ChatSessionState>(() => chatSession.loadSession())
  const [isOpen, setIsOpen] = useState(false)
  const [isConnecting, setIsConnecting] = useState(false)
  const [isSending, setIsSending] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [isOffline, setIsOffline] = useState(typeof navigator !== 'undefined' ? !navigator.onLine : false)
  const [activeProject, setActiveProject] = useState<ProjectContext | null>(null)

  const lastFailedTextRef = useRef<string | null>(null)
  // Shared in-flight "start conversation" promise. Both `openChat` (which
  // pre-warms the conversation as soon as the panel opens) and `sendMessage`
  // (which needs a conversation id right away if the visitor types faster
  // than the greeting arrives) must await the *same* promise instead of
  // each kicking off their own `POST /public/chat/start/` — otherwise a
  // fast typist would create two separate Leads for one visit.
  const startPromiseRef = useRef<Promise<string | null> | null>(null)

  useEffect(() => {
    const goOnline = () => setIsOffline(false)
    const goOffline = () => setIsOffline(true)
    window.addEventListener('online', goOnline)
    window.addEventListener('offline', goOffline)
    return () => {
      window.removeEventListener('online', goOnline)
      window.removeEventListener('offline', goOffline)
    }
  }, [])

  useEffect(() => {
    chatSession.saveSession(session)
  }, [session])

  const ensureConversation = useCallback((): Promise<string | null> => {
    if (session.conversationId) return Promise.resolve(session.conversationId)
    if (startPromiseRef.current) return startPromiseRef.current

    setIsConnecting(true)
    setError(null)
    const promise = chatSession
      .startNewConversation(activeProject?.slug ?? null)
      .then((started) => {
        setSession(started)
        return started.conversationId
      })
      .catch((err: unknown) => {
        setError(getProblemMessage(err))
        return null
      })
      .finally(() => {
        setIsConnecting(false)
        startPromiseRef.current = null
      })

    startPromiseRef.current = promise
    return promise
  }, [session.conversationId, activeProject])

  const openChat = useCallback(() => {
    setIsOpen(true)
    void ensureConversation()
  }, [ensureConversation])

  const closeChat = useCallback(() => setIsOpen(false), [])
  const toggleChat = useCallback(() => {
    setIsOpen((prev) => {
      const next = !prev
      if (next) void ensureConversation()
      return next
    })
  }, [ensureConversation])

  const dismissError = useCallback(() => setError(null), [])

  const sendMessage = useCallback(
    (text: string) => {
      const trimmed = text.trim()
      if (!trimmed || isSending) return

      const send = async () => {
        setError(null)

        // Reuses the same in-flight promise `openChat` may have already
        // started (see `ensureConversation`) instead of racing it — a
        // visitor who types faster than the greeting arrives must still
        // only ever get one Lead/Conversation for the whole session.
        const conversationId = await ensureConversation()
        if (!conversationId) return // error already surfaced by ensureConversation

        const userMessage: LocalChatMessage = {
          id: genId(),
          role: 'user',
          content: trimmed,
          sentAt: new Date().toISOString(),
          status: 'sending',
        }
        setSession((prev) => ({ ...prev, messages: [...prev.messages, userMessage] }))
        setIsSending(true)
        lastFailedTextRef.current = null

        try {
          const result = await withMinDelay(chatSession.postMessage(conversationId, trimmed), 900)
          setSession((prev) => {
            const wasAdvisorStage = prev.reachedAdvisorStage
            const becameAdvisorStage = !wasAdvisorStage && result.reachedAdvisorStage
            const updatedMessages = prev.messages.map((message) =>
              message.id === userMessage.id ? { ...message, status: 'read' as const } : message,
            )
            const nextMessages: LocalChatMessage[] = [...updatedMessages, { ...result.botMessage, status: 'delivered' }]
            if (becameAdvisorStage) {
              nextMessages.push({
                id: genId(),
                role: 'system',
                content: ADVISOR_STAGE_ANNOUNCEMENT,
                sentAt: new Date().toISOString(),
                status: 'delivered',
              })
            }
            return {
              ...prev,
              messages: nextMessages,
              profileCompleteness: result.profileCompleteness,
              reachedAdvisorStage: result.reachedAdvisorStage,
            }
          })
        } catch (err) {
          lastFailedTextRef.current = trimmed
          setSession((prev) => ({
            ...prev,
            messages: prev.messages.map((message) =>
              message.id === userMessage.id ? { ...message, status: 'error' as const } : message,
            ),
          }))
          setError(isNetworkError(err) ? 'No pudimos enviar tu mensaje. Revisa tu conexión.' : getProblemMessage(err))
        } finally {
          setIsSending(false)
        }
      }

      void send()
    },
    [isSending, ensureConversation],
  )

  const retryLastMessage = useCallback(() => {
    const text = lastFailedTextRef.current
    if (!text) return
    setSession((prev) => ({ ...prev, messages: prev.messages.filter((message) => message.status !== 'error') }))
    sendMessage(text)
  }, [sendMessage])

  const value = useMemo<ChatContextValue>(
    () => ({
      isOpen,
      isConnecting,
      isSending,
      isOffline,
      error,
      messages: session.messages,
      profileCompleteness: session.profileCompleteness,
      reachedAdvisorStage: session.reachedAdvisorStage,
      activeProject,
      openChat,
      closeChat,
      toggleChat,
      sendMessage,
      retryLastMessage,
      dismissError,
      setActiveProject,
    }),
    [
      isOpen,
      isConnecting,
      isSending,
      isOffline,
      error,
      session.messages,
      session.profileCompleteness,
      session.reachedAdvisorStage,
      activeProject,
      openChat,
      closeChat,
      toggleChat,
      sendMessage,
      retryLastMessage,
      dismissError,
    ],
  )

  return <ChatContext.Provider value={value}>{children}</ChatContext.Provider>
}

export function useChatContext(): ChatContextValue {
  const ctx = useContext(ChatContext)
  if (!ctx) throw new Error('useChatContext must be used within a ChatProvider')
  return ctx
}
