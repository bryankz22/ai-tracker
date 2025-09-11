#!/usr/bin/env python3
"""
SEO Audit Web Dashboard
A web-based interface for running SEO audits.
"""

from flask import Flask, render_template, request, jsonify, send_file
import json
import os
from datetime import datetime
from seo_audit import SEOAuditor
from batch_seo_audit import BatchSEOAuditor
import threading
import uuid

app = Flask(__name__)
app.secret_key = 'seo-audit-dashboard-secret-key'

# Store audit results temporarily
audit_results = {}
batch_results = {}

@app.route('/')
def index():
    """Main dashboard page."""
    return render_template('index.html')

@app.route('/action-test')
def action_test():
    """Action plan test page."""
    with open('action_plan_test.html', 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/api/audit', methods=['POST'])
def run_audit():
    """API endpoint to run a single SEO audit."""
    data = request.get_json()
    url = data.get('url', '').strip()
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    # Generate unique ID for this audit
    audit_id = str(uuid.uuid4())
    
    try:
        # Run audit in background thread
        def audit_thread():
            auditor = SEOAuditor(url)
            results = auditor.run_full_audit()
            audit_results[audit_id] = results
        
        thread = threading.Thread(target=audit_thread)
        thread.start()
        
        return jsonify({
            'audit_id': audit_id,
            'status': 'started',
            'message': 'Audit started successfully'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/audit/<audit_id>')
def get_audit_result(audit_id):
    """Get audit results by ID."""
    if audit_id not in audit_results:
        return jsonify({'status': 'running'}), 202
    
    results = audit_results[audit_id]
    if 'error' in results:
        return jsonify({'error': results['error']}), 400
    
    return jsonify({
        'status': 'completed',
        'results': results
    })

@app.route('/api/batch-audit', methods=['POST'])
def run_batch_audit():
    """API endpoint to run batch SEO audit."""
    data = request.get_json()
    urls = data.get('urls', [])
    max_workers = data.get('max_workers', 3)
    
    if not urls:
        return jsonify({'error': 'URLs are required'}), 400
    
    # Generate unique ID for this batch audit
    batch_id = str(uuid.uuid4())
    
    try:
        # Run batch audit in background thread
        def batch_audit_thread():
            batch_auditor = BatchSEOAuditor()
            batch_auditor.audit_websites(urls, max_workers=max_workers)
            
            # Store results
            batch_results[batch_id] = {
                'results': batch_auditor.results,
                'failed_audits': batch_auditor.failed_audits,
                'comparison': batch_auditor.generate_comparison_report()
            }
        
        thread = threading.Thread(target=batch_audit_thread)
        thread.start()
        
        return jsonify({
            'batch_id': batch_id,
            'status': 'started',
            'message': 'Batch audit started successfully'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/batch-audit/<batch_id>')
def get_batch_audit_result(batch_id):
    """Get batch audit results by ID."""
    if batch_id not in batch_results:
        return jsonify({'status': 'running'}), 202
    
    return jsonify({
        'status': 'completed',
        'results': batch_results[batch_id]
    })

@app.route('/api/download/<audit_id>')
def download_report(audit_id):
    """Download audit report as JSON."""
    if audit_id not in audit_results:
        return jsonify({'error': 'Audit not found'}), 404
    
    results = audit_results[audit_id]
    
    # Create temporary file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"seo_audit_{timestamp}.json"
    filepath = os.path.join('/tmp', filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    return send_file(filepath, as_attachment=True, download_name=filename)

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)
