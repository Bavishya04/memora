import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useState } from 'react'

const Sidebar = () => {
  const location = useLocation()
  const navigate = useNavigate()
  const [isOpen, setIsOpen] = useState(true)
  const [searchQuery, setSearchQuery] = useState('')

  const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    navigate('/login')
  }

  const handleSearch = (e) => {
    e.preventDefault()
    if (searchQuery.trim()) {
      navigate(`/search?q=${encodeURIComponent(searchQuery)}`)
      setSearchQuery('')
    }
  }

  const navItems = [
    { path: '/dashboard', label: 'Dashboard', icon: '🏠' },
    { path: '/add-memory', label: 'Add Memory', icon: '➕' },
    { path: '/memory-graph', label: 'Memory Graph', icon: '📊' },
    { path: '/smart-planner', label: 'Smart Planner', icon: '📋' },
    { path: '/mood-insights', label: 'Mood Insights', icon: '😊' },
    { path: '/chatbot', label: 'Chatbot', icon: '🤖' },
    { path: '/settings', label: 'Settings', icon: '⚙️' },
  ]

  const isActive = (path) => location.pathname === path

  return (
    <div className={`fixed left-0 top-0 h-screen bg-dark-card border-r border-gray-700 transition-all duration-300 ${isOpen ? 'w-64' : 'w-20'} z-50 flex flex-col`}>
      {/* Header */}
      <div className="p-6 border-b border-gray-700 flex items-center justify-between">
        {isOpen && (
          <h1 className="text-2xl font-bold gradient-gold">MEMORA</h1>
        )}
        <button
          onClick={() => setIsOpen(!isOpen)}
          className="text-accent-gold hover:text-accent-gold-dark transition-colors p-2"
        >
          {isOpen ? '◀' : '▶'}
        </button>
      </div>

      {/* Search Bar */}
      {isOpen && (
        <div className="p-4 border-b border-gray-700">
          <form onSubmit={handleSearch}>
            <input
              type="text"
              placeholder="Search memories..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full bg-gray-800 border border-gray-600 text-white px-3 py-2 rounded-lg focus:outline-none focus:border-accent-gold transition-colors text-sm placeholder-gray-500"
            />
          </form>
        </div>
      )}

      {/* Navigation */}
      <nav className="p-4 space-y-2 flex-1 overflow-y-auto">
        {navItems.map((item) => (
          <Link
            key={item.path}
            to={item.path}
            className={`flex items-center space-x-4 px-4 py-3 rounded-lg transition-all duration-300 ${
              isActive(item.path)
                ? 'bg-accent-gold text-dark-bg font-semibold'
                : 'text-gray-400 hover:text-white hover:bg-gray-800'
            }`}
          >
            <span className="text-xl">{item.icon}</span>
            {isOpen && <span>{item.label}</span>}
          </Link>
        ))}
      </nav>

      {/* Logout Button */}
      <div className="p-4 border-t border-gray-700">
        <button
          onClick={handleLogout}
          className={`w-full flex items-center space-x-4 px-4 py-3 rounded-lg bg-red-900 text-red-100 hover:bg-red-800 transition-all duration-300 ${
            isOpen ? '' : 'justify-center'
          }`}
        >
          <span className="text-xl">🚪</span>
          {isOpen && <span>Logout</span>}
        </button>
      </div>
    </div>
  )
}

export default Sidebar
