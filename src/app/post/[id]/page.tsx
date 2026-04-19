'use client'

import { useState } from 'react'
import { ArrowUp, MessageSquare, Share2, Bookmark, Flag, MoreVertical } from 'lucide-react'
import { Card, CardContent, CardDescription } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { formatNumber, getTimeAgo, truncateText } from '@/lib/utils'

// Sample data - in real app, this would come from API
const postData = {
  id: '1',
  title: 'After 3 years of development, my indie game finally launched on Steam',
  author: 'IndieDevCreator',
  subreddit: 'r/gamedev',
  score: 2847,
  num_comments: 156,
  created_utc: '2024-01-15T10:30:00Z',
  selftext: `After 3 long years of development, my pixel art adventure game "Astral Odyssey" just launched on Steam! This has been a dream of mine since I was 12, and I can't believe it's finally here.

The game is a story-driven exploration adventure set in a mysterious galaxy where you play as an intergalactic cartographer mapping undiscovered worlds. Every planet has unique ecosystems, ancient ruins, and hidden stories.

\`\`\`javascript
// Here's a tiny snippet of the procedural generation system
function generatePlanet(seed) {
  const noise = createNoiseGenerator(seed);
  const terrain = noise.octaves(4).frequency(0.02);
  return {
    height: terrain.heightMap(),
    temperature: noise.frequency(0.01).range(-50, 50),
    humidity: noise.seed(seed + 1).range(10, 90)
  };
}
\`\`\`

Some key features:
- 🌍 50+ unique planets to explore
- 🔍 Deep environmental storytelling
- 🎵 Original soundtrack (3+ hours)
- 🎨 Hand-crafted pixel art (5000+ sprites)
- 🗺️ Procedural universe generation

If you're interested, here's the Steam page: [Astral Odyssey](link)
I'd love to answer any questions about the development process! It was a wild journey through burnout, imposter syndrome, and ultimately pure excitement.

Edit: Thank you all so much for the incredible support! I'm reading every single comment and trying to respond to questions. This community has been such a huge source of inspiration.`,
  awards: [
    { type: 'gold', count: 3, icon: '🏆' },
    { type: 'platinum', count: 1, icon: '💎' },
    { type: 'helpful', count: 5, icon: '⭐' }
  ],
  is_self: true,
  url: 'https://reddit.com/r/gamedev/comments/ashdfl',
  permalink: '/r/gamedev/comments/ashdfl/'
}

const sampleComments = [
  {
    id: 'c1',
    author: 'PixelGamer88',
    created_utc: '2024-01-15T11:42:00Z',
    body: 'This is incredible! Love the art style. How did you handle the soundtrack composition? Did you work with a composer or did it yourself?',
    score: 847,
    replies: [
      {
        id: 'c1-1',
        author: 'IndieDevCreator',
        created_utc: '2024-01-15T12:05:00Z',
        body: 'Thanks! I actually composed most of it myself using FL Studio. Spent about 6 months learning music theory and sound design. The ambient tracks were the hardest - wanted to capture that cosmic loneliness feeling.',
        score: 324,
        replies: []
      }
    ]
  },
  {
    id: 'c2',
    author: 'DevLife_Advice',
    created_utc: '2024-01-15T11:55:00Z',
    body: 'Congrats on the launch! What was your biggest challenge in the final month before release?',
    score: 156,
    replies: [
      {
        id: 'c2-1',
        author: 'IndieDevCreator',
        created_utc: '2024-01-15T12:10:00Z',
        body: 'Great question! Final month was **launch paralysis** - constantly finding tiny bugs and feeling like it was never ready. Had to learn to accept "good enough" and focus on critical fixes only.',
        score: 89,
        replies: []
      }
    ]
  }
]

