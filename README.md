# 🔍 SEO Audit Automation Tool

A comprehensive SEO audit tool that automatically analyzes websites for various SEO factors and generates detailed reports. Perfect for SEO professionals, web developers, and digital marketers who need to perform regular SEO audits.

## ✨ Features

### 🎯 Single Website Audit
- **Meta Tags Analysis**: Title, description, keywords, viewport, charset, robots
- **Heading Structure**: H1-H6 hierarchy and optimization
- **Image Optimization**: Alt text, title attributes, and image analysis
- **Link Analysis**: Internal/external links, nofollow attributes
- **Content Analysis**: Word count, readability metrics, paragraph structure
- **Technical SEO**: Response time, SSL, GZIP compression, status codes
- **Structured Data**: JSON-LD, microdata, RDFa detection
- **Overall SEO Score**: 0-100 scoring with letter grades (A-F)

### 📊 Batch Website Audit
- Audit multiple websites simultaneously
- Concurrent processing for faster results
- Comparative analysis across all sites
- Common issues identification
- Performance benchmarking
- Export results to CSV and JSON

### 🌐 Web Dashboard
- Beautiful, responsive web interface
- Real-time audit progress tracking
- Interactive results visualization
- Download detailed reports
- Single and batch audit modes

### 📋 Command Line Interface
- Simple CLI for automated workflows
- Batch processing from URL files
- Integration with CI/CD pipelines
- Scriptable for automation

## 🚀 Quick Start

### Installation

1. Clone or download the project files
2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Usage Options

#### 1. Web Dashboard (Recommended)
```bash
python run_audit.py web
```
Then open http://localhost:5000 in your browser.

#### 2. Command Line - Single Audit
```bash
python run_audit.py single https://example.com
```

#### 3. Command Line - Batch Audit
```bash
python run_audit.py batch sample_urls.txt
```

#### 4. Direct Python Usage
```python
from seo_audit import SEOAuditor

# Single audit
auditor = SEOAuditor("https://example.com")
results = auditor.run_full_audit()
auditor.print_summary()
```

## 📁 Project Structure

```
SEO/
├── seo_audit.py           # Main SEO audit engine
├── batch_seo_audit.py     # Batch processing functionality
├── web_dashboard.py       # Flask web interface
├── run_audit.py          # CLI runner script
├── requirements.txt       # Python dependencies
├── sample_urls.txt       # Sample URLs for testing
├── templates/
│   └── index.html        # Web dashboard template
└── README.md            # This file
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file for configuration:
```
FLASK_ENV=development
FLASK_DEBUG=True
MAX_CONCURRENT_AUDITS=5
DEFAULT_TIMEOUT=10
```

### Custom Headers
Modify the User-Agent string in `seo_audit.py`:
```python
self.session.headers.update({
    'User-Agent': 'Your Custom User Agent'
})
```

## 📊 SEO Factors Analyzed

### ✅ Meta Tags
- **Title Tag**: Length optimization (30-60 characters)
- **Meta Description**: Length optimization (120-160 characters)
- **Meta Keywords**: Presence check (deprecated)
- **Viewport**: Mobile-friendly viewport tag
- **Charset**: Character encoding specification
- **Robots**: Indexing directives
- **Canonical**: Duplicate content prevention

### 🏷️ Social Media Tags
- **Open Graph**: Facebook sharing optimization
- **Twitter Cards**: Twitter sharing optimization

### 📝 Content Analysis
- **Word Count**: Content length assessment
- **Readability**: Sentence length analysis
- **Heading Structure**: H1-H6 hierarchy
- **Paragraph Count**: Content structure

### 🖼️ Image Optimization
- **Alt Text**: Accessibility and SEO
- **Title Attributes**: Additional image context
- **Missing Images**: Broken image detection

### 🔗 Link Analysis
- **Internal Links**: Site structure analysis
- **External Links**: Outbound link assessment
- **Nofollow Links**: Link equity management

### ⚡ Technical SEO
- **Response Time**: Page load speed
- **SSL Certificate**: Security implementation
- **GZIP Compression**: File size optimization
- **Status Codes**: HTTP response analysis
- **Page Size**: Performance optimization

### 🏗️ Structured Data
- **JSON-LD**: Modern structured data
- **Microdata**: HTML5 semantic markup
- **RDFa**: Resource Description Framework

## 📈 Scoring System

The tool uses a comprehensive scoring system (0-100):

- **A Grade (90-100)**: Excellent SEO optimization
- **B Grade (80-89)**: Good SEO with minor improvements needed
- **C Grade (70-79)**: Average SEO with several issues
- **D Grade (60-69)**: Poor SEO requiring significant work
- **F Grade (0-59)**: Very poor SEO needing major overhaul

### Score Deductions
- Missing title tag: -15 points
- Missing meta description: -10 points
- Missing H1 tag: -10 points
- No SSL/HTTPS: -15 points
- Slow response time (>3s): -10 points
- Missing alt text: -2 points per image (max -10)
- Insufficient content (<300 words): -8 points

## 📤 Export Formats

### JSON Report
Detailed technical report with all audit data:
```json
{
  "url": "https://example.com",
  "overall_score": {
    "score": 85,
    "grade": "B"
  },
  "meta_tags": { ... },
  "technical": { ... },
  "content": { ... }
}
```

### CSV Summary
Tabular format for spreadsheet analysis:
- URL, Score, Grade
- Meta tag information
- Technical metrics
- Content statistics
- Issue summaries

## 🔄 Automation & Integration

### CI/CD Integration
```yaml
# GitHub Actions example
- name: SEO Audit
  run: |
    pip install -r requirements.txt
    python run_audit.py single https://mysite.com
