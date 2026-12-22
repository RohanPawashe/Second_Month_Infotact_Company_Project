import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts'

const locationData = [
  { location: 'Hyderabad', visitors: 450 },
  { location: 'Chennai', visitors: 350 },
  { location: 'Mumbai', visitors: 500 },
  { location: 'Bangalore', visitors: 400 },
]

function LocationComparisonChart() {
  return (
    <div className="bg-white p-6 rounded-xl shadow mt-8">
      <h3 className="text-lg font-bold text-gray-800 mb-4">
        Location Comparison
      </h3>

      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={locationData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="location" />
          <YAxis />
          <Tooltip />
          <Bar dataKey="visitors" fill="#6366f1" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

export default LocationComparisonChart