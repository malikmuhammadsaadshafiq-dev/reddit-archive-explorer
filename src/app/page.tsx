import { HeroSection } from '@/components/hero-section'
import { SetupWizard } from '@/components/setup-wizard'
import { SystemRequirements } from '@/components/system-requirements'
import { Footer } from '@/components/footer'

export default function LandingPage() {
  return (
    <div className="min-h-[100dvh] w-full bg-white dark:bg-gray-950">
      <HeroSection />
      <SetupWizard />
      <SystemRequirements />
      <Footer />
    </div>
  )
}