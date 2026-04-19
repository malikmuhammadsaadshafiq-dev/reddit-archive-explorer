import { Navigation } from '@/components/navigation'

export default function SearchLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <div className="min-h-[100dvh] w-full bg-gray-50 dark:bg-gray-950">
      <Navigation />
      <div className="pt-16">
        {children}
      </div>
    </div>
  )
}