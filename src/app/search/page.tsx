'use client'

import { useState } from 'react'
import { Search, Filter, Calendar, Award, MessageSquare, ThumbsUp } from 'lucide-react'
import { Input } from '@/components/ui/input'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { formatNumber, formatDate, getTimeAgo, truncateText } from '@/lib/utils'

// Sample data - in real app, this would come from API
const samplePosts = [
  {
    id: '1',
    title: 'After 3 years of development, my indie game finally launched on Steam',
    author: 'IndieDevCreator',
    subreddit: 'r/gamedev',
    score: 2847,
    num_comments: 156,
    created_utc: '2024-01-15T10:30:00Z',
    selftext: 'After 3 long years of development, my pixel art adventure game "Astral Odyssey" just launched on Steam! This has been a dream of mine...',
    awards: [{ type: 'gold', count: 1 }, { type: 'platinum', count: 1 }]
  },
  {
    id: '2',
    title: 'TIL that the average person will spend 6 months of their life waiting at red lights',
    author: 'TIL_bot',
    subreddit: 'r/todayilearned',
    score: 8932,
    num_comments: 432,
    created_utc: '2024-01-14T15:45:00Z',
    selftext: 'Source: A 2017 study by the American Automobile Association found that the average driver spends about 38 hours per year...',
  },
  {
    id: '3',
    title: 'Ask HN: What are you working on this weekend?',
    author: 'startup_life',
    subreddit: 'r/startups',
    score: 64,
    num_comments: 23,
    created_utc: '2024-01-15T08:20:00Z',
    selftext: 'Starting a new project around document automation. Looking for feedback on initial concept and potential users!',
  }
]

type SearchFilters = {
  subreddits: string[]
  dateRange: string
  minScore: number
  type: 'all' | 'posts' | 'comments'
}

export default function SearchPage() {
  const [searchQuery, setSearchQuery] = useState('')
  const [results, setResults] = useState(samplePosts)
  const [filters, setFilters] = useState<SearchFilters>({
    subreddits: [],
    dateRange: 'all',
    minScore: 0,
    type: 'all'
  })

  const handleSearch = () => {
    // Filter results based on search query and filters
    const filtered = samplePosts.filter(post => {
      const matchesQuery = !searchQuery || 
        post.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
        post.selftext.toLowerCase().includes(searchQuery.toLowerCase()) ||
        post.author.toLowerCase().includes(searchQuery.toLowerCase())
     
      const matchesSubreddit = !filters.subreddits.length || 
        filters.subreddits.includes(post.subreddit)
      
      return matchesQuery && matchesSubreddit && post.score >= filters.minScore
    })
    
    setResults(filtered)
  }

  return (
    <div className="min-h-[100dvh] w-full bg-gray-50 dark:bg-gray-950">
      <div className="mx-auto max-w-7xl px-6 py-12 lg:px-8">
        {/* Search Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold tracking-tight mb-4">Search Reddit Archive</h1>
          <div className="flex flex-col lg:flex-row gap-4 items-start">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={20} />
              <Input
                placeholder="Search posts, comments, users..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
                className="pl-10 pr-4 py-6 text-lg"
              />
            </div>
            <Button 
              onClick={handleSearch}
              size="lg"
              className="bg-purple-600 hover:bg-purple-700"
            >
              Search
            </Button>
          </div>
        </div>

        {/* Filters */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Filter size={16} />
              Filters
            </CardTitle>
          </CardHeader>
          <CardContent className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div>
              <label className="text-sm font-medium mb-1 block">Type</label>
              <select 
                className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                value={filters.type}
                onChange={(e) => setFilters({...filters, type: e.target.value as any})}
              >
                <option value="all">All Content</option>
                <option value="posts">Posts Only</option>
                <option value="comments">Comments Only</option>
              </select>
            </div>
            
            <div>
              <label className="text-sm font-medium mb-1 block">Date Range</label>
              <select 
                className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                value={filters.dateRange}
                onChange={(e) => setFilters({...filters, dateRange: e.target.value})}
              >
                <option value="all">All Time</option>
                <option value="day">Past 24 hours</option>
                <option value="week">Past week</option>
                <option value="month">Past month</option>
                <option value="year">Past year</option>
              </select>
            </div>
            
            <div>
              <label className="text-sm font-medium mb-1 block">Min Score</label>
              <Input
                type="number"
                min="0"
                value={filters.minScore}
                onChange={(e) => setFilters({...filters, minScore: parseInt(e.target.value) || 0})}
                placeholder="≥ 0"
                className="px-3 py-2"
              />
            </div>
            
            <div>
              <label className="text-sm font-medium mb-1 block">Subreddit</label>
              <select className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm">
                <option value="">All Subreddits</option>
                <option value="r/gamedev">r/gamedev</option>
                <option value="r/todayilearned">r/todayilearned</option>
                <option value="r/startups">r/startups</option>
              </select>
            </div>
          </CardContent>
        </Card>

        {/* Results */}
        <div className="space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-2xl font-semibold">
              {results.length} results for "{searchQuery || 'all content'}"
            </h2>
          </div>

          {results.map((post) => (
            <Card key={post.id} className="hover:shadow-lg transition-shadow">
              <CardContent className="p-6">
                <div className="flex items-start gap-4">
                  {/* Vote area */}
                  <div className="flex flex-col items-center space-y-2 flex-shrink-0">
                    <div className="text-lg font-bold text-orange-600 flex items-center gap-1">
                      <ThumbsUp size={16} />
                      {formatNumber(post.score)}
                    </div>
                  </div>

                  {/* Post content */}
                  <div className="flex-1">
                    <div className="flex items-center gap-2 text-sm text-gray-600 mb-2">
                      <span className="font-medium text-blue-600">{post.subreddit}</span>
                      <span>•</span>
                      <span>{getTimeAgo(post.created_utc)}</span>
                      <span>•</span>
                      <span>by {post.author}</span>
                    </div>

                    <h3 className="text-xl font-semibold mb-3 hover:text-purple-600 cursor-pointer">
                      {post.title}
                    </h3>

                    <p className="text-gray-600 dark:text-gray-400 mb-4 line-clamp-3">
                      {truncateText(post.selftext, 200)}
                    </p>

                    <div className="flex items-center gap-4 text-sm text-gray-500">
                      <div className="flex items-center gap-1">
                        <MessageSquare size={16} />
                        {formatNumber(post.num_comments)} comments
                      </div>
                      {post.awards && post.awards.length > 0 && (
                        <div className="flex items-center gap-1">
                          <Award size={16} />
                          Awards
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {results.length === 0 && (
          <div className="text-center py-12">
            <Search size={48} className="mx-auto text-gray-400 mb-4" />
            <h3 className="text-lg font-semibold mb-2">No results found</h3>
            <p className="text-gray-600">
              Try adjusting your search terms or filters to find what you're looking for.
            </p>
          </div>
        )}
      </div>
    </div>
  )
}