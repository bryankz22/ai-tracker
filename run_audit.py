#!/usr/bin/env python3
"""
SEO Audit CLI Runner
Simple command-line interface for running SEO audits
"""

import sys
import os
from seo_audit import SEOAuditor
from batch_seo_audit import BatchSEOAuditor

def print_usage():
    """Print usage instructions."""
    print("""
SEO Audit Tool - Usage:
======================

Single Website Audit:
    python run_audit.py single <url>
    
Batch Website Audit:
    python run_audit.py batch <urls_file>
    
Web Dashboard:
    python run_audit.py web
    
Examples:
    python run_audit.py single https://example.com
    python run_audit.py batch sample_urls.txt
    python run_audit.py web
    """)

def run_single_audit(url):
    """Run a single website audit."""
    print(f"Starting SEO audit for: {url}")
    print("=" * 50)
    
    auditor = SEOAuditor(url)
    results = auditor.run_full_audit()
    
    if 'error' in results:
        print(f"Error: {results['error']}")
        return
    
    # Print summary
    auditor.print_summary()
    
    # Save report
    report_file = auditor.save_report()
    print(f"\nDetailed report saved to: {report_file}")

def run_batch_audit(urls_file):
    """Run batch audit from URLs file."""
    if not os.path.exists(urls_file):
        print(f"Error: URLs file '{urls_file}' not found.")
        return
    
    # Read URLs from file
    with open(urls_file, 'r') as f:
        urls = [line.strip() for line in f if line.strip()]
    
    if not urls:
        print(f"Error: No URLs found in '{urls_file}'.")
        return
    
    print(f"Starting batch audit for {len(urls)} websites:")
    for i, url in enumerate(urls, 1):
        print(f"  {i}. {url}")
    print("=" * 50)
    
    # Run batch audit
    batch_auditor = BatchSEOAuditor()
    batch_auditor.audit_websites(urls, max_workers=3)
    
    # Print summary
    batch_auditor.print_batch_summary()
    
    # Save reports
    json_file, csv_file = batch_auditor.save_batch_report()
    print(f"\nReports saved:")
    print(f"  • Detailed JSON: {json_file}")
    print(f"  • CSV Summary: {csv_file}")

def run_web_dashboard():
    """Start the web dashboard."""
    try:
        from web_dashboard import app
        print("Starting SEO Audit Web Dashboard...")
        print("Open your browser and go to: http://localhost:5000")
        print("Press Ctrl+C to stop the server")
        app.run(debug=False, host='0.0.0.0', port=5000)
    except ImportError:
        print("Error: Flask is not installed. Install it with: pip install flask")
    except KeyboardInterrupt:
        print("\nShutting down web dashboard...")

def main():
    """Main CLI function."""
    if len(sys.argv) < 2:
        print_usage()
        return
    
    command = sys.argv[1].lower()
    
    if command == 'single':
        if len(sys.argv) < 3:
            print("Error: URL required for single audit.")
            print("Usage: python run_audit.py single <url>")
            return
        run_single_audit(sys.argv[2])
    
    elif command == 'batch':
        if len(sys.argv) < 3:
            print("Error: URLs file required for batch audit.")
            print("Usage: python run_audit.py batch <urls_file>")
            return
        run_batch_audit(sys.argv[2])
    
    elif command == 'web':
        run_web_dashboard()
    
    else:
        print(f"Error: Unknown command '{command}'")
        print_usage()

if __name__ == "__main__":
    main()
