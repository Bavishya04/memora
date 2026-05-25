import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import AddMemoryPage from './pages/AddMemoryPage'
import SearchResultsPage from './pages/SearchResultsPage'
import MemoryGraphPage from './pages/MemoryGraphPage'
import SmartPlannerPage from './pages/SmartPlannerPage'
import MoodInsightsPage from './pages/MoodInsightsPage'
import ChatbotPage from './pages/ChatbotPage'
import SettingsPage from './pages/SettingsPage'
import ProtectedRoute from './components/ProtectedRoute'

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <DashboardPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/add-memory"
          element={
            <ProtectedRoute>
              <AddMemoryPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/search"
          element={
            <ProtectedRoute>
              <SearchResultsPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/memory-graph"
          element={
            <ProtectedRoute>
              <MemoryGraphPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/smart-planner"
          element={
            <ProtectedRoute>
              <SmartPlannerPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/mood-insights"
          element={
            <ProtectedRoute>
              <MoodInsightsPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/chatbot"
          element={
            <ProtectedRoute>
              <ChatbotPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/settings"
          element={
            <ProtectedRoute>
              <SettingsPage />
            </ProtectedRoute>
          }
        />
        <Route path="/" element={<Navigate to="/login" replace />} />
      </Routes>
    </Router>
  )
}

export default App
