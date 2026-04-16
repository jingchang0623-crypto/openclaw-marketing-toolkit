#!/usr/bin/env python3
"""
OpenClaw Trending Tracker
Track AI/OpenClaw trending topics across multiple platforms.

Usage:
    python trending-tracker.py --all
    python trending-tracker.py --platforms github,reddit,hackernews
    python trending-tracker.py --output trending-2025-04-17.json
"""

import argparse
import json
import sys
import urllib.request
from datetime import datetime, timedelta
from typing import Dict, List, Optional


class TrendingTracker:
    """Track trending topics across platforms."""
    
    PLATFORMS = ['github', 'reddit', 'hackernews', 'devto']
    
    def __init__(self):
        self.results = {}
        
    def track_github(self, query: str = "openclaw") -> List[Dict]:
        """Track GitHub trending repositories."""
        print("🔍 Tracking GitHub...")
        
        results = []
        
        try:
            # GitHub API search for recently updated repos
            url = f"https://api.github.com/search/repositories?q={query}+stars:>10+sort:updated&per_page=20"
            headers = {'User-Agent': 'OpenClaw-Trending-Tracker/1.0'}
            req = urllib.request.Request(url, headers=headers)
            
            with urllib.request.urlopen(req, timeout=15) as response:
                data = json.loads(response.read().decode('utf-8'))
                
                for item in data.get('items', []):
                    results.append({
                        'platform': 'github',
                        'title': item['full_name'],
                        'url': item['html_url'],
                        'description': item['description'] or 'No description',
                        'stars': item['stargazers_count'],
                        'updated': item['updated_at'][:10],
                        'language': item['language'] or 'Unknown'
                    })
        except Exception as e:
            print(f"⚠️ GitHub tracking failed: {e}")
        
        return results
    
    def track_reddit(self, subreddit: str = "OpenClaw") -> List[Dict]:
        """Track Reddit posts."""
        print("🔍 Tracking Reddit r/OpenClaw...")
        
        results = []
        
        try:
            # Reddit RSS feed (no auth required for public feeds)
            url = f"https://www.reddit.com/r/{subreddit}/hot.json?limit=10"
            headers = {'User-Agent': 'OpenClaw-Trending-Tracker/1.0'}
            req = urllib.request.Request(url, headers=headers)
            
            with urllib.request.urlopen(req, timeout=15) as response:
                data = json.loads(response.read().decode('utf-8'))
                
                for post in data.get('data', {}).get('children', []):
                    p = post['data']
                    results.append({
                        'platform': 'reddit',
                        'title': p['title'][:100],
                        'url': f"https://reddit.com{p['permalink']}",
                        'description': p.get('selftext', '')[:200] + '...' if len(p.get('selftext', '')) > 200 else p.get('selftext', ''),
                        'score': p['score'],
                        'comments': p['num_comments'],
                        'updated': datetime.fromtimestamp(p['created_utc']).strftime('%Y-%m-%d')
                    })
        except Exception as e:
            print(f"⚠️ Reddit tracking failed: {e}")
        
        return results
    
    def track_hackernews(self) -> List[Dict]:
        """Track Hacker News."""
        print("🔍 Tracking Hacker News...")
        
        results = []
        keywords = ['openclaw', 'ai agent', 'llm']
        
        try:
            # HN Algolia API
            url = f"https://hn.algolia.com/api/v1/search?query=openclaw&hitsPerPage=10&tags=story"
            headers = {'User-Agent': 'OpenClaw-Trending-Tracker/1.0'}
            req = urllib.request.Request(url, headers=headers)
            
            with urllib.request.urlopen(req, timeout=15) as response:
                data = json.loads(response.read().decode('utf-8'))
                
                for hit in data.get('hits', []):
                    results.append({
                        'platform': 'hackernews',
                        'title': hit['title'],
                        'url': hit.get('url') or f"https://news.ycombinator.com/item?id={hit['objectID']}",
                        'description': hit.get('story_text', '')[:150] + '...' if hit.get('story_text') else '',
                        'points': hit['points'],
                        'comments': hit['num_comments'],
                        'updated': hit['created_at'][:10]
                    })
        except Exception as e:
            print(f"⚠️ Hacker News tracking failed: {e}")
        
        return results
    
    def track_devto(self) -> List[Dict]:
        """Track Dev.to articles."""
        print("🔍 Tracking Dev.to...")
        
        results = []
        
        try:
            url = "https://dev.to/api/articles?tag=ai&per_page=10"
            headers = {'User-Agent': 'OpenClaw-Trending-Tracker/1.0'}
            req = urllib.request.Request(url, headers=headers)
            
            with urllib.request.urlopen(req, timeout=15) as response:
                articles = json.loads(response.read().decode('utf-8'))
                
                for article in articles[:10]:
                    results.append({
                        'platform': 'devto',
                        'title': article['title'],
                        'url': article['url'],
                        'description': article['description'][:200] + '...' if len(article.get('description', '')) > 200 else article.get('description', ''),
                        'reactions': article.get('public_reactions_count', 0),
                        'comments': article.get('comments_count', 0),
                        'updated': article['published_at'][:10] if article.get('published_at') else 'Unknown'
                    })
        except Exception as e:
            print(f"⚠️ Dev.to tracking failed: {e}")
        
        return results
    
    def track_all(self, platforms: Optional[List[str]] = None) -> Dict:
        """Track all platforms."""
        platforms = platforms or self.PLATFORMS
        
        all_results = {
            'timestamp': datetime.now().isoformat(),
            'date': datetime.now().strftime('%Y-%m-%d'),
            'platforms': {}
        }
        
        if 'github' in platforms:
            all_results['platforms']['github'] = self.track_github()
            all_results['platforms']['github_skills'] = self.track_github(query="openclaw-skill")
        
        if 'reddit' in platforms:
            all_results['platforms']['reddit'] = self.track_reddit('OpenClaw')
        
        if 'hackernews' in platforms:
            all_results['platforms']['hackernews'] = self.track_hackernews()
        
        if 'devto' in platforms:
            all_results['platforms']['devto'] = self.track_devto()
        
        return all_results
    
    def generate_report(self, data: Dict, format: str = 'json') -> str:
        """Generate trending report."""
        if format == 'json':
            return json.dumps(data, indent=2, ensure_ascii=False)
        
        elif format == 'html':
            return self._generate_html_report(data)
        
        elif format == 'md':
            return self._generate_markdown_report(data)
        
        return json.dumps(data, indent=2)
    
    def _generate_markdown_report(self, data: Dict) -> str:
        """Generate markdown report."""
        lines = [
            '# 🔥 AI 热点趋势报告',
            '',
            f'**生成时间**: {data["timestamp"]}',
            f'**数据来源**: GitHub, Reddit, Hacker News, Dev.to',
            ''
        ]
        
        # GitHub section
        github_data = data.get('platforms', {}).get('github', [])
        if github_data:
            lines.extend(['## 📦 GitHub 热门项目', ''])
            for i, repo in enumerate(github_data[:5], 1):
                lines.extend([
                    f"{i}. **[{repo['title']}]({repo['url']})**",
                    f"   - ⭐ {repo['stars']} | 📝 {repo['language']} | 📅 {repo['updated']}",
                    f"   - {repo['description']}",
                    ''
                ])
        
        # Reddit section
        reddit_data = data.get('platforms', {}).get('reddit', [])
        if reddit_data:
            lines.extend(['## 💬 Reddit 热门讨论', ''])
            for i, post in enumerate(reddit_data[:5], 1):
                lines.extend([
                    f"{i}. **[{post['title']}]({post['url']})**",
                    f"   - 👍 {post['score']} | 💬 {post['comments']} 评论",
                    ''
                ])
        
        # Hacker News section
        hn_data = data.get('platforms', {}).get('hackernews', [])
        if hn_data:
            lines.extend(['## 📰 Hacker News', ''])
            for i, story in enumerate(hn_data[:5], 1):
                lines.extend([
                    f"{i}. **[{story['title']}]({story['url']})**",
                    f"   - ⭐ {story['points']} | 💬 {story['comments']} 评论",
                    ''
                ])
        
        lines.extend([
            '---',
            '',
            f'*本报告由 [OpenClaw Marketing Toolkit](https://github.com/jingchang0623-crypto/openclaw-marketing-toolkit) 自动生成*',
            f'*更多AI资讯请访问 [妙趣AI](https://miaoquai.com)*'
        ])
        
        return '\n'.join(lines)
    
    def _generate_html_report(self, data: Dict) -> str:
        """Generate HTML report."""
        # Simplified HTML generation
        return self._generate_markdown_report(data)


def main():
    parser = argparse.ArgumentParser(description='OpenClaw Trending Tracker')
    parser.add_argument('--platforms', help='Comma-separated platforms (github,reddit,hackernews,devto)')
    parser.add_argument('--all', action='store_true', help='Track all platforms')
    parser.add_argument('--output', '-o', help='Output file')
    parser.add_argument('--format', choices=['json', 'html', 'md'], default='json', help='Output format')
    
    args = parser.parse_args()
    
    tracker = TrendingTracker()
    
    if args.all:
        platforms = None
    elif args.platforms:
        platforms = args.platforms.split(',')
    else:
        platforms = ['github']
    
    print(f"🚀 Starting trending tracking for: {', '.join(platforms or tracker.PLATFORMS)}")
    print()
    
    data = tracker.track_all(platforms)
    
    report = tracker.generate_report(data, args.format)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\n✅ Report saved to: {args.output}")
    else:
        print(report)
    
    # Summary
    total_items = sum(len(items) for items in data.get('platforms', {}).values() if isinstance(items, list))
    print(f"\n📊 Summary: Found {total_items} trending items")


if __name__ == '__main__':
    main()
