function Sidebar() {
  const menuItems = [
    'Dashboard Overview',
    'Retail Locations',
    'Visitor Analytics',
    'Mobility Reports',
  ]

  return (
    <>
      {/* Desktop Sidebar */}
      <aside className="hidden md:block w-64 shrink-0 bg-gray-900 text-white min-h-screen p-6">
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

      {/* Mobile Navigation */}
      <aside className="md:hidden w-full bg-gray-900 text-white p-4">
        <h2 className="text-xl font-bold mb-4">
          GeoPulse
        </h2>

        <nav>
          <ul className="grid grid-cols-2 gap-2">
            {menuItems.map((item, index) => (
              <li
                key={index}
                className="p-3 text-sm rounded-lg bg-gray-800 hover:bg-gray-700 cursor-pointer"
              >
                {item}
              </li>
            ))}
          </ul>
        </nav>
      </aside>
    </>
  )
}

export default Sidebar