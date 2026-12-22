import Controlpanel from './Controlpanel'
import GeopulseCards from './GeopulseCards'
import VisitorBarChart from './charts/VisitorBarChart'
import VisitorLineChart from './charts/VisitorLineChart'
import LocationComparisonChart from './charts/LocationComparisonChart'

function Dashboard() {
  return (
    <main className="flex-1 bg-gray-100 p-6">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">
        Geopulse Dashboard Overview
      </h2>

      <GeopulseCards />

      <h2 className="text-xl font-bold text-gray-800 mt-8 mb-4">
        Visitor Analytics
      </h2>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <VisitorBarChart />
        <VisitorLineChart />
      </div>

      {/* Visitor Analytics Summary */}
      <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white p-5 rounded-xl shadow">
          <h3 className="text-gray-500 text-sm">Total Visitors</h3>
          <p className="text-2xl font-bold text-gray-800 mt-2">1,700</p>
          <p className="text-sm text-green-600 mt-1">
            Across all locations
          </p>
        </div>

        <div className="bg-white p-5 rounded-xl shadow">
          <h3 className="text-gray-500 text-sm">Top Location</h3>
          <p className="text-2xl font-bold text-gray-800 mt-2">Mumbai</p>
          <p className="text-sm text-gray-500 mt-1">500 visitors</p>
        </div>

        <div className="bg-white p-5 rounded-xl shadow">
          <h3 className="text-gray-500 text-sm">
            Average Daily Visitors
          </h3>
          <p className="text-2xl font-bold text-gray-800 mt-2">350</p>
          <p className="text-sm text-gray-500 mt-1">
            Based on weekly data
          </p>
        </div>
      </div>

      {/* Location Comparison Chart */}
      <LocationComparisonChart />

      <Controlpanel />
    </main>
  )
}

export default Dashboard