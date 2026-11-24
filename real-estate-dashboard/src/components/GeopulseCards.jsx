function GeoPulseCards() {
  const metrics = [
    {
      title: 'Total Retail Visits',
      value: '12,500',
      color: 'text-blue-600',
    },
    {
      title: 'Unique Visitors',
      value: '8,200',
      color: 'text-green-600',
    },
    {
      title: 'Average Visit Duration',
      value: '25 min',
      color: 'text-purple-600',
    },
    {
      title: 'Peak Traffic Period',
      value: '5 PM - 7 PM',
      color: 'text-orange-600',
    },
  ]

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mt-6">
      {metrics.map((metric, index) => (
        <div
          key={index}
          className="bg-white p-6 rounded-lg shadow"
        >
          <h3 className="text-gray-500 text-sm">
            {metric.title}
          </h3>

          <p className={`text-2xl font-bold mt-3 ${metric.color}`}>
            {metric.value}
          </p>
        </div>
      ))}
    </div>
  )
}

export default GeoPulseCards