export default function PostPage({ params }: { params: { id: string } }) {
  const [showAll, setShowAll] = useState(false)
  const post = postData // In real app, fetch based on params.id

  const renderComment = (comment: any, depth = 0) => (
    <div key={comment.id} className={`${depth > 0 ? 'ml-8 border-l-2 border-gray-200 dark:border-gray-700 pl-4' : ''}`}>
      <div className="py-3">
        <div className="flex items-center gap-2 text-sm mb-2">
          <span className="font-medium">u/{comment.author}</span>
          <span className="text-gray-500">•</span>
          <span className="text-gray-500">{getTimeAgo(comment.created_utc)}</span>
        </div>
        
        <div className="text-sm text-gray-800 dark:text-gray-200 leading-relaxed">
          {comment.body.split('\n').map((line, i) => (
            <p key={i} className="mb-2">{line || '\u00A0'}</p>
          ))}
        </div>
        
        <div className="flex items-center gap-4 mt-3 text-xs">
          <button className="flex items-center gap-1 hover:bg-gray-100 dark:hover:bg-gray-800 p-1 rounded">
            <ArrowUp size={12} />
            {formatNumber(comment.score)}
          </button>
          <button className="hover:text-purple-600">Reply</button>
          <button className="hover:text-purple-600">Share</button>
        </div>
      </div>
      
      {comment.replies && comment.replies.map(reply => renderComment(reply, depth + 1))}
    </div>
  )

  return (
    <div className="min-h-[100dvh] w-full bg-gray-50 dark:bg-gray-950">
      <div className="mx-auto max-w-4xl px-6 py-8 lg:px-8">
        {/* Post Header */}
        <div className="mb-6">
          <div className="flex items-center text-sm mb-3">
            <span className="text-blue-600 font-medium">{post.subreddit}</span>
            <span className="mx-2 text-gray-400">•</span>
            <span className="text-gray-600">Posted by u/{post.author}</span>
            <span className="mx-2 text-gray-400">•</span>
            <span className="text-gray-600">{getTimeAgo(post.created_utc)}</span>
          </div>
        </div>

        {/* Post Content */}
        <Card className="mb-6">
          <CardContent className="p-6">
            <div className="flex items-start gap-4">
              {/* Vote Section */}
              <div className="flex flex-col items-center space-y-2 flex-shrink-0">
                <Button size="sm" variant="ghost" className="p-1 hover:bg-orange-100 dark:hover:bg-orange-900/20">
                  <ArrowUp size={16} className="text-orange-600" />
                </Button>
                <span className="font-bold text-orange-600">{formatNumber(post.score)}</span>
                <Button size="sm" variant="ghost" className="p-1 hover:bg-blue-100 dark:hover:bg-blue-900/20">
                  <ArrowUp size={16} className="text-blue-600 rotate-180" />
                </Button>
              </div>

              {/* Post Content */}
              <div className="flex-1">
                <h1 className="text-2xl font-bold mb-4 leading-tight">
                  {post.title}
                </h1>

                {post.selftext && (
                  <div className="prose dark:prose-invert max-w-none text-sm leading-relaxed">
                    {post.selftext.split('\n\n').map((paragraph, i) => (
                      <p key={i} className="mb-4">{paragraph}</p>
                    ))}
                  </div>
                )}

                {/* Awards */}
                {post.awards && post.awards.length > 0 && (
                  <div className="flex items-center gap-2 mt-4">
                    {post.awards.map((award) => (
                      <span 
                        key={award.type}
                        className="inline-flex items-center gap-1 text-xs bg-yellow-100 dark:bg-yellow-900/30 text-yellow-800 dark:text-yellow-200 px-2 py-1 rounded-full"
                      >
                        {award.icon} {award.count}
                      </span>
                    ))}
                  </div>
                )}

                {/* Action Bar */}
                <div className="flex items-center gap-6 mt-6 pt-4 border-t">
                  <Button size="sm" variant="ghost" className="flex items-center gap-2">
                    <MessageSquare size={16} />
                    <span className="text-sm">{formatNumber(post.num_comments)} Comments</span>
                  </Button>
                  <Button size="sm" variant="ghost" className="flex items-center gap-2">
                    <Share2 size={16} />
                    <span className="text-sm">Share</span>
                  </Button>
                  <Button size="sm" variant="ghost" className="flex items-center gap-2">
                    <Bookmark size={16} />
                    <span className="text-sm">Save</span>
                  </Button>
                  <Button size="sm" variant="ghost" className="flex items-center gap-2">
                    <MoreVertical size={16} />
                  </Button>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Comments Section */}
        <div>
          <h2 className="text-xl font-semibold mb-4">
            Comments ({formatNumber(post.num_comments)})
          </h2>
          
          <Card>
            <CardContent className="p-6">
              {sampleComments.slice(0, showAll ? sampleComments.length : 2).map(comment => 
                renderComment(comment)
              )}
              
              {!showAll && sampleComments.length > 2 && (
                <Button 
                  variant="ghost" 
                  onClick={() => setShowAll(true)}
                  className="mt-4"
                >
                  Show all {sampleComments.length} comments
                </Button>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}