```

### Scheduled Audits
```bash
# Crontab for daily audits
0 9 * * * cd /path/to/seo-tool && python run_audit.py batch urls.txt
```

### API Integration
Use the Flask web dashboard as an API:
```bash
curl -X POST http://localhost:5000/api/audit \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

## 🛠️ Advanced Usage

### Custom Audit Rules
Extend the `SEOAuditor` class:
```python
class CustomSEOAuditor(SEOAuditor):
    def analyze_custom_factor(self, soup):
        # Your custom analysis logic
        pass
```

### Batch Processing with Custom Logic
```python
from batch_seo_audit import BatchSEOAuditor

auditor = BatchSEOAuditor()
results = auditor.audit_websites(urls, max_workers=5)
comparison = auditor.generate_comparison_report()
```

## 🐛 Troubleshooting

### Common Issues

1. **SSL Certificate Errors**
   ```python
   # Disable SSL verification (not recommended for production)
   requests.get(url, verify=False)
   ```

2. **Timeout Issues**
   ```python
   # Increase timeout in seo_audit.py
   response = self.session.get(url, timeout=30)
   ```

3. **Memory Issues with Large Batches**
   - Reduce `max_workers` parameter
   - Process smaller batches
   - Increase system memory

### Performance Optimization

- Adjust concurrent workers based on your system
- Use connection pooling for large batches
- Implement caching for repeated audits
- Add delays between requests to avoid rate limiting

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add your improvements
4. Test thoroughly
5. Submit a pull request

### Areas for Contribution
- Additional SEO factors
- Better error handling
- Performance improvements
- UI/UX enhancements
- Documentation improvements

## 📝 License

This project is open source and available under the MIT License.

## 🆘 Support

For issues, questions, or contributions:
1. Check the troubleshooting section
2. Review existing issues
3. Create a new issue with details
4. Include example URLs and error messages

## 🔮 Future Enhancements

- [ ] Mobile-first indexing analysis
- [ ] Core Web Vitals integration
- [ ] Lighthouse score integration
- [ ] Competitor comparison
- [ ] Historical trend analysis
- [ ] Multi-language SEO support
- [ ] WordPress plugin integration
- [ ] API rate limiting
- [ ] Database storage for results
- [ ] Email report delivery

---

**Happy SEO auditing! 🚀**
