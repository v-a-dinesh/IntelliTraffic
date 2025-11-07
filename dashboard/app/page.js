'use client'

import { useState, useEffect } from 'react'
import { Activity, Video, BarChart3, AlertOctagon, Car, Zap, TrendingUp, Info, Target, Brain, Eye, Shield, Clock, CheckCircle, XCircle } from 'lucide-react'
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, LineChart, Line, AreaChart, Area } from 'recharts'

const API_BASE = 'http://localhost:8080'

export default function Dashboard() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [activeTab, setActiveTab] = useState('overview')

  useEffect(() => {
    fetchData()
    // Only refresh data every 30 seconds to avoid video interruption
    const interval = setInterval(fetchData, 30000)
    return () => clearInterval(interval)
  }, [])

  const fetchData = async () => {
    try {
      const response = await fetch(`${API_BASE}/api/dashboard`)
      const result = await response.json()
      setData(result)
      setLoading(false)
      setError(null)
    } catch (err) {
      setError('Failed to fetch data. Make sure backend is running on port 8080.')
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 flex items-center justify-center">
        <div className="text-center">
          <div className="relative">
            <Activity className="w-20 h-20 text-indigo-600 mx-auto animate-pulse" />
            <div className="absolute inset-0 w-20 h-20 mx-auto border-4 border-indigo-200 rounded-full animate-ping"></div>
          </div>
          <h2 className="mt-6 text-2xl font-bold text-gray-800">Loading IntelliTraffic Dashboard</h2>
          <p className="mt-2 text-gray-600">Initializing AI-Powered Traffic Analysis System...</p>
          <div className="mt-4 flex items-center justify-center space-x-2">
            <div className="w-2 h-2 bg-indigo-600 rounded-full animate-bounce" style={{animationDelay: '0ms'}}></div>
            <div className="w-2 h-2 bg-indigo-600 rounded-full animate-bounce" style={{animationDelay: '150ms'}}></div>
            <div className="w-2 h-2 bg-indigo-600 rounded-full animate-bounce" style={{animationDelay: '300ms'}}></div>
          </div>
        </div>
      </div>
    )
  }

  if (error || !data?.has_data) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="bg-white p-8 rounded-xl shadow-lg text-center max-w-md">
          <AlertOctagon className="w-16 h-16 text-red-500 mx-auto" />
          <h2 className="text-2xl font-bold text-gray-800 mt-4">No Data Available</h2>
          <p className="text-gray-600 mt-2">{error || 'Please run the analysis first'}</p>
          <button 
            onClick={fetchData}
            className="mt-4 px-6 py-2 bg-primary text-white rounded-lg hover:bg-opacity-90"
          >
            Retry
          </button>
        </div>
      </div>
    )
  }

  const tabs = [
    { id: 'about', name: 'About', icon: Info },
    { id: 'overview', name: 'Overview', icon: Activity },
    { id: 'analytics', name: 'Analytics', icon: BarChart3 },
    { id: 'violations', name: 'Violations', icon: AlertOctagon },
    { id: 'videos', name: 'Videos', icon: Video },
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="gradient-bg text-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <Activity className="w-10 h-10" />
              <div>
                <h1 className="text-3xl font-bold">IntelliTraffic</h1>
                <p className="text-sm opacity-90">AI-Powered Traffic Analysis System</p>
              </div>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 bg-green-400 rounded-full animate-pulse"></div>
              <span className="text-sm">Live</span>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation */}
      <nav className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8">
            {tabs.map(tab => {
              const Icon = tab.icon
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center space-x-2 py-4 border-b-2 transition-colors ${
                    activeTab === tab.id
                      ? 'border-primary text-primary'
                      : 'border-transparent text-gray-500 hover:text-gray-700'
                  }`}
                >
                  <Icon className="w-5 h-5" />
                  <span className="font-medium">{tab.name}</span>
                </button>
              )
            })}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'about' && <AboutTab data={data} />}
        {activeTab === 'overview' && <OverviewTab data={data} />}
        {activeTab === 'analytics' && <AnalyticsTab data={data} />}
        {activeTab === 'violations' && <ViolationsTab data={data} />}
        {activeTab === 'videos' && <VideosTab data={data} />}
      </main>
    </div>
  )
}

// About Tab - Project Information
function AboutTab({ data }) {
  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Hero Section */}
      <div className="bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 rounded-2xl shadow-2xl p-8 text-white">
        <div className="flex items-center space-x-4 mb-4">
          <Brain className="w-12 h-12" />
          <div>
            <h1 className="text-4xl font-bold">IntelliTraffic</h1>
            <p className="text-lg opacity-90">AI-Powered Traffic Analysis & Management System</p>
          </div>
        </div>
        <p className="text-lg leading-relaxed mt-4">
          A cutting-edge computer vision system that leverages YOLOv8 deep learning model to analyze traffic patterns, 
          detect vehicles, identify violations, and monitor emergency vehicles in real-time across multiple video streams.
        </p>
      </div>

      {/* Key Features */}
      <div className="grid md:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-blue-500">
          <div className="flex items-center space-x-3 mb-4">
            <Eye className="w-8 h-8 text-blue-600" />
            <h3 className="text-xl font-bold text-gray-800">Advanced Detection</h3>
          </div>
          <ul className="space-y-2 text-gray-600">
            <li className="flex items-start">
              <CheckCircle className="w-5 h-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
              <span><strong>YOLOv8 Model:</strong> State-of-the-art object detection with 90%+ accuracy</span>
            </li>
            <li className="flex items-start">
              <CheckCircle className="w-5 h-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
              <span><strong>5 Vehicle Classes:</strong> Cars, Motorcycles, Buses, Trucks, Auto-rickshaws</span>
            </li>
            <li className="flex items-start">
              <CheckCircle className="w-5 h-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
              <span><strong>Real-time Tracking:</strong> Multi-object tracking with unique IDs</span>
            </li>
          </ul>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-purple-500">
          <div className="flex items-center space-x-3 mb-4">
            <Target className="w-8 h-8 text-purple-600" />
            <h3 className="text-xl font-bold text-gray-800">Smart Analysis</h3>
          </div>
          <ul className="space-y-2 text-gray-600">
            <li className="flex items-start">
              <CheckCircle className="w-5 h-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
              <span><strong>Speed Estimation:</strong> Calculate vehicle speeds in km/h</span>
            </li>
            <li className="flex items-start">
              <CheckCircle className="w-5 h-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
              <span><strong>Violation Detection:</strong> Speeding and red-light violations</span>
            </li>
            <li className="flex items-start">
              <CheckCircle className="w-5 h-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
              <span><strong>Emergency Alerts:</strong> Identify ambulances and emergency vehicles</span>
            </li>
          </ul>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-green-500">
          <div className="flex items-center space-x-3 mb-4">
            <Video className="w-8 h-8 text-green-600" />
            <h3 className="text-xl font-bold text-gray-800">Multi-Video Processing</h3>
          </div>
          <ul className="space-y-2 text-gray-600">
            <li className="flex items-start">
              <CheckCircle className="w-5 h-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
              <span><strong>Simultaneous Analysis:</strong> Process 4 videos at once in 2x2 grid</span>
            </li>
            <li className="flex items-start">
              <CheckCircle className="w-5 h-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
              <span><strong>Real-time Display:</strong> Live visualization during processing</span>
            </li>
            <li className="flex items-start">
              <CheckCircle className="w-5 h-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
              <span><strong>H.264 Encoding:</strong> Browser-compatible video output</span>
            </li>
          </ul>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-orange-500">
          <div className="flex items-center space-x-3 mb-4">
            <Shield className="w-8 h-8 text-orange-600" />
            <h3 className="text-xl font-bold text-gray-800">Comprehensive Reporting</h3>
          </div>
          <ul className="space-y-2 text-gray-600">
            <li className="flex items-start">
              <CheckCircle className="w-5 h-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
              <span><strong>JSON & CSV Exports:</strong> Detailed analysis data</span>
            </li>
            <li className="flex items-start">
              <CheckCircle className="w-5 h-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
              <span><strong>Interactive Dashboard:</strong> Real-time data visualization</span>
            </li>
            <li className="flex items-start">
              <CheckCircle className="w-5 h-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
              <span><strong>Violation Logs:</strong> Complete violation tracking</span>
            </li>
          </ul>
        </div>
      </div>

      {/* Technical Stack */}
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-2xl font-bold text-gray-800 mb-6 flex items-center">
          <Activity className="w-7 h-7 text-indigo-600 mr-3" />
          Technology Stack
        </h3>
        <div className="grid md:grid-cols-3 gap-6">
          <div>
            <h4 className="font-bold text-gray-700 mb-3 flex items-center">
              <Brain className="w-5 h-5 text-blue-600 mr-2" />
              AI & Analysis
            </h4>
            <ul className="space-y-1 text-gray-600 text-sm">
              <li>• YOLOv8 (Ultralytics)</li>
              <li>• OpenCV 4.x</li>
              <li>• NumPy & Pandas</li>
              <li>• Python 3.13</li>
            </ul>
          </div>
          <div>
            <h4 className="font-bold text-gray-700 mb-3 flex items-center">
              <Activity className="w-5 h-5 text-green-600 mr-2" />
              Backend
            </h4>
            <ul className="space-y-1 text-gray-600 text-sm">
              <li>• FastAPI Framework</li>
              <li>• Uvicorn Server</li>
              <li>• REST API</li>
              <li>• Video Streaming</li>
            </ul>
          </div>
          <div>
            <h4 className="font-bold text-gray-700 mb-3 flex items-center">
              <Video className="w-5 h-5 text-purple-600 mr-2" />
              Frontend
            </h4>
            <ul className="space-y-1 text-gray-600 text-sm">
              <li>• Next.js 14</li>
              <li>• React 18</li>
              <li>• Tailwind CSS</li>
              <li>• Recharts</li>
            </ul>
          </div>
        </div>
      </div>

      {/* Current Analysis Stats */}
      <div className="bg-gradient-to-r from-green-50 to-emerald-50 rounded-xl shadow-lg p-6 border border-green-200">
        <h3 className="text-2xl font-bold text-gray-800 mb-4 flex items-center">
          <BarChart3 className="w-7 h-7 text-green-600 mr-3" />
          Current Analysis Results
        </h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center p-4 bg-white rounded-lg shadow">
            <div className="text-3xl font-bold text-blue-600">{data.summary.total_vehicles}</div>
            <div className="text-sm text-gray-600 mt-1">Vehicles Detected</div>
          </div>
          <div className="text-center p-4 bg-white rounded-lg shadow">
            <div className="text-3xl font-bold text-red-600">{data.summary.total_violations}</div>
            <div className="text-sm text-gray-600 mt-1">Violations Found</div>
          </div>
          <div className="text-center p-4 bg-white rounded-lg shadow">
            <div className="text-3xl font-bold text-yellow-600">{data.summary.total_emergencies}</div>
            <div className="text-sm text-gray-600 mt-1">Emergency Vehicles</div>
          </div>
          <div className="text-center p-4 bg-white rounded-lg shadow">
            <div className="text-3xl font-bold text-purple-600">{data.summary.total_videos}</div>
            <div className="text-sm text-gray-600 mt-1">Videos Processed</div>
          </div>
        </div>
      </div>

      {/* How It Works */}
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-2xl font-bold text-gray-800 mb-6 flex items-center">
          <Clock className="w-7 h-7 text-indigo-600 mr-3" />
          How It Works
        </h3>
        <div className="space-y-4">
          <div className="flex items-start space-x-4 p-4 bg-blue-50 rounded-lg">
            <div className="flex-shrink-0 w-8 h-8 bg-blue-600 text-white rounded-full flex items-center justify-center font-bold">1</div>
            <div>
              <h4 className="font-bold text-gray-800">Video Input</h4>
              <p className="text-gray-600 text-sm">System loads 4 traffic videos simultaneously for parallel processing</p>
            </div>
          </div>
          <div className="flex items-start space-x-4 p-4 bg-purple-50 rounded-lg">
            <div className="flex-shrink-0 w-8 h-8 bg-purple-600 text-white rounded-full flex items-center justify-center font-bold">2</div>
            <div>
              <h4 className="font-bold text-gray-800">AI Detection</h4>
              <p className="text-gray-600 text-sm">YOLOv8 model detects and classifies vehicles in each frame with bounding boxes</p>
            </div>
          </div>
          <div className="flex items-start space-x-4 p-4 bg-green-50 rounded-lg">
            <div className="flex-shrink-0 w-8 h-8 bg-green-600 text-white rounded-full flex items-center justify-center font-bold">3</div>
            <div>
              <h4 className="font-bold text-gray-800">Tracking & Analysis</h4>
              <p className="text-gray-600 text-sm">System tracks vehicles across frames, estimates speeds, and detects violations</p>
            </div>
          </div>
          <div className="flex items-start space-x-4 p-4 bg-orange-50 rounded-lg">
            <div className="flex-shrink-0 w-8 h-8 bg-orange-600 text-white rounded-full flex items-center justify-center font-bold">4</div>
            <div>
              <h4 className="font-bold text-gray-800">Results & Visualization</h4>
              <p className="text-gray-600 text-sm">Generates annotated videos, exports data, and displays results in this dashboard</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

// Overview Tab
function OverviewTab({ data }) {
  const stats = [
    {
      title: 'Total Vehicles',
      value: data.summary.total_vehicles,
      icon: Car,
      color: 'text-blue-600',
      bg: 'bg-blue-100'
    },
    {
      title: 'Total Violations',
      value: data.summary.total_violations,
      icon: AlertOctagon,
      color: 'text-red-600',
      bg: 'bg-red-100'
    },
    {
      title: 'Emergency Vehicles',
      value: data.summary.total_emergencies,
      icon: Zap,
      color: 'text-yellow-600',
      bg: 'bg-yellow-100'
    },
    {
      title: 'Videos Processed',
      value: data.summary.total_videos,
      icon: Video,
      color: 'text-green-600',
      bg: 'bg-green-100'
    }
  ]

  return (
    <div className="space-y-6">
      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat, idx) => {
          const Icon = stat.icon
          return (
            <div key={idx} className="bg-white rounded-xl shadow-md p-6 hover:shadow-lg transition-shadow">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">{stat.title}</p>
                  <p className="text-3xl font-bold text-gray-800 mt-2">{stat.value}</p>
                </div>
                <div className={`${stat.bg} p-3 rounded-lg`}>
                  <Icon className={`w-8 h-8 ${stat.color}`} />
                </div>
              </div>
            </div>
          )
        })}
      </div>

      {/* Video Grid */}
      <div className="bg-white rounded-xl shadow-md p-6">
        <h2 className="text-2xl font-bold text-gray-800 mb-4">Video Analysis Summary</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {data.video_details.map((video, idx) => (
            <div key={idx} className="border border-gray-200 rounded-lg p-4 hover:border-primary transition-colors">
              <h3 className="font-semibold text-lg text-gray-800">{video.name}</h3>
              <div className="mt-3 grid grid-cols-2 gap-3 text-sm">
                <div>
                  <span className="text-gray-600">Vehicles:</span>
                  <span className="ml-2 font-semibold text-blue-600">{video.vehicles}</span>
                </div>
                <div>
                  <span className="text-gray-600">Avg Speed:</span>
                  <span className="ml-2 font-semibold text-green-600">{video.avg_speed} km/h</span>
                </div>
                <div>
                  <span className="text-gray-600">Violations:</span>
                  <span className="ml-2 font-semibold text-red-600">{video.violations}</span>
                </div>
                <div>
                  <span className="text-gray-600">Emergencies:</span>
                  <span className="ml-2 font-semibold text-yellow-600">{video.emergencies}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

// Analytics Tab
function AnalyticsTab({ data }) {
  const COLORS = ['#667eea', '#764ba2', '#f59e0b', '#10b981', '#ef4444', '#8b5cf6']

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Vehicle Distribution */}
        <div className="bg-white rounded-xl shadow-md p-6">
          <h2 className="text-xl font-bold text-gray-800 mb-4">Vehicle Distribution</h2>
          {data.charts.vehicle_distribution.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={data.charts.vehicle_distribution}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {data.charts.vehicle_distribution.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-gray-500 text-center py-8">No data available</p>
          )}
        </div>

        {/* Speed Distribution */}
        <div className="bg-white rounded-xl shadow-md p-6">
          <h2 className="text-xl font-bold text-gray-800 mb-4">Speed Distribution</h2>
          {data.charts.speed_distribution.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={data.charts.speed_distribution}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="range" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#667eea" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-gray-500 text-center py-8">No data available</p>
          )}
        </div>

        {/* Violation Types */}
        <div className="bg-white rounded-xl shadow-md p-6">
          <h2 className="text-xl font-bold text-gray-800 mb-4">Violation Types</h2>
          {data.charts.violation_types.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={data.charts.violation_types}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, value }) => `${name}: ${value}`}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {data.charts.violation_types.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-gray-500 text-center py-8">No violations detected</p>
          )}
        </div>

        {/* Processing Stats */}
        <div className="bg-white rounded-xl shadow-md p-6">
          <h2 className="text-xl font-bold text-gray-800 mb-4">Processing Statistics</h2>
          <div className="space-y-4">
            <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
              <span className="text-gray-600">Processing Time</span>
              <span className="font-semibold text-gray-800">{data.summary.processing_time}s</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
              <span className="text-gray-600">Total Vehicles</span>
              <span className="font-semibold text-blue-600">{data.summary.total_vehicles}</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
              <span className="text-gray-600">Total Violations</span>
              <span className="font-semibold text-red-600">{data.summary.total_violations}</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
              <span className="text-gray-600">Emergency Vehicles</span>
              <span className="font-semibold text-yellow-600">{data.summary.total_emergencies}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

// Violations Tab
function ViolationsTab({ data }) {
  return (
    <div className="space-y-6">
      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-xl shadow-md p-6 text-center">
          <div className="text-4xl font-bold text-red-600">{data.summary.total_violations}</div>
          <div className="text-gray-600 mt-2">Total Violations</div>
        </div>
        <div className="bg-white rounded-xl shadow-md p-6 text-center">
          <div className="text-4xl font-bold text-orange-600">
            {data.charts.violation_types.find(v => v.name === 'Speeding')?.value || 0}
          </div>
          <div className="text-gray-600 mt-2">Speeding</div>
        </div>
        <div className="bg-white rounded-xl shadow-md p-6 text-center">
          <div className="text-4xl font-bold text-red-700">
            {data.charts.violation_types.find(v => v.name === 'Red Light')?.value || 0}
          </div>
          <div className="text-gray-600 mt-2">Red Light</div>
        </div>
      </div>

      {/* Violations by Video */}
      <div className="bg-white rounded-xl shadow-md p-6">
        <h2 className="text-2xl font-bold text-gray-800 mb-4">Violations by Video</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {data.video_details.map((video, idx) => (
            <div key={idx} className="border-l-4 border-red-500 bg-red-50 p-4 rounded">
              <div className="font-semibold text-gray-800">{video.name}</div>
              <div className="text-3xl font-bold text-red-600 mt-2">{video.violations}</div>
              <div className="text-sm text-gray-600 mt-1">violations detected</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

// Videos Tab
function VideosTab({ data }) {
  const [videoErrors, setVideoErrors] = useState({})

  const handleVideoError = (idx, error) => {
    const videoElement = error.target
    console.error(`Video ${idx} error:`, {
      error: error,
      src: videoElement.src,
      networkState: videoElement.networkState,
      readyState: videoElement.readyState,
      errorCode: videoElement.error?.code,
      errorMessage: videoElement.error?.message
    })
    setVideoErrors(prev => ({ ...prev, [idx]: true }))
  }

  if (!data.videos || data.videos.length === 0) {
    return (
      <div className="bg-white rounded-xl shadow-md p-8 text-center">
        <Video className="w-16 h-16 text-gray-400 mx-auto mb-4" />
        <h3 className="text-xl font-semibold text-gray-700 mb-2">No Videos Available</h3>
        <p className="text-gray-500">Run the analysis to generate processed videos</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-xl shadow-md p-6">
        <h2 className="text-2xl font-bold text-gray-800 mb-6">Processed Videos ({data.videos.length})</h2>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {data.videos.map((video, idx) => (
            <div key={idx} className="border border-gray-200 rounded-lg overflow-hidden hover:shadow-lg transition-shadow">
              <div className="bg-gray-800 p-4">
                <h3 className="text-white font-semibold text-lg">{video.name}</h3>
                {video.filename && (
                  <p className="text-gray-400 text-xs mt-1">{video.filename}</p>
                )}
              </div>
              <div className="p-4">
                {videoErrors[idx] ? (
                  <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
                    <AlertOctagon className="w-8 h-8 text-red-500 mx-auto mb-2" />
                    <p className="text-red-600 text-sm text-center">Failed to load video</p>
                    <p className="text-gray-500 text-xs text-center mt-1">
                      URL: {API_BASE}{video.url}
                    </p>
                  </div>
                ) : (
                  <video 
                    controls 
                    className="w-full rounded-lg mb-4 bg-black"
                    src={`${API_BASE}${video.url}`}
                    onError={(e) => handleVideoError(idx, e)}
                    preload="metadata"
                  >
                    Your browser does not support the video tag.
                  </video>
                )}
                <div className="grid grid-cols-3 gap-3 text-sm">
                  <div className="text-center p-2 bg-blue-50 rounded">
                    <div className="font-semibold text-blue-600">{video.stats.vehicles}</div>
                    <div className="text-gray-600 text-xs">Vehicles</div>
                  </div>
                  <div className="text-center p-2 bg-red-50 rounded">
                    <div className="font-semibold text-red-600">{video.stats.violations}</div>
                    <div className="text-gray-600 text-xs">Violations</div>
                  </div>
                  <div className="text-center p-2 bg-yellow-50 rounded">
                    <div className="font-semibold text-yellow-600">{video.stats.emergencies}</div>
                    <div className="text-gray-600 text-xs">Emergency</div>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
