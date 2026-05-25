import { useNavigate, useSearchParams } from 'react-router-dom'
import { useEffect, useState } from 'react'
import Sidebar from '../components/Sidebar'
import Navbar from '../components/Navbar'

// Countdown Timer Component with live update
const CountdownTimer = ({ reminderDate, isDueSoon }) => {
  const [timeLeft, setTimeLeft] = useState('')

  useEffect(() => {
    const updateCountdown = () => {
      const now = new Date()
      const reminder = new Date(reminderDate)
      const diff = reminder - now

      if (diff <= 0) {
        setTimeLeft('NOW!')
        return
      }

      const hours = Math.floor(diff / (1000 * 60 * 60))
      const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60))
      const seconds = Math.floor((diff % (1000 * 60)) / 1000)

      if (hours > 0) {
        setTimeLeft(`${hours}h ${minutes}m`)
      } else if (minutes > 0) {
        setTimeLeft(`${minutes}m ${seconds}s`)
      } else {
        setTimeLeft(`${seconds}s`)
      }
    }

    updateCountdown()
    const interval = setInterval(updateCountdown, 1000) // Update every second

    return () => clearInterval(interval)
  }, [reminderDate])

  return (
    <div className={`text-3xl font-bold ${isDueSoon ? 'text-red-400' : 'text-accent-gold'} text-center`}>
      {timeLeft}
    </div>
  )
}

