import { Github, Twitter, ExternalLink } from 'lucide-react'

export function Footer() {
  return (
    <footer className="bg-gray-900 text-white">
      <div className="mx-auto max-w-7xl px-6 py-12 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* Brand */}
          <div className="col-span-1 md:col-span-2">
            <h3 className="text-xl font-bold mb-4">Reddit Archive</h3>
            <p className="text-gray-400 max-w-md">
              Premium self-hosted Reddit data browser with advanced search and offline capabilities.
            </p>
            <div className="flex gap-4 mt-6">
              <a href="https://github.com" className="text-gray-400 hover:text-white transition-colors">
                <Github size={20} />
              </a>
              <a href="https://twitter.com" className="text-gray-400 hover:text-white transition-colors">
                <Twitter size={20} />
              </a>
            </div>
          </div>

          {/* Navigation */}
          <div>
            <h4 className="font-semibold mb-4">Product</h4>
            <ul className="space-y-2 text-gray-400">
              <li><a href="#features" className="hover:text-white transition-colors">Features</a></li>
              <li><a href="#download" className="hover:text-white transition-colors">Download</a></li>
              <li><a href="#docs" className="hover:text-white transition-colors">Documentation</a></li>
              <li><a href="#api" className="hover:text-white transition-colors">API Reference</a></li>
            </ul>
          </div>

          {/* Support */}
          <div>
            <h4 className="font-semibold mb-4">Support</h4>
            <ul className="space-y-2 text-gray-400">
              <li><a href="#github" className="hover:text-white transition-colors">GitHub Issues</a></li>
              <li><a href="#discord" className="hover:text-white transition-colors">Discord</a></li>
              <li><a href="#sponsor" className="hover:text-white transition-colors">Sponsor</a></li>
            </ul>
          </div>
        </div>

        <div className="border-t border-gray-800 mt-8 pt-8 flex flex-col sm:flex-row justify-between items-center">
          <p className="text-gray-400 text-sm">
            © 2024 Reddit Archive. Open source project.
          </p>
          <div className="flex gap-6 mt-4 sm:mt-0">
            <a href="#license" className="text-gray-400 hover:text-white text-sm transition-colors">
              MIT License
            </a>
            <a href="#privacy" className="text-gray-400 hover:text-white text-sm transition-colors">
              Privacy
            </a>
          </div>
        </div>
      </div>
    </footer>
  )
}