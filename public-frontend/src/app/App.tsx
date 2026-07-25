import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { QueryClientProvider } from '@tanstack/react-query'

import { queryClient } from '@/app/queryClient'
import { ChatProvider } from '@/chat/ChatProvider'
import { ChatWidget } from '@/chat/ChatWidget'
import { PublicLayout } from '@/layouts/PublicLayout'
import HomePage from '@/pages/HomePage'
import NotFoundPage from '@/pages/NotFoundPage'
import ProjectDetailPage from '@/pages/ProjectDetailPage'
import ProjectsPage from '@/pages/ProjectsPage'

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ChatProvider>
        <BrowserRouter>
          <PublicLayout>
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/proyectos" element={<ProjectsPage />} />
              <Route path="/proyectos/:slug" element={<ProjectDetailPage />} />
              <Route path="*" element={<NotFoundPage />} />
            </Routes>
          </PublicLayout>
          <ChatWidget />
        </BrowserRouter>
      </ChatProvider>
    </QueryClientProvider>
  )
}

export default App
