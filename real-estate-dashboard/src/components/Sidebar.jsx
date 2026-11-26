function Sidebar() {
  const menuItems = [
    'Dashboard Overview',
    'Retail Locations',
    'Visitor Analytics',
    'Mobility Reports',
  ]

  return (
    <aside className="w-64 bg-gray-900 text-white min-h-screen p-6">
      <h2 className="text-xl font-bold mb-8">
        GeoPulse
      </h2>

      <nav>
        <ul className="space-y-4">
          {menuItems.map((item, index) => (
            <li
              key={index}
              className="p-3 rounded-lg hover:bg-gray-700 cursor-pointer"
            >
              {item}
            </li>
          ))}
        </ul>
      </nav>
    </aside>
  )
}

export default Sidebar