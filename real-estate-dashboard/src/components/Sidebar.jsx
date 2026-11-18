function Sidebar() {
  return (
    <aside className="w-64 min-h-screen bg-gray-800 text-white p-5">
      <h2 className="text-xl font-bold mb-6">
        Real Estate
      </h2>

      <nav>
        <ul className="space-y-4">
          <li>Dashboard</li>
          <li>Properties</li>
          <li>Analytics</li>
          <li>Reports</li>
        </ul>
      </nav>
    </aside>
  )
}

export default Sidebar