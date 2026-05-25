import Sidebar from '../components/Sidebar'

const MoodInsightsPage = () => {
  return (
    <div className="min-h-screen bg-dark-bg flex">
      <Sidebar />
      <div className="flex-1 ml-64 p-8">
        <h1 className="text-4xl font-bold gradient-gold mb-8">Mood Insights</h1>
        <div className="bg-dark-card border border-gray-700 rounded-lg p-12 text-center">
          <div className="text-5xl mb-4">😊</div>
          <h2 className="text-2xl font-bold text-white mb-2">Coming Soon</h2>
          <p className="text-gray-400">Mood analysis and insights feature is under development</p>
        </div>
      </div>
    </div>
  )
}

export default MoodInsightsPage
