import { useRef, useState } from 'react'
import type { KeyboardEvent } from 'react'
import { Send } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'

const MAX_HEIGHT_PX = 120

export function ChatInputBar({
  disabled,
  onSend,
}: {
  disabled?: boolean
  onSend: (text: string) => void
}) {
  const [value, setValue] = useState('')
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  function autoResize() {
    const el = textareaRef.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = `${Math.min(el.scrollHeight, MAX_HEIGHT_PX)}px`
  }

  function handleSend() {
    const trimmed = value.trim()
    if (!trimmed || disabled) return
    onSend(trimmed)
    setValue('')
    requestAnimationFrame(() => {
      if (textareaRef.current) textareaRef.current.style.height = 'auto'
    })
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="flex items-end gap-2 border-t border-border/60 bg-background p-3">
      <Textarea
        ref={textareaRef}
        rows={1}
        value={value}
        placeholder="Escribe tu mensaje..."
        disabled={disabled}
        onChange={(event) => {
          setValue(event.target.value)
          autoResize()
        }}
        onKeyDown={handleKeyDown}
        className="max-h-[120px] flex-1 rounded-3xl"
      />
      <Button
        type="button"
        size="icon"
        disabled={disabled || !value.trim()}
        onClick={handleSend}
        aria-label="Enviar mensaje"
        className="shrink-0"
      >
        <Send className="h-4 w-4" />
      </Button>
    </div>
  )
}
