import { useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'

const Navbar = ({ onSearch, currentQuery }) => {
  const [searchInput, setSearchInput] = useState(currentQuery || '')
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()

  const handleSearch = (e) => {
    e.preventDefault()
    
    if (searchInput.trim() === '') {
      // Clear search - go back to normal dashboard
      navigate('/dashboard')
    } else {
      // Perform search
      navigate(`/dashboard?q=${encodeURIComponent(searchInput)}`)
    }
  }

  const handleClearSearch = () => {
    setSearchInput('')
    navigate('/dashboard')
  }

  return (
    <nav className="fixed top-0 left-0 right-0 bg-dark-bg border-b border-gray-700 z-50">
      <div className="px-8 py-4 flex items-center justify-between">
        {/* Logo/Title */}
        <div className="flex items-center gap-3">
          <div className="text-2xl">✨</div>
          <h1 className="text-2xl font-bold gradient-gold cursor-pointer hover:opacity-80 transition-opacity">
            Memora
          </h1>
        </div>

        {/* Search Bar */}
        <form
          onSubmit={handleSearch}
          className="flex-1 max-w-2xl mx-8"
        >
          <div className="relative">
            <input
              type="text"
              placeholder="Search your memories by meaning..."
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
              className="w-full bg-gray-800 border border-gray-600 text-white placeholder-gray-500 rounded-lg px-4 py-2 focus:outline-none focus:border-accent-gold transition-colors"
            />
            {searchInput && (
              <button
                type="button"
                onClick={handleClearSearch}
                className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-200 transition-colors"
              >
                ✕
              </button>
            )}
          </div>
        </form>

        {/* Right Section - Profile Info */}
        <div className="flex items-center gap-4">
          {searchParams.get('q') && (
            <div className="text-sm text-gray-400">
              Found results for: <span className="text-accent-gold font-semibold">{searchParams.get('q')}</span>
            </div>
          )}
        </div>
      </div>
    </nav>
  )
}

export default Navbar
