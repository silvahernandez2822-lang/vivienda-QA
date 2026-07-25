import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'

import { AppLayout } from '@/components/layout/AppLayout'
import LoginPage from '@/features/auth/LoginPage'
import { ProtectedRoute } from '@/features/auth/ProtectedRoute'
import InboxPage from '@/features/workspace/InboxPage'
import LeadWorkspacePage from '@/features/lead-360/LeadWorkspacePage'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      staleTime: 15_000,
    },
  },
})

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />

          <Route
            path="/inbox"
            element={
              <ProtectedRoute>
                <AppLayout>
                  <InboxPage />
                </AppLayout>
              </ProtectedRoute>
            }
          />

          <Route
            path="/leads/:id/workspace"
            element={
              <ProtectedRoute>
                <AppLayout>
                  <LeadWorkspacePage />
                </AppLayout>
              </ProtectedRoute>
            }
          />

          <Route path="/" element={<Navigate to="/inbox" replace />} />
          <Route path="*" element={<Navigate to="/inbox" replace />} />
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  )
}

export default App
