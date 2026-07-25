import { ChatLauncher } from '@/chat/ChatLauncher'
import { ChatPanel } from '@/chat/ChatPanel'

/** Mounted once at the app root so a single conversation persists across
 * route changes (the visitor can browse projects while chatting). */
export function ChatWidget() {
  return (
    <>
      <ChatLauncher />
      <ChatPanel />
    </>
  )
}
