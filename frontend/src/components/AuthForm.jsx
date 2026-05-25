import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'

const AuthForm = ({ isLogin = true }) => {
  const navigate = useNavigate()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
  const DEV_MODE = import.meta.env.VITE_DEV_MODE === 'true'

  const handleDevModeBypass = () => {
    console.log('[DEV MODE] Bypassing authentication')
    // Create a mock user
    const mockUser = {
      id: 999,
      name: name || 'Dev User',
      email: email || 'dev@example.com',
      created_at: new Date().toISOString()
    }
    localStorage.setItem('token', 'dev-token-' + Date.now())
    localStorage.setItem('user', JSON.stringify(mockUser))
    navigate('/dashboard')
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      const endpoint = isLogin ? '/login' : '/register'
      console.log(`[${isLogin ? 'LOGIN' : 'REGISTER'}] Sending request to ${API_BASE_URL}${endpoint}`)
      
      const payload = isLogin 
        ? { email, password }
        : { name, email, password }
      
      const response = await axios.post(
        `${API_BASE_URL}${endpoint}`,
        payload,
        { headers: { 'Content-Type': 'application/json' } }
      )

      console.log(`[${isLogin ? 'LOGIN' : 'REGISTER'}] Success:`, response.data)

      if (response.data.access_token) {
        // Store JWT token in localStorage
        localStorage.setItem('token', response.data.access_token)
        localStorage.setItem('user', JSON.stringify(response.data.user))
        console.log(`[${isLogin ? 'LOGIN' : 'REGISTER'}] Token stored, redirecting to dashboard`)

        // Redirect to dashboard
        navigate('/dashboard')
      }
    } catch (err) {
      console.error(`[${isLogin ? 'LOGIN' : 'REGISTER'}] Error:`, err)
      
      let errorMessage = 'An unexpected error occurred. Please try again.'
      
      if (err.response) {
        // Server responded with error status
        errorMessage = err.response.data?.detail || 
                      err.response.data?.message || 
                      `Server error (${err.response.status}): ${err.response.statusText}`
      } else if (err.request) {
        // Request made but no response
        errorMessage = `Cannot reach server at ${API_BASE_URL}. Is the backend running?`
      } else if (err.message) {
        // Other axios errors
        errorMessage = err.message
      }
      
      console.error('Final error message:', errorMessage)
      setError(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-dark-bg px-4">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold gradient-gold mb-2">MEMORA</h1>
          <p className="text-gray-400 text-sm">Premium Personal Memory Assistant</p>
        </div>

        {/* Auth Card */}
        <div className="bg-dark-card border-2 border-accent-gold rounded-lg p-8 gold-glow">
          <h2 className="text-2xl font-bold text-white mb-6 text-center">
            {isLogin ? 'Welcome Back' : 'Create Account'}
          </h2>

          {error && (
            <div className="bg-red-500 bg-opacity-10 border border-red-500 text-red-400 px-4 py-3 rounded-lg mb-6 text-sm">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Name Input - Only for Registration */}
            {!isLogin && (
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">
                  Full Name
                </label>
                <input
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Your name"
                  required={!isLogin}
                  className="w-full bg-dark-bg border border-gray-600 text-white px-4 py-3 rounded-lg transition-all duration-200 focus:border-accent-gold focus:ring-2 focus:ring-accent-gold focus:ring-opacity-30"
                />
              </div>
            )}

            {/* Email Input */}
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Email Address
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="your@email.com"
                required
                className="w-full bg-dark-bg border border-gray-600 text-white px-4 py-3 rounded-lg transition-all duration-200 focus:border-accent-gold focus:ring-2 focus:ring-accent-gold focus:ring-opacity-30"
              />
            </div>

            {/* Password Input */}
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Password
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder={isLogin ? '••••••••' : 'Min. 8 characters'}
                required
                minLength={isLogin ? 1 : 8}
                className="w-full bg-dark-bg border border-gray-600 text-white px-4 py-3 rounded-lg transition-all duration-200 focus:border-accent-gold focus:ring-2 focus:ring-accent-gold focus:ring-opacity-30"
              />
              {!isLogin && (
                <p className="text-xs text-gray-400 mt-1">
                  Password must be at least 8 characters
                </p>
              )}
            </div>

            {/* Submit Button */}
            <button
              type="submit"
              disabled={loading}
              className="w-full bg-accent-gold hover:bg-accent-gold-dark text-dark-bg font-bold py-3 rounded-lg transition-all duration-200 btn-hover disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
            >
              {loading ? (
                <>
                  <span className="animate-spin">⏳</span>
                  {isLogin ? 'Logging in...' : 'Creating...'}
                </>
              ) : (
                isLogin ? 'Login' : 'Register'
              )}
            </button>
          </form>

          {/* Dev Mode Bypass Button */}
          {DEV_MODE && (
            <button
              type="button"
              onClick={handleDevModeBypass}
              className="w-full mt-4 bg-green-600 hover:bg-green-700 text-white font-bold py-2 rounded-lg transition-all duration-200 text-sm"
            >
              🔧 Dev Mode: Skip to Dashboard
            </button>
          )}

          {/* Toggle Link */}
          <p className="text-center text-gray-400 text-sm mt-6">
            {isLogin ? "Don't have an account? " : 'Already have an account? '}
            <a
              href={isLogin ? '/register' : '/login'}
              className="text-accent-gold hover:text-accent-gold-dark font-semibold transition-colors"
            >
              {isLogin ? 'Sign up' : 'Sign in'}
            </a>
          </p>
        </div>

        {/* Footer */}
        <p className="text-center text-gray-500 text-xs mt-8">
          © 2026 MEMORA. All rights reserved.
        </p>
      </div>
    </div>
  )
}

export default AuthForm
