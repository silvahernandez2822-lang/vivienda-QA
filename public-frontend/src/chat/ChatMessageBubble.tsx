import { AlertCircle, CheckCheck, Clock } from 'lucide-react'
import { motion } from 'framer-motion'

import { ChatAvatar } from '@/chat/ChatAvatar'
import type { LocalChatMessage } from '@/types/domain'
import { cn } from '@/utils/cn'
import { formatChatTime } from '@/utils/formatters'

function ReceiptIcon({ status }: { status: LocalChatMessage['status'] }) {
  if (status === 'sending') return <Clock className="h-3 w-3 text-muted-foreground" />
  if (status === 'error') return <AlertCircle className="h-3 w-3 text-destructive" />
  if (status === 'read') return <CheckCheck className="h-3 w-3 text-primary" />
  return <CheckCheck className="h-3 w-3 text-muted-foreground" />
}

export function ChatMessageBubble({
  message,
  onRetry,
}: {
  message: LocalChatMessage
  onRetry?: () => void
}) {
  if (message.role === 'system') {
    return (
      <motion.div
        initial={{ opacity: 0, y: 6 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex justify-center px-4 py-1"
      >
        <span className="max-w-[85%] rounded-full bg-warning/10 px-4 py-2 text-center text-xs font-medium text-warning">
          {message.content}
        </span>
      </motion.div>
    )
  }

  const isUser = message.role === 'user'

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className={cn('flex items-end gap-2', isUser ? 'justify-end' : 'justify-start')}
    >
      {!isUser && <ChatAvatar size="sm" />}

      <div className={cn('flex max-w-[78%] flex-col gap-1', isUser && 'items-end')}>
        <button
          type="button"
          disabled={message.status !== 'error'}
          onClick={onRetry}
          className={cn(
            'relative rounded-2xl px-4 py-2.5 text-left text-sm leading-relaxed shadow-sm',
            isUser
              ? 'bubble-tail-out rounded-br-md bg-bubble-out text-bubble-out-foreground'
              : 'bubble-tail-in rounded-bl-md bg-bubble-in text-bubble-in-foreground',
            message.status === 'error' && 'cursor-pointer border border-destructive/40',
          )}
        >
          <span className="whitespace-pre-wrap break-words">{message.content}</span>
        </button>

        <div className={cn('flex items-center gap-1 px-1 text-[11px] text-muted-foreground', isUser && 'flex-row-reverse')}>
          <span>{formatChatTime(message.sentAt)}</span>
          {isUser && (
            <span className={cn(message.status === 'read' ? 'text-primary' : '')}>
              <ReceiptIcon status={message.status} />
            </span>
          )}
          {message.status === 'error' && (
            <button type="button" onClick={onRetry} className="font-medium text-destructive hover:underline">
              Reintentar
            </button>
          )}
        </div>
      </div>
    </motion.div>
  )
}
