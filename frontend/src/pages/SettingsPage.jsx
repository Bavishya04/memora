import React from 'react'
import Sidebar from '../components/Sidebar'

const SettingsPage = () => {
  const [settings, setSettings] = React.useState({
    theme: 'dark',
    notifications: true,
    autoReminders: true,
  })

  const handleChange = (e) => {
    const { name, checked, value } = e.target
    setSettings(prev => ({
      ...prev,
      [name]: e.target.type === 'checkbox' ? checked : value,
    }))
  }

  return (
    <div className="min-h-screen bg-dark-bg flex">
      <Sidebar />
      <div className="flex-1 ml-64 p-8">
        <h1 className="text-4xl font-bold gradient-gold mb-8">Settings</h1>
        
        <div className="max-w-2xl">
          <div className="bg-dark-card border border-gray-700 rounded-lg p-6 space-y-6">
            
            {/* Theme Setting */}
            <div className="border-b border-gray-700 pb-6">
              <label className="block text-white font-semibold mb-2">Theme</label>
              <select
                name="theme"
                value={settings.theme}
                onChange={handleChange}
                className="w-full bg-dark-bg border border-gray-600 text-white px-4 py-2 rounded-lg focus:outline-none focus:border-accent-gold"
              >
                <option value="dark">Dark (Default)</option>
                <option value="light">Light</option>
              </select>
            </div>

            {/* Notifications Setting */}
            <div className="border-b border-gray-700 pb-6">
              <div className="flex items-center justify-between">
                <label className="text-white font-semibold">Enable Notifications</label>
                <input
                  type="checkbox"
                  name="notifications"
                  checked={settings.notifications}
                  onChange={handleChange}
                  className="w-5 h-5 cursor-pointer"
                />
              </div>
            </div>

            {/* Auto Reminders Setting */}
            <div className="pb-6">
              <div className="flex items-center justify-between">
                <label className="text-white font-semibold">Auto Reminders</label>
                <input
                  type="checkbox"
                  name="autoReminders"
                  checked={settings.autoReminders}
                  onChange={handleChange}
                  className="w-5 h-5 cursor-pointer"
                />
              </div>
            </div>

            {/* Save Button */}
            <div className="pt-4">
              <button
                className="w-full bg-gradient-to-r from-accent-gold to-yellow-500 text-dark-bg font-bold py-3 rounded-lg hover:from-yellow-500 hover:to-accent-gold transition-all duration-300"
              >
                Save Settings
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default SettingsPage
