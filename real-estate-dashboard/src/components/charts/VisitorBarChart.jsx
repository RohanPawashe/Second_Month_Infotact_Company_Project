import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts'

const visitorData = [
  { location: 'Hyderabad', visitors: 450 },
  { location: 'Chennai', visitors: 350 },
  { location: 'Mumbai', visitors: 500 },
  { location: 'Bangalore', visitors: 400 },
]

function VisitorBarChart() {
  return (
    <div className="bg-white p-6 rounded-xl shadow-md">
      <h2 className="text-xl font-bold mb-4">
        Visitors by Location
      </h2>

      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={visitorData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="location" />
          <YAxis />
          <Tooltip />
          <Bar dataKey="visitors" fill="#2563eb" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

export default VisitorBarChart