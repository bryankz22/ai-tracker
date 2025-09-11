#!/usr/bin/env python3
"""
Batch SEO Audit Tool
Audit multiple websites and generate comparative reports.
"""

import csv
import json
import os
from datetime import datetime
from typing import List, Dict
from seo_audit import SEOAuditor
import concurrent.futures
import time

class BatchSEOAuditor:
    def __init__(self):
        self.results = []
        self.failed_audits = []
    
    def audit_websites(self, urls: List[str], max_workers: int = 3) -> List[Dict]:
        """Audit multiple websites concurrently."""
        print(f"Starting batch audit for {len(urls)} websites...")
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all audit tasks
            future_to_url = {
                executor.submit(self._audit_single_website, url): url 
                for url in urls
            }
            
            # Collect results as they complete
            for future in concurrent.futures.as_completed(future_to_url):
                url = future_to_url[future]
                try:
                    result = future.result()
                    if result and 'error' not in result:
                        self.results.append(result)
                        print(f"✓ Completed audit for {url}")
                    else:
                        self.failed_audits.append({'url': url, 'error': result.get('error', 'Unknown error')})
                        print(f"✗ Failed audit for {url}")
                except Exception as e:
                    self.failed_audits.append({'url': url, 'error': str(e)})
                    print(f"✗ Exception during audit for {url}: {e}")
        
        print(f"\nBatch audit completed!")
        print(f"Successful audits: {len(self.results)}")
        print(f"Failed audits: {len(self.failed_audits)}")
        
        return self.results
    
    def _audit_single_website(self, url: str) -> Dict:
        """Audit a single website."""
        try:
            auditor = SEOAuditor(url)
            # Add a small delay to avoid overwhelming servers
            time.sleep(1)
            return auditor.run_full_audit()
        except Exception as e:
            return {'error': str(e), 'url': url}
    
    def generate_comparison_report(self) -> Dict:
        """Generate a comparison report across all audited sites."""
        if not self.results:
            return {'error': 'No successful audits to compare'}
        
        comparison = {
            'total_sites': len(self.results),
            'audit_date': datetime.now().isoformat(),
            'average_scores': {},
            'best_performers': {},
            'worst_performers': {},
            'common_issues': {},
            'technical_stats': {}
        }
        
        # Calculate averages
        scores = [result['overall_score']['score'] for result in self.results]
        response_times = [result['technical']['response_time'] for result in self.results]
        word_counts = [result['content']['word_count'] for result in self.results]
        
        comparison['average_scores'] = {
            'mean_score': round(sum(scores) / len(scores), 2),
            'highest_score': max(scores),
            'lowest_score': min(scores),
            'sites_above_80': len([s for s in scores if s >= 80]),
            'sites_below_60': len([s for s in scores if s < 60])
        }
        
        comparison['technical_stats'] = {
            'average_response_time': round(sum(response_times) / len(response_times), 2),
            'fastest_site': min(response_times),
            'slowest_site': max(response_times),
            'ssl_enabled_count': len([r for r in self.results if r['technical']['ssl_enabled']]),
            'average_word_count': round(sum(word_counts) / len(word_counts), 0)
        }
        
        # Find best and worst performers
        best_site = max(self.results, key=lambda x: x['overall_score']['score'])
        worst_site = min(self.results, key=lambda x: x['overall_score']['score'])
        
        comparison['best_performers'] = {
            'highest_score': {
                'url': best_site['url'],
                'score': best_site['overall_score']['score']
            }
        }
        
        comparison['worst_performers'] = {
            'lowest_score': {
                'url': worst_site['url'],
                'score': worst_site['overall_score']['score']
            }
        }
        
        # Analyze common issues
        all_issues = []
        for result in self.results:
            for section, data in result.items():
                if isinstance(data, dict) and 'issues' in data:
                    all_issues.extend(data['issues'])
        
        # Count issue frequency
        issue_counts = {}
        for issue in all_issues:
            # Normalize issue text for counting
            normalized_issue = issue.split('(')[0].strip()  # Remove count info in parentheses
            issue_counts[normalized_issue] = issue_counts.get(normalized_issue, 0) + 1
        
        # Get top 10 most common issues
        common_issues = sorted(issue_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        comparison['common_issues'] = {
            issue: count for issue, count in common_issues
        }
        
        return comparison
    
    def save_batch_report(self, filename: str = None) -> str:
        """Save batch audit results to files."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if not filename:
            filename = f"batch_seo_audit_{timestamp}"
        
        # Save detailed JSON report
        json_file = f"{filename}.json"
        json_data = {
            'audit_results': self.results,
            'failed_audits': self.failed_audits,
            'comparison_report': self.generate_comparison_report()
        }
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)
        
        # Save CSV summary
        csv_file = f"{filename}_summary.csv"
        self.save_csv_summary(csv_file)
        
        return json_file, csv_file
    
    def save_csv_summary(self, filename: str):
        """Save a CSV summary of all audits."""
        if not self.results:
            return
        
        fieldnames = [
            'url', 'overall_score', 'grade', 'title_exists', 'title_length',
            'description_exists', 'description_length', 'h1_count', 'word_count',
            'total_images', 'missing_alt_images', 'total_links', 'response_time',
            'ssl_enabled', 'page_size', 'main_issues'
        ]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for result in self.results:
                # Collect main issues
                all_issues = []
                for section, data in result.items():
                    if isinstance(data, dict) and 'issues' in data:
                        all_issues.extend(data['issues'])
                
                row = {
                    'url': result['url'],
                    'overall_score': result['overall_score']['score'],
                    'grade': result['overall_score']['grade'],
                    'title_exists': result['meta_tags']['title']['exists'],
                    'title_length': result['meta_tags']['title'].get('length', 0),
                    'description_exists': result['meta_tags']['description']['exists'],
                    'description_length': result['meta_tags']['description'].get('length', 0),
                    'h1_count': result['headings']['h1_count'],
                    'word_count': result['content']['word_count'],
                    'total_images': result['images']['total_images'],
                    'missing_alt_images': result['images']['missing_alt'],
                    'total_links': result['links']['total_links'],
                    'response_time': result['technical']['response_time'],
                    'ssl_enabled': result['technical']['ssl_enabled'],
                    'page_size': result['technical']['page_size'],
                    'main_issues': '; '.join(all_issues[:5])  # Top 5 issues
                }
                writer.writerow(row)
    
    def print_batch_summary(self):
        """Print a summary of the batch audit results."""
        if not self.results:
            print("No successful audits to summarize.")
            return
        
        comparison = self.generate_comparison_report()
        
        print("\n" + "="*80)
        print(f"BATCH SEO AUDIT SUMMARY - {comparison['total_sites']} WEBSITES")
        print("="*80)
        
        # Overall Statistics
        print(f"\nOVERALL STATISTICS:")
        avg_scores = comparison['average_scores']
        print(f"  • Average Score: {avg_scores['mean_score']}/100")
        print(f"  • Highest Score: {avg_scores['highest_score']}/100")
        print(f"  • Lowest Score: {avg_scores['lowest_score']}/100")
        print(f"  • Sites with A/B grade (≥80): {avg_scores['sites_above_80']}")
        print(f"  • Sites with poor grade (<60): {avg_scores['sites_below_60']}")
        
        # Technical Statistics
        print(f"\nTECHNICAL STATISTICS:")
        tech_stats = comparison['technical_stats']
        print(f"  • Average Response Time: {tech_stats['average_response_time']}s")
        print(f"  • Sites with SSL: {tech_stats['ssl_enabled_count']}/{comparison['total_sites']}")
        print(f"  • Average Word Count: {tech_stats['average_word_count']:,.0f}")
        
        # Best/Worst Performers
        print(f"\nPERFORMANCE HIGHLIGHTS:")
        best = comparison['best_performers']['highest_score']
        worst = comparison['worst_performers']['lowest_score']
        print(f"  • Best Performing Site: {best['url']} ({best['score']}/100)")
        print(f"  • Needs Most Improvement: {worst['url']} ({worst['score']}/100)")
        
        # Common Issues
        print(f"\nMOST COMMON ISSUES:")
        for issue, count in list(comparison['common_issues'].items())[:5]:
            print(f"  • {issue}: {count} sites")
        
        if self.failed_audits:
            print(f"\nFAILED AUDITS ({len(self.failed_audits)}):")
            for failed in self.failed_audits:
                print(f"  • {failed['url']}: {failed['error']}")
        
        print("\n" + "="*80)


def main():
    """Main function for batch SEO auditing."""
    print("Batch SEO Audit Tool")
    print("===================")
    
    # Get URLs to audit
    urls = []
    
    # Check if URLs file exists
    urls_file = input("Enter path to URLs file (or press Enter to input URLs manually): ").strip()
    
    if urls_file and os.path.exists(urls_file):
        try:
            with open(urls_file, 'r') as f:
                urls = [line.strip() for line in f if line.strip()]
            print(f"Loaded {len(urls)} URLs from file.")
        except Exception as e:
            print(f"Error reading URLs file: {e}")
            return
    else:
        print("Enter URLs to audit (one per line, empty line to finish):")
        while True:
            url = input("URL: ").strip()
            if not url:
                break
            urls.append(url)
    
    if not urls:
        print("No URLs provided.")
        return
    
    # Get concurrent workers
    try:
        max_workers = int(input("Number of concurrent audits (default 3): ") or "3")
    except ValueError:
        max_workers = 3
    
    # Run batch audit
    batch_auditor = BatchSEOAuditor()
    batch_auditor.audit_websites(urls, max_workers=max_workers)
    
    # Print summary
    batch_auditor.print_batch_summary()
    
    # Save reports
    json_file, csv_file = batch_auditor.save_batch_report()
    print(f"\nReports saved:")
    print(f"  • Detailed JSON: {json_file}")
    print(f"  • CSV Summary: {csv_file}")


if __name__ == "__main__":
    main()
