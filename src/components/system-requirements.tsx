import { Cpu, HardDrive, Globe, CheckCircle, AlertCircle } from 'lucide-react'

export function SystemRequirements() {
  const requirements = {
    system: [
      { label: 'Node.js', value: '≥ 18.17.0' },
      { label: 'npm', value: '≥ 9.0.0' },
      { label: 'Python', value: '≥ 3.8 (Optional)' },
      { label: 'Git', value: '≥ 2.20' },
    ],
    storage: [
      { label: 'Storage Space', value: '10GB - 1TB+', note: 'Depending on archive size' },
      { label: 'RAM', value: '4GB - 16GB', note: 'For large datasets' },
      { label: 'DB Engine', value: 'SQLite 3.39+', note: 'Embedded database' },
    ],
    browser: [
      { label: 'Chrome', value: '≥ 88', compatible: true },
      { label: 'Firefox', value: '≥ 85', compatible: true },
      { label: 'Safari', value: '≥ 14', compatible: true },
      { label: 'Edge', value: '≥ 88', compatible: true },
    ]
  }

  return (
    <section className="py-20">
      <div className="mx-auto max-w-7xl px-6 lg:px-8">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold tracking-tight text-gray-900">
            System Requirements
          </h2>
          <p className="mt-4 text-lg text-gray-600 max-w-2xl mx-auto">
            Ensure your system meets the requirements for optimal performance
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {/* System Requirements */}
          <div className="bg-gray-50 dark:bg-gray-900/50 rounded-xl p-6">
            <div className="flex items-center gap-2 mb-4">
              <Cpu size={20} className="text-purple-600" />
              <h3 className="text-lg font-semibold">System</h3>
            </div>
            <ul className="space-y-3">
              {requirements.system.map((req) => (
                <li key={req.label} className="flex items-center justify-between text-sm">
                  <span className="text-gray-600">{req.label}</span>
                  <span className="font-mono text-purple-600 bg-purple-100 dark:bg-purple-900/20 px-2 py-1 rounded">
                    {req.value}
                  </span>
                </li>
              ))}
            </ul>
          </div>

          {/* Storage Requirements */}
          <div className="bg-gray-50 dark:bg-gray-900/50 rounded-xl p-6">
            <div className="flex items-center gap-2 mb-4">
              <HardDrive size={20} className="text-blue-600" />
              <h3 className="text-lg font-semibold">Storage</h3>
            </div>
            <ul className="space-y-3">
              {requirements.storage.map((req) => (
                <li key={req.label} className="text-sm">
                  <div className="flex items-center justify-between">
                    <span className="text-gray-600">{req.label}</span>
                    <span className="font-mono text-blue-600 bg-blue-100 dark:bg-blue-900/20 px-2 py-1 rounded">
                      {req.value}
                    </span>
                  </div>
                  {req.note && (
                    <p className="text-gray-500 text-xs mt-1">{req.note}</p>
                  )}
                </li>
              ))}
            </ul>
          </div>

          {/* Browser Support */}
          <div className="bg-gray-50 dark:bg-gray-900/50 rounded-xl p-6">
            <div className="flex items-center gap-2 mb-4">
              <Globe size={20} className="text-green-600" />
              <h3 className="text-lg font-semibold">Browser Support</h3>
            </div>
            <ul className="space-y-3">
              {requirements.browser.map((browser) => (
                <li key={browser.label} className="flex items-center justify-between text-sm">
                  <span className="text-gray-600">{browser.label}</span>
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-green-600 bg-green-100 dark:bg-green-900/20 px-2 py-1 rounded">
                      {browser.value}
                    </span>
                    {browser.compatible ? (
                      <CheckCircle size={16} className="text-green-600" />
                    ) : (
                      <AlertCircle size={16} className="text-orange-500" />
                    )}
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </section>
  )
}