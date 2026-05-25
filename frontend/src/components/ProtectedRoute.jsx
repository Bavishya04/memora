import { Navigate } from 'react-router-dom'

const ProtectedRoute = ({ children }) => {
  const token = localStorage.getItem('token')
  const DEV_MODE = import.meta.env.VITE_DEV_MODE === 'true'

  // Allow access if token exists or in dev mode
  if (!token && !DEV_MODE) {
    return <Navigate to="/login" replace />
  }

  return children
}

export default ProtectedRoute
