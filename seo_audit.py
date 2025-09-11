#!/usr/bin/env python3
"""
Comprehensive SEO Audit Tool
Automatically checks websites for various SEO factors and generates detailed reports.
"""

import requests
from bs4 import BeautifulSoup
import json
import time
from urllib.parse import urljoin, urlparse
import re
from datetime import datetime
import csv
import os
from typing import Dict, List, Optional
import warnings
warnings.filterwarnings("ignore")

class SEOAuditor:
    def __init__(self, url: str):
        self.url = url if url.startswith(('http://', 'https://')) else f'https://{url}'
        self.domain = urlparse(self.url).netloc
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.audit_results = {}
        
    def fetch_page(self, url: str) -> Optional[requests.Response]:
        """Fetch a webpage with error handling."""
        try:
            response = self.session.get(url, timeout=10, allow_redirects=True)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def analyze_meta_tags(self, soup: BeautifulSoup) -> Dict:
        """Analyze meta tags for SEO compliance."""
        meta_analysis = {
            'title': {},
            'description': {},
            'keywords': {},
            'viewport': {},
            'charset': {},
            'robots': {},
            'canonical': {},
            'og_tags': {},
            'twitter_tags': {}
        }
        
        # Title tag analysis
        title_tag = soup.find('title')
        if title_tag:
            title_text = title_tag.get_text().strip()
            meta_analysis['title'] = {
                'exists': True,
                'content': title_text,
                'length': len(title_text),
                'optimal': 30 <= len(title_text) <= 60,
                'issues': []
            }
            if len(title_text) < 30:
                meta_analysis['title']['issues'].append('Title too short (< 30 characters)')
            elif len(title_text) > 60:
                meta_analysis['title']['issues'].append('Title too long (> 60 characters)')
        else:
            meta_analysis['title'] = {'exists': False, 'issues': ['Missing title tag']}
        
        # Meta description
        desc_tag = soup.find('meta', attrs={'name': 'description'})
        if desc_tag and desc_tag.get('content'):
            desc_content = desc_tag.get('content').strip()
            meta_analysis['description'] = {
                'exists': True,
                'content': desc_content,
                'length': len(desc_content),
                'optimal': 120 <= len(desc_content) <= 160,
                'issues': []
            }
            if len(desc_content) < 120:
                meta_analysis['description']['issues'].append('Description too short (< 120 characters)')
            elif len(desc_content) > 160:
                meta_analysis['description']['issues'].append('Description too long (> 160 characters)')
        else:
            meta_analysis['description'] = {'exists': False, 'issues': ['Missing meta description']}
        
        # Meta keywords (not recommended but still checked)
        keywords_tag = soup.find('meta', attrs={'name': 'keywords'})
        meta_analysis['keywords'] = {
            'exists': bool(keywords_tag and keywords_tag.get('content')),
            'content': keywords_tag.get('content', '') if keywords_tag else '',
            'note': 'Meta keywords are not used by search engines anymore'
        }
        
        # Viewport meta tag
        viewport_tag = soup.find('meta', attrs={'name': 'viewport'})
        meta_analysis['viewport'] = {
            'exists': bool(viewport_tag),
            'content': viewport_tag.get('content', '') if viewport_tag else '',
            'mobile_friendly': bool(viewport_tag and 'width=device-width' in viewport_tag.get('content', ''))
        }
        
        # Charset
        charset_tag = soup.find('meta', attrs={'charset': True}) or soup.find('meta', attrs={'http-equiv': 'content-type'})
        meta_analysis['charset'] = {
            'exists': bool(charset_tag),
            'content': charset_tag.get('charset') or charset_tag.get('content', '') if charset_tag else ''
        }
        
        # Robots meta tag
        robots_tag = soup.find('meta', attrs={'name': 'robots'})
        meta_analysis['robots'] = {
            'exists': bool(robots_tag),
            'content': robots_tag.get('content', '') if robots_tag else '',
            'allows_indexing': not (robots_tag and 'noindex' in robots_tag.get('content', '').lower()) if robots_tag else True
        }
        
        # Canonical URL
        canonical_tag = soup.find('link', attrs={'rel': 'canonical'})
        meta_analysis['canonical'] = {
            'exists': bool(canonical_tag),
            'href': canonical_tag.get('href', '') if canonical_tag else ''
        }
        
        # Open Graph tags
        og_tags = soup.find_all('meta', attrs={'property': re.compile(r'^og:')})
        meta_analysis['og_tags'] = {
            'count': len(og_tags),
            'tags': {tag.get('property'): tag.get('content', '') for tag in og_tags}
        }
        
        # Twitter Card tags
        twitter_tags = soup.find_all('meta', attrs={'name': re.compile(r'^twitter:')})
        meta_analysis['twitter_tags'] = {
            'count': len(twitter_tags),
            'tags': {tag.get('name'): tag.get('content', '') for tag in twitter_tags}
        }
        
        return meta_analysis
    
    def analyze_headings(self, soup: BeautifulSoup) -> Dict:
        """Analyze heading structure for SEO."""
        headings = {}
        heading_issues = []
        
        for i in range(1, 7):
            h_tags = soup.find_all(f'h{i}')
            headings[f'h{i}'] = [tag.get_text().strip() for tag in h_tags]
        
        # Check for H1 tag
        if not headings['h1']:
            heading_issues.append('Missing H1 tag')
        elif len(headings['h1']) > 1:
            heading_issues.append(f'Multiple H1 tags found ({len(headings["h1"])})')
        
        # Check heading hierarchy
        for i in range(2, 7):
            if headings[f'h{i}'] and not any(headings[f'h{j}'] for j in range(1, i)):
                heading_issues.append(f'H{i} found without proper hierarchy (missing H1-H{i-1})')
        
        return {
            'headings': headings,
            'issues': heading_issues,
            'h1_count': len(headings['h1']),
            'total_headings': sum(len(h) for h in headings.values())
        }
    
    def analyze_images(self, soup: BeautifulSoup) -> Dict:
        """Analyze images for SEO compliance."""
        images = soup.find_all('img')
        image_analysis = {
            'total_images': len(images),
            'missing_alt': 0,
            'empty_alt': 0,
            'missing_title': 0,
            'large_files': [],
            'issues': []
        }
        
        for img in images:
            alt_text = img.get('alt', '')
            title_text = img.get('title', '')
            src = img.get('src', '')
            
            if not img.has_attr('alt'):
                image_analysis['missing_alt'] += 1
            elif not alt_text.strip():
                image_analysis['empty_alt'] += 1
                
            if not title_text:
                image_analysis['missing_title'] += 1
        
        if image_analysis['missing_alt'] > 0:
            image_analysis['issues'].append(f'{image_analysis["missing_alt"]} images missing alt attributes')
        if image_analysis['empty_alt'] > 0:
            image_analysis['issues'].append(f'{image_analysis["empty_alt"]} images with empty alt text')
        
        return image_analysis
    
    def analyze_links(self, soup: BeautifulSoup) -> Dict:
        """Analyze internal and external links."""
        links = soup.find_all('a', href=True)
        link_analysis = {
            'total_links': len(links),
            'internal_links': 0,
            'external_links': 0,
            'nofollow_links': 0,
            'broken_links': [],
            'issues': []
        }
        
        for link in links:
            href = link.get('href', '')
            rel = link.get('rel', [])
            
            if href.startswith(('http://', 'https://')):
                if self.domain in href:
                    link_analysis['internal_links'] += 1
                else:
                    link_analysis['external_links'] += 1
            elif href.startswith(('/', '#')):
                link_analysis['internal_links'] += 1
            
            if 'nofollow' in rel:
                link_analysis['nofollow_links'] += 1
        
        return link_analysis
    
    def analyze_content(self, soup: BeautifulSoup) -> Dict:
        """Analyze content quality and structure."""
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        text = soup.get_text()
        words = text.split()
        word_count = len(words)
        
        # Simple readability metrics
        sentences = re.split(r'[.!?]+', text)
        sentence_count = len([s for s in sentences if s.strip()])
        avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0
        
        content_analysis = {
            'word_count': word_count,
            'character_count': len(text),
            'sentence_count': sentence_count,
            'avg_sentence_length': round(avg_sentence_length, 2),
            'paragraph_count': len(soup.find_all('p')),
            'issues': []
        }
        
        if word_count < 300:
            content_analysis['issues'].append('Content too short (< 300 words)')
        elif word_count > 2000:
            content_analysis['issues'].append('Content very long (> 2000 words) - consider breaking into sections')
        
        if avg_sentence_length > 20:
            content_analysis['issues'].append('Average sentence length too long (> 20 words)')
        
        return content_analysis
    
    def check_technical_seo(self, response: requests.Response, soup: BeautifulSoup) -> Dict:
        """Check technical SEO factors."""
        technical_analysis = {
            'status_code': response.status_code,
            'response_time': round(response.elapsed.total_seconds(), 2),
            'content_type': response.headers.get('content-type', ''),
            'server': response.headers.get('server', ''),
            'ssl_enabled': response.url.startswith('https://'),
            'redirects': len(response.history),
            'page_size': len(response.content),
            'gzip_enabled': 'gzip' in response.headers.get('content-encoding', ''),
            'issues': []
        }
        
        # Check for common technical issues
        if technical_analysis['status_code'] != 200:
            technical_analysis['issues'].append(f'Non-200 status code: {technical_analysis["status_code"]}')
        
        if technical_analysis['response_time'] > 3:
            technical_analysis['issues'].append(f'Slow response time: {technical_analysis["response_time"]}s')
        
        if not technical_analysis['ssl_enabled']:
            technical_analysis['issues'].append('SSL not enabled (not HTTPS)')
        
        if technical_analysis['page_size'] > 1024 * 1024:  # 1MB
            technical_analysis['issues'].append('Large page size (> 1MB)')
        
        if not technical_analysis['gzip_enabled']:
            technical_analysis['issues'].append('GZIP compression not enabled')
        
        return technical_analysis
    
    def check_structured_data(self, soup: BeautifulSoup) -> Dict:
        """Check for structured data (JSON-LD, microdata, etc.)."""
        structured_data = {
            'json_ld': [],
            'microdata': [],
            'rdfa': [],
            'issues': []
        }
        
        # JSON-LD
        json_ld_scripts = soup.find_all('script', type='application/ld+json')
        for script in json_ld_scripts:
            try:
                data = json.loads(script.string)
                structured_data['json_ld'].append(data)
            except (json.JSONDecodeError, AttributeError):
                structured_data['issues'].append('Invalid JSON-LD found')
        
        # Microdata
        microdata_elements = soup.find_all(attrs={'itemscope': True})
        structured_data['microdata'] = len(microdata_elements)
        
        # RDFa
        rdfa_elements = soup.find_all(attrs={'typeof': True})
        structured_data['rdfa'] = len(rdfa_elements)
        
        return structured_data
    
    def run_full_audit(self) -> Dict:
        """Run complete SEO audit."""
        print(f"Starting SEO audit for: {self.url}")
        
        # Fetch the main page
        response = self.fetch_page(self.url)
        if not response:
            return {'error': f'Failed to fetch {self.url}'}
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Run all analyses
        print("Analyzing meta tags...")
        self.audit_results['meta_tags'] = self.analyze_meta_tags(soup)
        
        print("Analyzing headings...")
        self.audit_results['headings'] = self.analyze_headings(soup)
        
        print("Analyzing images...")
        self.audit_results['images'] = self.analyze_images(soup)
        
        print("Analyzing links...")
        self.audit_results['links'] = self.analyze_links(soup)
        
        print("Analyzing content...")
        self.audit_results['content'] = self.analyze_content(soup)
        
        print("Checking technical SEO...")
        self.audit_results['technical'] = self.check_technical_seo(response, soup)
        
        print("Checking structured data...")
        self.audit_results['structured_data'] = self.check_structured_data(soup)
        
        # Generate overall score
        self.audit_results['overall_score'] = self.calculate_score()
        self.audit_results['audit_date'] = datetime.now().isoformat()
        self.audit_results['url'] = self.url
        
        return self.audit_results
    
    def calculate_score(self) -> Dict:
        """Calculate overall SEO score."""
        score = 100
        issues = []
        
        # Meta tags scoring
        if not self.audit_results['meta_tags']['title']['exists']:
            score -= 15
            issues.append('Missing title tag (-15)')
        elif not self.audit_results['meta_tags']['title']['optimal']:
            score -= 5
            issues.append('Suboptimal title length (-5)')
        
        if not self.audit_results['meta_tags']['description']['exists']:
            score -= 10
            issues.append('Missing meta description (-10)')
        elif not self.audit_results['meta_tags']['description']['optimal']:
            score -= 3
            issues.append('Suboptimal description length (-3)')
        
        # Headings scoring
        if self.audit_results['headings']['h1_count'] == 0:
            score -= 10
            issues.append('Missing H1 tag (-10)')
        elif self.audit_results['headings']['h1_count'] > 1:
            score -= 5
            issues.append('Multiple H1 tags (-5)')
        
        # Images scoring
        if self.audit_results['images']['missing_alt'] > 0:
            score -= min(10, self.audit_results['images']['missing_alt'] * 2)
            issues.append(f'Images missing alt text (-{min(10, self.audit_results["images"]["missing_alt"] * 2)})')
        
        # Technical scoring
        if not self.audit_results['technical']['ssl_enabled']:
            score -= 15
            issues.append('No SSL/HTTPS (-15)')
        
        if self.audit_results['technical']['response_time'] > 3:
            score -= 10
            issues.append('Slow response time (-10)')
        
        # Content scoring
        if self.audit_results['content']['word_count'] < 300:
            score -= 8
            issues.append('Insufficient content (-8)')
        
        return {
            'score': max(0, score),
            'grade': self.get_grade(max(0, score)),
            'deductions': issues
        }
    
    def get_grade(self, score: int) -> str:
        """Convert score to letter grade."""
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'
    
    def save_report(self, filename: str = None) -> str:
        """Save audit results to JSON file."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            domain_clean = re.sub(r'[^\w\-_.]', '_', self.domain)
            filename = f"seo_audit_{domain_clean}_{timestamp}.json"
        
        filepath = os.path.join(os.getcwd(), filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.audit_results, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def print_summary(self):
        """Print a summary of the audit results."""
        if not self.audit_results:
            print("No audit results available. Run audit first.")
            return
        
        print("\n" + "="*60)
        print(f"SEO AUDIT SUMMARY FOR: {self.url}")
        print("="*60)
        
        # Overall Score
        score_info = self.audit_results['overall_score']
        print(f"\nOVERALL SCORE: {score_info['score']}/100 (Grade: {score_info['grade']})")
        
        if score_info['deductions']:
            print("\nSCORE DEDUCTIONS:")
            for deduction in score_info['deductions']:
                print(f"  • {deduction}")
        
        # Key Issues
        all_issues = []
        for section, data in self.audit_results.items():
            if isinstance(data, dict) and 'issues' in data:
                all_issues.extend(data['issues'])
        
        if all_issues:
            print(f"\nKEY ISSUES FOUND ({len(all_issues)}):")
            for issue in all_issues[:10]:  # Show top 10 issues
                print(f"  • {issue}")
            if len(all_issues) > 10:
                print(f"  ... and {len(all_issues) - 10} more issues")
        
        # Quick Stats
        print(f"\nQUICK STATS:")
        print(f"  • Response Time: {self.audit_results['technical']['response_time']}s")
        print(f"  • Page Size: {self.audit_results['technical']['page_size']:,} bytes")
        print(f"  • Word Count: {self.audit_results['content']['word_count']:,}")
        print(f"  • Total Images: {self.audit_results['images']['total_images']}")
        print(f"  • Total Links: {self.audit_results['links']['total_links']}")
        print(f"  • SSL Enabled: {'Yes' if self.audit_results['technical']['ssl_enabled'] else 'No'}")
        
        print("\n" + "="*60)


def main():
    """Main function to run SEO audit."""
    import sys
    
    if len(sys.argv) < 2:
        url = input("Enter the website URL to audit: ").strip()
    else:
        url = sys.argv[1]
    
    if not url:
        print("Please provide a URL to audit.")
        return
    
    # Create auditor and run audit
    auditor = SEOAuditor(url)
    
    try:
        results = auditor.run_full_audit()
        
        if 'error' in results:
            print(f"Error: {results['error']}")
            return
        
        # Print summary
        auditor.print_summary()
        
        # Save detailed report
        report_file = auditor.save_report()
        print(f"\nDetailed report saved to: {report_file}")
        
        # Ask if user wants to see detailed results
        show_details = input("\nShow detailed results? (y/n): ").lower().strip()
        if show_details == 'y':
            print("\nDETAILED RESULTS:")
            print(json.dumps(results, indent=2, ensure_ascii=False))
    
    except Exception as e:
        print(f"An error occurred during the audit: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
