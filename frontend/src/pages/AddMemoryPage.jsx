import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import Sidebar from '../components/Sidebar'

const AddMemoryPage = () => {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [formData, setFormData] = useState({
    title: '',
    content: '',
    category: 'General',
    importance: 3,
    mood: 'Neutral',
    reminder_date: '',
  })

  const categories = ['General', 'Work', 'Personal', 'Learning', 'Ideas', 'Health', 'Relationships']
  const moods = ['Happy', 'Sad', 'Angry', 'Neutral', 'Excited', 'Calm', 'Anxious']

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData((prev) => ({
      ...prev,
      [name]: name === 'importance' ? parseInt(value) : value,
    }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')

    try {
      const token = localStorage.getItem('token')
      if (!token) {
        setError('Authentication token not found')
        navigate('/login')
        return
      }

      // Prepare the request data
      // IMPORTANT: Send reminder_date as-is (user's local time)
      // Don't convert through Date() object which treats datetime-local as UTC
      const requestData = {
        title: formData.title,
        content: formData.content,
        category: formData.category,
        importance: formData.importance,
        mood: formData.mood,
        reminder_date: formData.reminder_date ? `${formData.reminder_date}:00` : null,  // Keep as local time
      }

      const response = await fetch('http://localhost:8000/add-memory', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify(requestData),
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Failed to add memory')
      }

      const memory = await response.json()
      console.log('Memory added successfully:', memory)

      // Reset form
      setFormData({
        title: '',
        content: '',
        category: 'General',
        importance: 3,
        mood: 'Neutral',
        reminder_date: '',
      })

      // Show success and redirect
      alert('Memory added successfully!')
      navigate('/dashboard')
    } catch (err) {
      console.error('Error adding memory:', err)
      setError(err.message || 'Failed to add memory')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-dark-bg flex">
      {/* Sidebar */}
      <Sidebar />

      {/* Main Content */}
      <div className="flex-1 ml-64 p-8">
        <div className="max-w-2xl">
          <h1 className="text-4xl font-bold gradient-gold mb-8">Add New Memory</h1>

          {error && (
            <div className="bg-red-900 border border-red-700 text-red-100 px-4 py-3 rounded-lg mb-6">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Title Input */}
            <div>
              <label className="block text-white font-semibold mb-2">Title</label>
              <input
                type="text"
                name="title"
                value={formData.title}
                onChange={handleChange}
                required
                placeholder="Enter memory title"
                className="w-full bg-dark-bg border border-gray-600 text-white px-4 py-3 rounded-lg focus:outline-none focus:border-accent-gold transition-colors"
              />
            </div>

            {/* Content Textarea */}
            <div>
              <label className="block text-white font-semibold mb-2">Content</label>
              <textarea
                name="content"
                value={formData.content}
                onChange={handleChange}
                required
                placeholder="Enter memory content"
                rows="6"
                className="w-full bg-dark-bg border border-gray-600 text-white px-4 py-3 rounded-lg focus:outline-none focus:border-accent-gold transition-colors resize-none"
              />
            </div>

            {/* Category Dropdown */}
            <div>
              <label className="block text-white font-semibold mb-2">Category</label>
              <select
                name="category"
                value={formData.category}
                onChange={handleChange}
                className="w-full bg-dark-bg border border-gray-600 text-white px-4 py-3 rounded-lg focus:outline-none focus:border-accent-gold transition-colors"
              >
                {categories.map((cat) => (
                  <option key={cat} value={cat} className="bg-dark-bg text-white">
                    {cat}
                  </option>
                ))}
              </select>
            </div>

            {/* Importance Slider */}
            <div>
              <label className="block text-white font-semibold mb-2">
                Importance: <span className="gradient-gold">{formData.importance}</span>
              </label>
              <input
                type="range"
                name="importance"
                min="1"
                max="5"
                value={formData.importance}
                onChange={handleChange}
                className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-gold"
              />
              <div className="flex justify-between text-xs text-gray-500 mt-2">
                <span>Low</span>
                <span>High</span>
              </div>
            </div>

            {/* Mood Dropdown */}
            <div>
              <label className="block text-white font-semibold mb-2">Mood</label>
              <select
                name="mood"
                value={formData.mood}
                onChange={handleChange}
                className="w-full bg-dark-bg border border-gray-600 text-white px-4 py-3 rounded-lg focus:outline-none focus:border-accent-gold transition-colors"
              >
                {moods.map((mood) => (
                  <option key={mood} value={mood} className="bg-dark-bg text-white">
                    {mood}
                  </option>
                ))}
              </select>
            </div>

            {/* Reminder Date & Time with Calendar Picker (12-Hour AM/PM Format) */}
            <div>
              <label className="block text-white font-semibold mb-2">📅 Set Reminder (Optional)</label>
              <p className="text-gray-400 text-sm mb-3">Choose a date and time to be reminded about this memory</p>
              <div className="bg-dark-card border border-gray-700 rounded-lg p-4 space-y-4">
                {/* Date Picker */}
                <div>
                  <label className="text-gray-300 text-sm font-medium mb-1 block">📆 Date</label>
                  <input
                    type="date"
                    value={formData.reminder_date ? formData.reminder_date.split('T')[0] : ''}
                    onChange={(e) => {
                      const date = e.target.value
                      const existingHours = formData.reminder_date ? parseInt(formData.reminder_date.split('T')[1].split(':')[0]) : 9
                      const existingMinutes = formData.reminder_date ? formData.reminder_date.split('T')[1].split(':')[1] : '00'
                      setFormData(prev => ({
                        ...prev,
                        reminder_date: date ? `${date}T${String(existingHours).padStart(2, '0')}:${existingMinutes}` : ''
                      }))
                    }}
                    min={new Date().toISOString().split('T')[0]}
                    className="w-full bg-dark-bg border border-gray-600 text-white px-4 py-2 rounded-lg focus:outline-none focus:border-accent-gold transition-colors cursor-pointer"
                  />
                </div>

                {/* Time Picker - 12 Hour Format */}
                <div className="grid grid-cols-3 gap-3">
                  {/* Hours */}
                  <div>
                    <label className="text-gray-300 text-sm font-medium mb-1 block">Hour (1-12)</label>
                    <select
                      value={formData.reminder_date ? ((parseInt(formData.reminder_date.split('T')[1].split(':')[0]) % 12) || 12) : '9'}
                      onChange={(e) => {
                        let hour = parseInt(e.target.value)
                        const isPM = formData.reminder_date ? (parseInt(formData.reminder_date.split('T')[1].split(':')[0]) >= 12) : false
                        
                        // Convert 12-hour to 24-hour format
                        if (hour === 12) hour = isPM ? 12 : 0
                        else if (isPM) hour += 12
                        
                        const date = formData.reminder_date ? formData.reminder_date.split('T')[0] : new Date().toISOString().split('T')[0]
                        const minutes = formData.reminder_date ? formData.reminder_date.split('T')[1].split(':')[1] : '00'
                        setFormData(prev => ({
                          ...prev,
                          reminder_date: `${date}T${String(hour).padStart(2, '0')}:${minutes}`
                        }))
                      }}
                      className="w-full bg-dark-bg border border-gray-600 text-white px-2 py-2 rounded-lg focus:outline-none focus:border-accent-gold transition-colors cursor-pointer"
                    >
                      {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].map(h => (
                        <option key={h} value={h} className="bg-dark-bg text-white">{h}</option>
                      ))}
                    </select>
                  </div>

                  {/* Minutes */}
                  <div>
                    <label className="text-gray-300 text-sm font-medium mb-1 block">Minute</label>
                    <select
                      value={formData.reminder_date ? formData.reminder_date.split('T')[1].split(':')[1] : '00'}
                      onChange={(e) => {
                        const date = formData.reminder_date ? formData.reminder_date.split('T')[0] : new Date().toISOString().split('T')[0]
                        const hour = formData.reminder_date ? formData.reminder_date.split('T')[1].split(':')[0] : '09'
                        setFormData(prev => ({
                          ...prev,
                          reminder_date: `${date}T${hour}:${e.target.value}`
                        }))
                      }}
                      className="w-full bg-dark-bg border border-gray-600 text-white px-2 py-2 rounded-lg focus:outline-none focus:border-accent-gold transition-colors cursor-pointer"
                    >
                      {[...Array(60)].map((_, i) => {
                        const min = String(i).padStart(2, '0')
                        return <option key={i} value={min} className="bg-dark-bg text-white">{min}</option>
                      })}
                    </select>
                  </div>

                  {/* AM/PM */}
                  <div>
                    <label className="text-gray-300 text-sm font-medium mb-1 block">AM / PM</label>
                    <select
                      value={formData.reminder_date ? (parseInt(formData.reminder_date.split('T')[1].split(':')[0]) >= 12 ? 'PM' : 'AM') : 'AM'}
                      onChange={(e) => {
                        const isAM = e.target.value === 'AM'
                        let hour = formData.reminder_date ? parseInt(formData.reminder_date.split('T')[1].split(':')[0]) : 9
                        const currentHour12 = (hour % 12) || 12
                        
                        // Convert to 24-hour format based on AM/PM
                        if (isAM) {
                          hour = currentHour12 === 12 ? 0 : currentHour12
                        } else {
                          hour = currentHour12 === 12 ? 12 : currentHour12 + 12
                        }
                        
                        const date = formData.reminder_date ? formData.reminder_date.split('T')[0] : new Date().toISOString().split('T')[0]
                        const minutes = formData.reminder_date ? formData.reminder_date.split('T')[1].split(':')[1] : '00'
                        setFormData(prev => ({
                          ...prev,
                          reminder_date: `${date}T${String(hour).padStart(2, '0')}:${minutes}`
                        }))
                      }}
                      className="w-full bg-dark-bg border border-gray-600 text-white px-2 py-2 rounded-lg focus:outline-none focus:border-accent-gold transition-colors cursor-pointer"
                    >
                      <option value="AM" className="bg-dark-bg text-white">AM</option>
                      <option value="PM" className="bg-dark-bg text-white">PM</option>
                    </select>
                  </div>
                </div>

                {/* Reminder Preview */}
                {formData.reminder_date && (
                  <div className="bg-yellow-900/20 border border-yellow-700 rounded-lg p-3">
                    <p className="text-yellow-300 text-sm">
                      ⏰ You'll be reminded on <span className="font-bold">
                        {new Date(formData.reminder_date).toLocaleDateString([], { weekday: 'short', month: 'short', day: 'numeric' })} at {new Date(formData.reminder_date).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit', hour12: true })}
                      </span>
                    </p>
                  </div>
                )}
              </div>
            </div>

            {/* Submit Button */}
            <div className="flex gap-4 pt-4">
              <button
                type="submit"
                disabled={loading}
                className="flex-1 bg-gradient-to-r from-accent-gold to-yellow-500 text-dark-bg font-bold py-3 px-6 rounded-lg hover:from-yellow-500 hover:to-accent-gold transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg hover:shadow-xl"
              >
                {loading ? 'Saving...' : 'Save Memory'}
              </button>
              <button
                type="button"
                onClick={() => navigate('/dashboard')}
                className="flex-1 bg-gray-700 text-white font-bold py-3 px-6 rounded-lg hover:bg-gray-600 transition-colors"
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}

export default AddMemoryPage
