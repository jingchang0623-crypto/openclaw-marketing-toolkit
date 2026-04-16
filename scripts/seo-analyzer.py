#!/usr/bin/env python3
"""
OpenClaw SEO Analyzer
Analyze website SEO metrics and generate optimization reports.

Usage:
    python seo-analyzer.py --url https://example.com
    python seo-analyzer.py --sitemap https://example.com/sitemap.xml --output report.html
"""

import argparse
import json
import re
import sys
import urllib.request
from urllib.parse import urljoin, urlparse
from html.parser import HTMLParser
from typing import Dict, List, Optional, Set
import xml.etree.ElementTree as ET


class SEOAnalyzer:
    """SEO Analysis tool for websites."""
    
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.parsed_base = urlparse(self.base_url)
        self.results = []
        self.visited_urls: Set[str] = set()
        
    def fetch_page(self, url: str) -> Optional[str]:
        """Fetch page content."""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (compatible; OpenClaw-SEO-Bot/1.0)'
            }
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as response:
                return response.read().decode('utf-8', errors='ignore')
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def analyze_meta_tags(self, html: str) -> Dict:
        """Analyze meta tags."""
        # Simple regex-based extraction (production would use BeautifulSoup)
        meta_analysis = {
            'has_title': bool(re.search(r'<title[^>]*>(.*?)</title>', html, re.I)),
            'has_description': bool(re.search(r'<meta[^>]*name=["\']description["\']', html, re.I)),
            'has_viewport': bool(re.search(r'<meta[^>]*name=["\']viewport["\']', html, re.I)),
            'has_charset': bool(re.search(r'<meta[^>]*charset=', html, re.I)),
            'has_og_tags': bool(re.search(r'<meta[^>]*property=["\']og:', html, re.I)),
            'title_length': 0,
            'description_length': 0
        }
        
        # Extract title length
        title_match = re.search(r'<title[^>]*>(.*?)</title>', html, re.I)
        if title_match:
            meta_analysis['title_length'] = len(title_match.group(1))
            meta_analysis['title_text'] = title_match.group(1)
        
        # Extract description
        desc_match = re.search(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)', html, re.I)
        if desc_match:
            meta_analysis['description_length'] = len(desc_match.group(1))
            meta_analysis['description_text'] = desc_match.group(1)
        
        return meta_analysis
    
    def analyze_headings(self, html: str) -> Dict:
        """Analyze heading structure."""
        headings = {}
        for level in range(1, 7):
            pattern = rf'<h{level}[^>]*>(.*?)</h{level}>'
            matches = re.findall(pattern, html, re.I | re.DOTALL)
            headings[f'h{level}'] = len(matches)
            if level == 1 and matches:
                headings['h1_text'] = re.sub(r'<[^>]+>', '', matches[0]).strip()[:100]
        
        # Check for common issues
        headings['has_h1'] = headings.get('h1', 0) > 0
        headings['multiple_h1'] = headings.get('h1', 0) > 1
        headings['missing_hierarchy'] = headings.get('h2', 0) == 0 and headings.get('h1', 0) > 0
        
        return headings
    
    def analyze_images(self, html: str) -> Dict:
        """Analyze image alt texts."""
        img_pattern = r'<img[^>]*>'
        images = re.findall(img_pattern, html, re.I)
        
        total_images = len(images)
        images_with_alt = 0
        images_without_alt = 0
        
        for img in images:
            if re.search(r'alt=["\'][^"\']*["\']', img, re.I):
                images_with_alt += 1
            else:
                images_without_alt += 1
        
        return {
            'total_images': total_images,
            'images_with_alt': images_with_alt,
            'images_without_alt': images_without_alt,
            'alt_coverage': round((images_with_alt / total_images * 100), 1) if total_images > 0 else 100
        }
    
    def analyze_links(self, html: str, base_url: str) -> Dict:
        """Analyze internal and external links."""
        link_pattern = r'<a[^>]*href=["\']([^"\']+)["\'][^>]*>'
        links = re.findall(link_pattern, html, re.I)
        
        internal_links = 0
        external_links = 0
        broken_links = []
        
        for link in links:
            if link.startswith('#') or link.startswith('javascript:'):
                continue
            
            full_url = urljoin(base_url, link)
            parsed = urlparse(full_url)
            
            if parsed.netloc == self.parsed_base.netloc:
                internal_links += 1
            else:
                external_links += 1
        
        return {
            'total_links': len(links),
            'internal_links': internal_links,
            'external_links': external_links,
            'has_nav': internal_links > 0
        }
    
    def analyze_page(self, url: str) -> Dict:
        """Perform full page analysis."""
        print(f"Analyzing: {url}")
        html = self.fetch_page(url)
        
        if not html:
            return {'url': url, 'error': 'Failed to fetch page'}
        
        analysis = {
            'url': url,
            'meta': self.analyze_meta_tags(html),
            'headings': self.analyze_headings(html),
            'images': self.analyze_images(html),
            'links': self.analyze_links(html, url)
        }
        
        # Calculate overall score
        score = 100
        issues = []
        
        if not analysis['meta']['has_title']:
            score -= 15
            issues.append('Missing title tag')
        elif analysis['meta']['title_length'] < 30 or analysis['meta']['title_length'] > 60:
            score -= 5
            issues.append(f"Title length ({analysis['meta']['title_length']}) not optimal (30-60 chars)")
        
        if not analysis['meta']['has_description']:
            score -= 15
            issues.append('Missing meta description')
        elif analysis['meta']['description_length'] < 120 or analysis['meta']['description_length'] > 160:
            score -= 5
            issues.append(f"Description length not optimal (120-160 chars)")
        
        if not analysis['meta']['has_viewport']:
            score -= 10
            issues.append('Missing viewport meta tag (mobile issues)')
        
        if analysis['headings']['multiple_h1']:
            score -= 10
            issues.append('Multiple H1 tags found')
        elif not analysis['headings']['has_h1']:
            score -= 10
            issues.append('Missing H1 tag')
        
        if analysis['images']['alt_coverage'] < 80:
            score -= 10
            issues.append(f"Low image alt coverage ({analysis['images']['alt_coverage']}%)")
        
        analysis['score'] = max(0, score)
        analysis['issues'] = issues
        analysis['status'] = 'good' if score >= 80 else 'needs_improvement' if score >= 50 else 'poor'
        
        return analysis
    
    def get_sitemap_urls(self, sitemap_url: str) -> List[str]:
        """Extract URLs from sitemap."""
        urls = []
        html = self.fetch_page(sitemap_url)
        
        if not html:
            return urls
        
        try:
            root = ET.fromstring(html)
            # Handle both sitemapindex and urlset
            for url_elem in root.iter():
                if url_elem.tag.endswith('loc'):
                    urls.append(url_elem.text)
        except:
            # Fallback: regex extraction
            urls = re.findall(r'<loc>([^<]+)</loc>', html)
        
        return urls[:50]  # Limit to 50 URLs
    
    def generate_report(self, analyses: List[Dict], output_format: str = 'json') -> str:
        """Generate analysis report."""
        if output_format == 'json':
            return json.dumps(analyses, indent=2, ensure_ascii=False)
        
        elif output_format == 'html':
            html_template = self._get_html_template()
            avg_score = sum(a.get('score', 0) for a in analyses) / len(analyses) if analyses else 0
            
            rows = []
            for analysis in analyses:
                status_color = {'good': '#28a745', 'needs_improvement': '#ffc107', 'poor': '#dc3545'}
                color = status_color.get(analysis.get('status'), '#6c757d')
                
                rows.append(f"""
                <tr>
                    <td><a href="{analysis['url']}">{analysis['url'][:60]}...</a></td>
                    <td style="color: {color}; font-weight: bold;">{analysis.get('score', 'N/A')}</td>
                    <td>{len(analysis.get('issues', []))}</td>
                    <td>{', '.join(analysis.get('issues', [])[:2])}</td>
                </tr>
                """)
            
            return html_template.format(
                date=__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M'),
                avg_score=round(avg_score, 1),
                total_pages=len(analyses),
                table_rows='\n'.join(rows)
            )
        
        else:  # markdown
            lines = ['# SEO Analysis Report\n']
            for analysis in analyses:
                lines.append(f"\n## {analysis['url']}")
                lines.append(f"**Score**: {analysis.get('score', 'N/A')}/100")
                lines.append(f"**Status**: {analysis.get('status', 'unknown')}")
                if analysis.get('issues'):
                    lines.append("\n**Issues**:")
                    for issue in analysis['issues']:
                        lines.append(f"- ⚠️ {issue}")
            return '\n'.join(lines)
    
    def _get_html_template(self) -> str:
        """Get HTML report template."""
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SEO Analysis Report - {date}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; background: #f5f5f5; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 10px; margin-bottom: 30px; }}
        .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }}
        .stat-card {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .stat-value {{ font-size: 2em; font-weight: bold; color: #667eea; }}
        table {{ width: 100%; background: white; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        th, td {{ padding: 15px; text-align: left; border-bottom: 1px solid #eee; }}
        th {{ background: #667eea; color: white; }}
        tr:hover {{ background: #f8f9fa; }}
        a {{ color: #667eea; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
        .footer {{ text-align: center; margin-top: 30px; color: #666; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🔍 SEO Analysis Report</h1>
        <p>Generated on {date} | Powered by OpenClaw Marketing Toolkit</p>
    </div>
    
    <div class="stats">
        <div class="stat-card">
            <div class="stat-value">{avg_score}</div>
            <div>Average Score</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{total_pages}</div>
            <div>Pages Analyzed</div>
        </div>
    </div>
    
    <table>
        <thead>
            <tr>
                <th>URL</th>
                <th>Score</th>
                <th>Issues</th>
                <th>Top Issues</th>
            </tr>
        </thead>
        <tbody>
            {table_rows}
        </tbody>
    </table>
    
    <div class="footer">
        <p>Generated by <a href="https://github.com/jingchang0623-crypto/openclaw-marketing-toolkit">OpenClaw Marketing Toolkit</a></p>
        <p>Learn more at <a href="https://miaoquai.com">miaoquai.com</a></p>
    </div>
</body>
</html>"""


def main():
    parser = argparse.ArgumentParser(description='OpenClaw SEO Analyzer')
    parser.add_argument('--url', help='Base URL to analyze')
    parser.add_argument('--sitemap', help='Sitemap URL')
    parser.add_argument('--urls', help='File containing URLs to analyze')
    parser.add_argument('--output', '-o', help='Output file')
    parser.add_argument('--format', choices=['json', 'html', 'md'], default='json', help='Output format')
    parser.add_argument('--detailed', action='store_true', help='Detailed analysis')
    
    args = parser.parse_args()
    
    if not any([args.url, args.sitemap, args.urls]):
        parser.print_help()
        sys.exit(1)
    
    analyzer = SEOAnalyzer(args.url or 'https://example.com')
    analyses = []
    
    if args.sitemap:
        urls = analyzer.get_sitemap_urls(args.sitemap)
        print(f"Found {len(urls)} URLs in sitemap")
        for url in urls[:20]:  # Limit to 20 for demo
            analysis = analyzer.analyze_page(url)
            analyses.append(analysis)
    
    elif args.urls:
        with open(args.urls) as f:
            urls = [line.strip() for line in f if line.strip()]
        for url in urls:
            analysis = analyzer.analyze_page(url)
            analyses.append(analysis)
    
    else:
        analysis = analyzer.analyze_page(args.url)
        analyses.append(analysis)
    
    report = analyzer.generate_report(analyses, args.format)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\n✅ Report saved to: {args.output}")
    else:
        print(report)
    
    # Summary
    avg_score = sum(a.get('score', 0) for a in analyses) / len(analyses) if analyses else 0
    print(f"\n📊 Summary: Analyzed {len(analyses)} pages, Average Score: {round(avg_score, 1)}/100")


if __name__ == '__main__':
    main()
