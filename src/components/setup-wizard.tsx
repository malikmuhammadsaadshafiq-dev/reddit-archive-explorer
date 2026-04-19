'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Check, ChevronRight, Download, Github, Settings, CloudX } from 'lucide-react'
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from './ui/card'
import { Button } from './ui/button'

const steps = [
  {
    title: "Download & Install",
    description: "Get the latest release from GitHub",
    icon: Download,
  },
  {
    title: "Configure Database",
    description: "Set up your local SQLite database",
    icon: Database,
  },
  {
    title: "Select Subreddits",
    description: "Choose which communities to archive",
    icon: Settings,
  },
  {
    title: "Start Archiving",
    description: "Begin your Reddit data collection",
    icon: CloudX,
  }
]

export function SetupWizard() {
  const [currentStep, setCurrentStep] = useState(0)

  return (
    <section className="py-20 bg-gray-50 dark:bg-gray-900/50">
      <div className="mx-auto max-w-4xl px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="text-center space-y-4 mb-12"
        >
          <h2 className="text-4xl font-bold tracking-tight text-gray-900">
            4-Step Setup Process
          </h2>
          <p className="text-lg text-gray-600 dark:text-gray-400 max-w-2xl mx-auto">
            Get your Reddit archive running in minutes with our streamlined setup wizard
          </p>
        </motion.div>

        <div className="space-y-8">
          {steps.map((step, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.5, delay: index * 0.1 }}
            >
              <Card 
                className={cn(
                  "relative overflow-hidden transition-all duration-300",
                  currentStep === index && "ring-2 ring-purple-600 shadow-lg",
                  currentStep > index && "opacity-60"
                )}
              >
                <div className="flex gap-6 p-6">
                  <div className="flex-shrink-0">
                    <div className={cn(
                      "w-10 h-10 rounded-full flex items-center justify-center",
                      currentStep === index ? "bg-purple-600 text-white" : 
                      currentStep > index ? "bg-green-500 text-white" : "bg-gray-200 dark:bg-gray-700"
                    )}>
                      {currentStep > index ? (
                        <Check size={16} />
                      ) : (
                        <step.icon size={16} />
                      )}
                    </div>
                  </div>
                  
                  <div className="flex-1">
                    <CardTitle className="text-xl mb-2">{step.title}</CardTitle>
                    <CardDescription>{step.description}</CardDescription>
                    
                    <AnimatePresence mode="wait">
                      {currentStep === index && (
                        <motion.div
                          initial={{ opacity: 0, height: 0 }}
                          animate={{ opacity: 1, height: "auto" }}
                          exit={{ opacity: 0, height: 0 }}
                          className="mt-4 space-y-3"
                        >
                          {index === 0 && (
                            <div className="flex gap-3">
                              <Button 
                                className="bg-black hover:bg-gray-800 text-white"
                                onClick={() => window.open('https://github.com', '_blank')}
                              >
                                <Github size={16} className="mr-2" />
                                GitHub Releases
                              </Button>
                              <Button variant="outline">Download .zip</Button>
                            </div>
                          )}
                          
                          {index === 1 && (
                            <div className="bg-gray-50 dark:bg-gray-900 rounded-lg p-3 font-mono text-sm">
                              <code>npm run setup-db</code>
                            </div>
                          )}
                          
                          {index === 2 && (
                            <p className="text-sm text-gray-600 dark:text-gray-400">
                              Use the configuration UI to select subreddits and post categories.
                            </p>
                          )}
                          
                          {index === 3 && (
                            <Button className="bg-green-600 hover:bg-green-700 text-white">
                              Start Archiving
                            </Button>
                          )}
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </div>
                  
                  {currentStep === index && (
                    <Button 
                      variant="ghost" 
                      size="sm"
                      onClick={() => setCurrentStep(index + 1)}
                      className="ml-auto self-start"
                    >
                      <ChevronRight size={16} />
                    </Button>
                  )}
                </div>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}