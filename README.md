# Titan SEO Auditor

A Python-based technical SEO audit tool that automates common on-page checks and integrates with Google's PageSpeed Insights API for performance analysis.

## What It Does

### Technical Checks
* **Performance Metrics:** Fetches Core Web Vitals (LCP, CLS, FID) from Google PageSpeed Insights API
* **On-Page Elements:** Validates title tags, meta descriptions, canonical tags, and heading structure
* **Image Analysis:** Identifies large images (>100KB) by checking HTTP headers
* **Link Analysis:** Counts internal vs external links and checks for proper HTTPS usage
* **Schema Detection:** Extracts JSON-LD structured data from pages

### Content Analysis
* **Entity Extraction:** Uses SpaCy NLP to identify organizations, products, and locations mentioned in content
* **Sentiment Analysis:** Evaluates content tone using TextBlob
* **Basic Metrics:** Word count, keyword density, content structure

### Output
* Generates text-based audit report covering technical, performance, and content factors
* CLI output with color-coded warnings and recommendations

## Tech Stack
* **Python 3.10+**
* **Libraries:** BeautifulSoup4, Requests, SpaCy, TextBlob, Colorama
* **API:** Google PageSpeed Insights V5
* **NLP Model:** en_core_web_sm

## Installation
```bash
# Clone repository
git clone https://github.com/yourusername/titan-seo.git
cd titan-seo

# Install dependencies
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Add your Google PageSpeed API key in Audit.py
# PSI_API_KEY = 'your_key_here'

# Run audit
python Audit.py
```

## Limitations
* Single URL audits only (no bulk processing)
* No historical tracking or database storage
* Limited to static HTML analysis (doesn't render JavaScript)
* Text file output only (no CSV/PDF export)
* No automated recommendations or prioritization

## Use Cases
* Quick technical audits for small sites
* Learning tool for understanding SEO fundamentals
* Starting point for building custom audit workflows

## Future Improvements
* Add batch URL processing
* Implement database storage for tracking changes over time
* Add JavaScript rendering via Selenium/Playwright
* Generate prioritized action items based on impact
* Export to CSV/PDF formats

---

Built as a learning project to understand technical SEO fundamentals and API integration.