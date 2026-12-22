import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts'

const visitorData = [
  { day: 'Monday', visitors: 300 },
  { day: 'Tuesday', visitors: 450 },
  { day: 'Wednesday', visitors: 400 },
  { day: 'Thursday', visitors: 550 },
  { day: 'Friday', visitors: 650 },
  { day: 'Saturday', visitors: 800 },
  { day: 'Sunday', visitors: 700 },
]

function VisitorLineChart() {
  return (
    <div className="bg-white p-6 rounded-xl shadow-md">
      <h2 className="text-xl font-bold mb-4">
        Daily Visitor Trends
      </h2>

      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={visitorData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="day" />
          <YAxis />
          <Tooltip />
          <Line
            type="monotone"
            dataKey="visitors"
            stroke="#16a34a"
            strokeWidth={3}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

export default VisitorLineChart