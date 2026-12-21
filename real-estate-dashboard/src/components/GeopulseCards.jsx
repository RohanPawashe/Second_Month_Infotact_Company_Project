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
    <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 md:gap-6 mt-6 w-full">
      {metrics.map((metric, index) => (
        <div
          key={index}
          className="bg-white p-4 md:p-6 rounded-lg shadow min-w-0 w-full"
        >
          <h3 className="text-gray-500 text-sm break-words">
            {metric.title}
          </h3>

          <p className={`text-xl md:text-2xl font-bold mt-3 break-words ${metric.color}`}>
            {metric.value}
          </p>
        </div>
      ))}
    </div>
  )
}

export default GeoPulseCards