const DashboardPage = () => {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const [user, setUser] = useState(null)
  const [memories, setMemories] = useState([])
  const [searchResults, setSearchResults] = useState([])
  const [upcomingReminders, setUpcomingReminders] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [remindersLoading, setRemindersLoading] = useState(true)
  
  const searchQuery = searchParams.get('q')

  useEffect(() => {
    const userData = localStorage.getItem('user')
    if (userData) {
      setUser(JSON.parse(userData))
    }
  }, [])

  useEffect(() => {
    if (searchQuery) {
      performSearch(searchQuery)
    } else {
      fetchMemories()
      fetchUpcomingReminders()
    }
  }, [searchQuery])

  // Update countdown timer every 10 seconds for live countdown
  useEffect(() => {
    if (!searchQuery) {
      fetchUpcomingReminders()
    }
    
    const interval = setInterval(() => {
      if (!searchQuery) {
        fetchUpcomingReminders()
      }
    }, 10000) // Update every 10 seconds for live countdown

    return () => clearInterval(interval)
  }, [searchQuery])

  const fetchUpcomingReminders = async () => {
    try {
      setRemindersLoading(true)
      const token = localStorage.getItem('token')
      if (!token) return

      const response = await fetch('http://localhost:8000/upcoming-reminders?hours_ahead=24', {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (!response.ok) {
        throw new Error('Failed to fetch reminders')
      }

      const data = await response.json()
      setUpcomingReminders(data.reminders || [])
    } catch (err) {
      console.error('Error fetching reminders:', err)
      setUpcomingReminders([])
    } finally {
      setRemindersLoading(false)
    }
  }

  const fetchMemories = async () => {
    try {
      setLoading(true)
      setError('')
      const token = localStorage.getItem('token')
      if (!token) {
        setError('Authentication token not found')
        navigate('/login')
        return
      }

      const response = await fetch('http://localhost:8000/memories', {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Failed to fetch memories')
      }

      const data = await response.json()
      setMemories(data)
    } catch (err) {
      console.error('Error fetching memories:', err)
      // Don't show error for empty state - it's normal to have no memories
      if (err.message !== 'Failed to fetch memories') {
        setError(err.message)
      }
    } finally {
      setLoading(false)
    }
  }

  const performSearch = async (query) => {
    try {
      setLoading(true)
      setError('')
      const token = localStorage.getItem('token')
      if (!token) {
        setError('Authentication token not found')
        navigate('/login')
        return
      }

      const response = await fetch(
        `http://localhost:8000/search?q=${encodeURIComponent(query)}&top_k=20`,
        {
          method: 'GET',
          headers: {
            'Authorization': `Bearer ${token}`,
          },
        }
      )

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Search failed')
      }

      const data = await response.json()
      setSearchResults(data.results || [])
    } catch (err) {
      console.error('Error searching memories:', err)
      setError(err.message)
      setSearchResults([])
    } finally {
      setLoading(false)
    }
  }

  const deleteMemory = async (id) => {
    if (!window.confirm('Are you sure you want to delete this memory?')) return

    try {
      const token = localStorage.getItem('token')
      const response = await fetch(`http://localhost:8000/delete-memory/${id}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (!response.ok) {
        throw new Error('Failed to delete memory')
      }

      setMemories(memories.filter(m => m.id !== id))
    } catch (err) {
      console.error('Error deleting memory:', err)
      alert('Failed to delete memory')
    }
  }

  const getImportanceColor = (importance) => {
    switch (importance) {
      case 5:
        return 'text-red-500'
      case 4:
        return 'text-orange-500'
      case 3:
        return 'text-yellow-500'
      case 2:
        return 'text-blue-500'
      default:
        return 'text-gray-500'
    }
  }

  const getCategoryBadgeColor = (category) => {
    const colors = {
      'Work': 'bg-blue-900 text-blue-200',
      'Personal': 'bg-pink-900 text-pink-200',
      'Learning': 'bg-purple-900 text-purple-200',
      'Ideas': 'bg-green-900 text-green-200',
      'Health': 'bg-red-900 text-red-200',
      'Relationships': 'bg-indigo-900 text-indigo-200',
      'General': 'bg-gray-700 text-gray-200',
    }
    return colors[category] || colors['General']
  }

  return (
    <div className="min-h-screen bg-dark-bg">
      {/* Navbar */}
      <Navbar currentQuery={searchQuery} />

      <div className="flex pt-20">
        {/* Sidebar */}
        <Sidebar />

        {/* Main Content */}
        <div className="flex-1 ml-64 p-8">
          {/* Header */}
          <div className="flex justify-between items-center mb-8">
            <div>
              {searchQuery ? (
                <>
                  <h1 className="text-4xl font-bold gradient-gold mb-2">
                    Search Results
                  </h1>
                  <p className="text-gray-400">
                    Found <span className="text-accent-gold font-semibold">{searchResults.length}</span> {searchResults.length === 1 ? 'memory' : 'memories'} for "<span className="text-accent-gold">{searchQuery}</span>"
                  </p>
                </>
              ) : (
                <>
                  <h1 className="text-4xl font-bold gradient-gold mb-2">Dashboard</h1>
                  {user && (
                    <p className="text-gray-400">Welcome back, <span className="text-white font-semibold">{user.name}</span>!</p>
                  )}
                </>
              )}
            </div>
          </div>

          {/* Error Message */}
          {error && (
            <div className="bg-red-900 border border-red-700 text-red-100 px-4 py-3 rounded-lg mb-6">
              {error}
            </div>
          )}

          {/* Quick Stats - Only show when not searching */}
          {!searchQuery && (
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-12">
              <div className="bg-dark-card border border-gray-700 rounded-lg p-6 hover:border-accent-gold transition-colors">
                <div className="text-3xl mb-2">💾</div>
                <div className="text-gray-400 text-sm">Total Memories</div>
                <div className="text-2xl font-bold text-white text-accent-gold">{memories.length}</div>
              </div>

              <div className="bg-dark-card border border-gray-700 rounded-lg p-6 hover:border-accent-gold transition-colors">
                <div className="text-3xl mb-2">⭐</div>
                <div className="text-gray-400 text-sm">High Priority</div>
                <div className="text-2xl font-bold text-white text-accent-gold">{memories.filter(m => m.importance >= 4).length}</div>
              </div>

              <div className="bg-dark-card border border-gray-700 rounded-lg p-6 hover:border-accent-gold transition-colors">
                <div className="text-3xl mb-2">📂</div>
                <div className="text-gray-400 text-sm">Categories</div>
                <div className="text-2xl font-bold text-white text-accent-gold">{new Set(memories.map(m => m.category)).size}</div>
              </div>

              <div className="bg-dark-card border border-gray-700 rounded-lg p-6 hover:border-accent-gold transition-colors">
                <div className="text-3xl mb-2">🔥</div>
                <div className="text-gray-400 text-sm">Total Accesses</div>
                <div className="text-2xl font-bold text-white text-accent-gold">{memories.reduce((sum, m) => sum + m.access_count, 0)}</div>
              </div>
            </div>
          )}

          {/* Upcoming Reminders Section - Only show when not searching */}
          {!searchQuery && (
            <div className="mb-12">
              <h2 className="text-2xl font-bold text-white mb-6 flex items-center gap-2">
                <span>🔔 Upcoming Reminders</span>
                {upcomingReminders.length > 0 && (
                  <span className="text-sm bg-accent-gold text-dark-bg px-3 py-1 rounded-full font-semibold">
                    {upcomingReminders.length}
                  </span>
                )}
              </h2>

              {!remindersLoading && upcomingReminders.length === 0 ? (
                <div className="bg-dark-card border border-dashed border-gray-600 rounded-lg p-8 text-center">
                  <div className="text-5xl mb-4">⏰</div>
                  <h3 className="text-lg font-bold text-white mb-2">No upcoming reminders</h3>
                  <p className="text-gray-400 mb-4">Add a reminder to your memories to see them here</p>
                  <button
                    onClick={() => navigate('/add-memory')}
                    className="text-accent-gold hover:text-yellow-500 transition-colors font-semibold text-sm"
                  >
                    Create Memory with Reminder →
                  </button>
                </div>
              ) : remindersLoading ? (
                <div className="text-center text-gray-400 py-8">
                  <p>Loading reminders...</p>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {upcomingReminders.map((reminder) => (
                    <div
                      key={reminder.id}
                      className={`rounded-lg p-6 border-l-4 transition-all duration-300 ${
                        reminder.is_due_soon
                          ? 'bg-red-900/20 border-l-red-500 border border-red-700'
                          : 'bg-dark-card border-l-accent-gold border border-gray-700'
                      }`}
                    >
                      <div className="flex justify-between items-start gap-4">
                        <div className="flex-1">
                          <h3 className="text-lg font-bold text-white mb-1">
                            {reminder.title}
                          </h3>
                          <div className="flex gap-2 mb-3">
                            <span className={`text-xs font-semibold px-2 py-1 rounded ${getCategoryBadgeColor(reminder.category)}`}>
                              {reminder.category}
                            </span>
                            {reminder.is_due_soon && (
                              <span className="text-xs font-semibold px-2 py-1 rounded bg-red-900 text-red-200">
                                Due Soon!
                              </span>
                            )}
                          </div>
                          <p className="text-gray-400 text-sm">
                            📅 {new Date(reminder.reminder_date).toLocaleDateString()} at {new Date(reminder.reminder_date).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                          </p>
                        </div>
                        <div className="text-right">
                          <CountdownTimer reminderDate={reminder.reminder_date} isDueSoon={reminder.is_due_soon} />
                          <p className="text-xs text-gray-400 mt-1">until reminder</p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Memory Cards / Search Results Section */}
          <div>
            {/* Section Header */}
            <div className="flex justify-between items-center mb-6">
              {searchQuery ? (
                <h2 className="text-2xl font-bold text-white">Semantic Search Results</h2>
              ) : (
                <>
                  <h2 className="text-2xl font-bold text-white">Your Memories</h2>
                  <button
                    onClick={() => navigate('/add-memory')}
                    className="bg-gradient-to-r from-accent-gold to-yellow-500 text-dark-bg font-bold px-6 py-2 rounded-lg hover:from-yellow-500 hover:to-accent-gold transition-all duration-300 shadow-lg"
                  >
                    ➕ Add Memory
                  </button>
                </>
              )}
            </div>

            {/* Loading State */}
            {loading && (
              <div className="text-center text-gray-400 py-12">
                <p>{searchQuery ? 'Searching memories...' : 'Loading memories...'}</p>
              </div>
            )}

            {/* Search Results Display */}
            {!loading && searchQuery && (
              <>
                {searchResults.length === 0 ? (
                  <div className="bg-dark-card border border-dashed border-gray-600 rounded-lg p-12 text-center">
                    <div className="text-5xl mb-4">🔍</div>
                    <h3 className="text-xl font-bold text-white mb-2">No results found</h3>
                    <p className="text-gray-400 mb-6">Try searching with different keywords to find relevant memories</p>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {searchResults.map((memory) => (
                      <div
                        key={memory.id}
                        className="bg-dark-card border border-gray-700 rounded-lg p-6 hover:border-accent-gold transition-all duration-300 hover:shadow-lg hover:shadow-accent-gold/20 group"
                      >
                        {/* Header */}
                        <div className="flex justify-between items-start mb-3">
                          <div className="flex-1">
                            <h3 className="text-lg font-bold text-white group-hover:text-accent-gold transition-colors truncate">
                              {memory.title}
                            </h3>
                            <p className="text-xs text-gray-500">
                              {new Date(memory.timestamp).toLocaleDateString()}
                            </p>
                          </div>
                        </div>

                        {/* Similarity Score */}
                        <div className="mb-3">
                          <div className="flex justify-between items-center mb-2">
                            <span className="text-xs font-semibold text-gray-400">Similarity</span>
                            <span className="text-sm font-bold text-accent-gold">
                              {(memory.similarity_score * 100).toFixed(1)}%
                            </span>
                          </div>
                          <div className="w-full bg-gray-700 rounded-full h-2 overflow-hidden">
                            <div
                              className={`h-full transition-all duration-300 ${
                                memory.similarity_score >= 0.8
                                  ? 'bg-green-500'
                                  : memory.similarity_score >= 0.6
                                  ? 'bg-yellow-500'
                                  : memory.similarity_score >= 0.4
                                  ? 'bg-orange-500'
                                  : 'bg-gray-500'
                              }`}
                              style={{ width: `${memory.similarity_score * 100}%` }}
                            ></div>
                          </div>
                        </div>

                        {/* Badges */}
                        <div className="flex gap-2 mb-3">
                          <span className={`text-xs font-semibold px-2 py-1 rounded ${getCategoryBadgeColor(memory.category)}`}>
                            {memory.category}
                          </span>
                          {memory.mood && (
                            <span className="text-xs font-semibold px-2 py-1 rounded bg-gray-700 text-gray-200">
                              {memory.mood}
                            </span>
                          )}
                        </div>

                        {/* Content Preview */}
                        <p className="text-gray-300 text-sm mb-4 line-clamp-3">
                          {memory.content}
                        </p>

                        {/* Footer */}
                        <div className="flex justify-between items-center pt-4 border-t border-gray-600">
                          <div className="flex items-center gap-2">
                            <span className={`text-sm font-bold ${getImportanceColor(memory.importance)}`}>
                              {'⭐'.repeat(memory.importance)}
                            </span>
                          </div>
                          <button
                            onClick={() => navigate(`/memory/${memory.id}`)}
                            className="text-xs text-accent-gold hover:text-yellow-500 transition-colors font-semibold"
                          >
                            View →
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </>
            )}

            {/* Normal Memories Display */}
            {!loading && !searchQuery && (
              <>
                {memories.length === 0 ? (
                  <div className="bg-dark-card border border-dashed border-gray-600 rounded-lg p-12 text-center">
                    <div className="text-5xl mb-4">📝</div>
                    <h3 className="text-xl font-bold text-white mb-2">No memories yet</h3>
                    <p className="text-gray-400 mb-6">Start creating memories to see them here</p>
                    <button
                      onClick={() => navigate('/add-memory')}
                      className="bg-accent-gold text-dark-bg font-bold px-6 py-2 rounded-lg hover:bg-yellow-500 transition-colors"
                    >
                      Create First Memory
                    </button>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {memories.map((memory) => (
                      <div
                        key={memory.id}
                        className="bg-dark-card border border-gray-700 rounded-lg p-6 hover:border-accent-gold transition-all duration-300 hover:shadow-lg hover:shadow-accent-gold/20 group"
                      >
                        {/* Header */}
                        <div className="flex justify-between items-start mb-3">
                          <div className="flex-1">
                            <h3 className="text-lg font-bold text-white group-hover:text-accent-gold transition-colors truncate">
                              {memory.title}
                            </h3>
                            <p className="text-xs text-gray-500">
                              {new Date(memory.timestamp).toLocaleDateString()}
                            </p>
                          </div>
                          <div className="flex gap-2">
                            <button
                              onClick={() => navigate(`/edit-memory/${memory.id}`)}
                              className="text-gray-400 hover:text-accent-gold transition-colors opacity-0 group-hover:opacity-100"
                              title="Edit memory"
                            >
                              ✏️
                            </button>
                            <button
                              onClick={() => deleteMemory(memory.id)}
                              className="text-gray-400 hover:text-red-500 transition-colors opacity-0 group-hover:opacity-100"
                              title="Delete memory"
                            >
                              🗑️
                            </button>
                          </div>
                        </div>

                        {/* Badges */}
                        <div className="flex gap-2 mb-3">
                          <span className={`text-xs font-semibold px-2 py-1 rounded ${getCategoryBadgeColor(memory.category)}`}>
                            {memory.category}
                          </span>
                          {memory.mood && (
                            <span className="text-xs font-semibold px-2 py-1 rounded bg-gray-700 text-gray-200">
                              {memory.mood}
                            </span>
                          )}
                        </div>

                        {/* Content Preview */}
                        <p className="text-gray-300 text-sm mb-4 line-clamp-3">
                          {memory.content}
                        </p>

                        {/* Footer */}
                        <div className="flex justify-between items-center pt-4 border-t border-gray-600">
                          <div className="flex items-center gap-2">
                            <span className={`text-sm font-bold ${getImportanceColor(memory.importance)}`}>
                              {'⭐'.repeat(memory.importance)}
                            </span>
                          </div>
                          <span className="text-xs text-gray-500">
                            👁️ {memory.access_count} views
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default DashboardPage
