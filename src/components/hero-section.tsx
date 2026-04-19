'use client'

import { motion } from 'framer-motion'
import { Download, Search, Database, Zap } from 'lucide-react'
import { Button } from './ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card'

export function HeroSection() {
  return (
    <section className="relative overflow-hidden min-h-[80dvh] flex items-center">
      {/* Background gradient mesh */}
      <div className="absolute inset-0 bg-gradient-to-br from-purple-50 via-blue-50 to-cyan-50 dark:from-purple-950/20 dark:via-blue-950/20 dark:to-cyan-950/20" />
      
      {/* Noise texture overlay */}
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-gray-100/40 via-transparent to-transparent dark:from-gray-800/40" />
      
      <div className="relative z-10 mx-auto max-w-7xl px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
          {/* Main content */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.6, ease: "easeOut" }}
            className="space-y-8"
          >
            <div className="space-y-4">
              <h1 className="text-5xl font-bold tracking-tight text-gray-900 sm:text-7xl lg:text-7xl">
                Reddit Archive
                <span className="block text-transparent bg-clip-text bg-gradient-to-r from-purple-600 to-blue-600">
                  Self-Hosted
                </span>
              </h1>
              <p className="text-xl text-gray-600 dark:text-gray-400 max-w-2xl">
                Powerful offline Reddit browser with advanced search, filtering, and seamless offline capabilities. 
                Keep your Reddit history locally with enterprise-grade performance.
              </p>
            </div>
            
            <div className="flex flex-col sm:flex-row gap-4">
              <Button 
                size="lg" 
                className="inline-flex items-center gap-2 bg-purple-600 hover:bg-purple-700 text-white px-8 py-3 text-lg"
              >
                <Download size={20} />
                Download Now
              </Button>
              <Button 
                variant="outline" 
                size="lg"
                className="px-8 py-3 text-lg"
              >
                View Demo
              </Button>
            </div>
          </motion.div>

          {/* Feature cards grid */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.6, delay: 0.2, ease: "easeOut" }}
            className="grid grid-cols-1 gap-4 sm:grid-cols-2"
          >
            {[
              {
                icon: Search,
                title: "Advanced Search",
                description: "Full-text search across posts, comments with filters"
              },
              {
                icon: Database,
                title: "Offline Storage",
                description: "Local-first architecture with full offline support"
              },
              {
                icon: Zap,
                title: "Fast Performance",
                description: "Indexed search running at native speed"
              },
              {
                icon: Database,
                title: "Export & Sync",
                description: "Easily export data and sync across devices"
              }
            ].map((feature, index) => (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4, delay: 0.3 + index * 0.1 }}
              >
                <Card className="border-0 shadow-lg dark:bg-gray-800/50 hover:shadow-xl transition-all duration-300">
                  <CardHeader className="pb-3">
                    <CardTitle className="flex items-center gap-2 text-base font-semibold">
                      <feature.icon size={16} className="text-purple-600" />
                      {feature.title}
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <CardDescription className="text-sm">
                      {feature.description}
                    </CardDescription>
                  </CardContent>
                </Card>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </div>
    </section>
  )
}