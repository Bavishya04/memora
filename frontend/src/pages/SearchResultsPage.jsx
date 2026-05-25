import { useSearchParams, useNavigate } from 'react-router-dom'
import { useEffect, useState } from 'react'
import Sidebar from '../components/Sidebar'

const SearchResultsPage = () => {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const query = searchParams.get('q') || ''

  useEffect(() => {
    if (query.trim()) {
      performSearch(query)
    }
  }, [query])

  const performSearch = async (searchQuery) => {
    try {
      setLoading(true)
      setError('')
      const token = localStorage.getItem('token')
      if (!token) {
        navigate('/login')
        return
      }

      const response = await fetch(
        `http://localhost:8000/search?q=${encodeURIComponent(searchQuery)}&top_k=20`,
        {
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
      setResults(data.results || [])
    } catch (err) {
      console.error('Search error:', err)
      setError(err.message || 'Search failed')
    } finally {
      setLoading(false)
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

  const getSimilarityColor = (score) => {
    if (score >= 0.8) return 'text-green-400'
    if (score >= 0.6) return 'text-yellow-400'
    if (score >= 0.4) return 'text-orange-400'
    return 'text-gray-400'
  }

  return (
    <div className="min-h-screen bg-dark-bg flex">
      {/* Sidebar */}
      <Sidebar />

      {/* Main Content */}
      <div className="flex-1 ml-64 p-8">
        <div>
          <div className="mb-8">
            <h1 className="text-4xl font-bold gradient-gold mb-2">Search Results</h1>
            <p className="text-gray-400">
              {query && `Results for: `}
              <span className="text-white font-semibold">"{query}"</span>
            </p>
          </div>

          {error && (
            <div className="bg-red-900 border border-red-700 text-red-100 px-4 py-3 rounded-lg mb-6">
              {error}
            </div>
          )}

          {loading ? (
            <div className="text-center text-gray-400 py-12">
              <p>Searching memories...</p>
            </div>
          ) : results.length === 0 ? (
            <div className="bg-dark-card border border-dashed border-gray-600 rounded-lg p-12 text-center">
              <div className="text-5xl mb-4">🔍</div>
              <h3 className="text-xl font-bold text-white mb-2">No results found</h3>
              <p className="text-gray-400 mb-6">
                {query
                  ? "Try a different search query"
                  : "Enter a search query to find memories"}
              </p>
              <button
                onClick={() => navigate('/dashboard')}
                className="bg-accent-gold text-dark-bg font-bold px-6 py-2 rounded-lg hover:bg-yellow-500 transition-colors"
              >
                Back to Dashboard
              </button>
            </div>
          ) : (
            <div>
              <div className="mb-4 text-gray-400">
                Found {results.length} matching {results.length === 1 ? 'memory' : 'memories'}
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {results.map((result) => (
                  <div
                    key={result.id}
                    className="bg-dark-card border border-gray-700 rounded-lg p-6 hover:border-accent-gold transition-all duration-300 hover:shadow-lg hover:shadow-accent-gold/20 group"
                  >
                    {/* Header */}
                    <div className="mb-3">
                      <h3 className="text-lg font-bold text-white group-hover:text-accent-gold transition-colors truncate">
                        {result.title}
                      </h3>
                      <p className="text-xs text-gray-500">
                        {new Date(result.timestamp).toLocaleDateString()}
                      </p>
                    </div>

                    {/* Similarity Score */}
                    <div className="mb-3 p-2 bg-gray-800 rounded">
                      <p className="text-xs text-gray-400">Similarity</p>
                      <div className="flex items-center gap-2">
                        <div className="flex-1 h-2 bg-gray-700 rounded overflow-hidden">
                          <div
                            className="h-full bg-accent-gold transition-all"
                            style={{ width: `${result.similarity_score * 100}%` }}
                          ></div>
                        </div>
                        <span className={`text-sm font-bold ${getSimilarityColor(result.similarity_score)}`}>
                          {(result.similarity_score * 100).toFixed(0)}%
                        </span>
                      </div>
                    </div>

                    {/* Badges */}
                    <div className="flex gap-2 mb-3">
                      <span className={`text-xs font-semibold px-2 py-1 rounded ${getCategoryBadgeColor(result.category)}`}>
                        {result.category}
                      </span>
                      {result.mood && (
                        <span className="text-xs font-semibold px-2 py-1 rounded bg-gray-700 text-gray-200">
                          {result.mood}
                        </span>
                      )}
                    </div>

                    {/* Content Preview */}
                    <p className="text-gray-300 text-sm mb-4">
                      {result.preview}
                    </p>

                    {/* Footer */}
                    <div className="flex justify-between items-center pt-4 border-t border-gray-600">
                      <div className="flex items-center gap-2">
                        <span className={`text-sm font-bold ${getImportanceColor(result.importance)}`}>
                          {'⭐'.repeat(result.importance)}
                        </span>
                      </div>
                      <button
                        onClick={() => navigate(`/memory/${result.id}`)}
                        className="text-gray-400 hover:text-accent-gold transition-colors opacity-0 group-hover:opacity-100"
                        title="View full memory"
                      >
                        👁️ View
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default SearchResultsPage
