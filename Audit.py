import requests
from bs4 import BeautifulSoup
import spacy
from collections import Counter
import json
import re
from colorama import Fore, Style, init
import sys
from urllib.parse import urljoin, urlparse
from textblob import TextBlob

init(autoreset=True)

# CONFIGURATION
PSI_API_KEY = 'your_key_here'  # Replace with your Google PageSpeed Insights API key

try:
    nlp = spacy.load("en_core_web_sm")
except:
    import os
    os.system("python -m spacy download en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

class OmegaLogger(object):
    def __init__(self, filename="TITAN_SEO_AUDITER.txt"):
        self.terminal = sys.stdout
        self.log = open(filename, "w", encoding="utf-8")
    def write(self, message):
        self.terminal.write(message)
        self.terminal.flush()
        self.log.write(re.sub(r'\x1b\[[0-9;]*m', '', message))
    def flush(self): self.terminal.flush()

def get_psi_data(url):
    print(f"{Fore.YELLOW}🚀 [1/10] Connecting to Google PageSpeed API...")
    api_url = f"https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url={url}&key={PSI_API_KEY}"
    try:
        res = requests.get(api_url, timeout=45).json()
        score = res['lighthouseResult']['categories']['performance']['score'] * 100
        lcp = res['lighthouseResult']['audits']['largest-contentful-paint']['displayValue']
        return score, lcp
    except: return None, "N/A"

def full_audit(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        res = requests.get(url, headers=headers, timeout=20, allow_redirects=True)
        soup = BeautifulSoup(res.text, 'html.parser')
        domain = urlparse(url).netloc

        # Technical & Foundation
        canonical = soup.find("link", attrs={"rel": "canonical"})
        viewport = soup.find("meta", attrs={"name": "viewport"})
        
        # Schema Extraction
        schemas = [json.loads(s.string).get('@type', 'Unknown') for s in soup.find_all('script', type='application/ld+json') if s.string]
        
        # Image Weight Auditor
        images = soup.find_all('img')
        heavy_imgs = 0
        for img in images[:10]: # Check first 10 for speed
            img_url = urljoin(url, img.get('src', ''))
            try:
                h = requests.head(img_url, timeout=3)
                if int(h.headers.get('Content-Length', 0)) > 102400: heavy_imgs += 1
            except: pass

        # Link Analysis (PageRank/Equity)
        links = soup.find_all('a', href=True)
        internal = [l['href'] for l in links if domain in l['href'] or l['href'].startswith('/')]
        external = [l['href'] for l in links if domain not in l['href'] and 'http' in l['href']]

        # Content Intelligence
        for junk in soup(["script", "style", "nav", "footer"]): junk.extract()
        text = soup.get_text(separator=' ').strip()
        sentiment = TextBlob(text[:5000]).sentiment.polarity
        doc = nlp(text[:8000])
        entities = [ent.text.lower() for ent in doc.ents if ent.label_ in ["ORG", "GPE", "PRODUCT", "PERSON"]]

        return {
            "status": res.status_code,
            "https": url.startswith("https"),
            "redirects": len(res.history),
            "canonical": canonical['href'] if canonical else "Missing",
            "viewport": viewport is not None,
            "schemas": schemas,
            "heavy_images": heavy_imgs,
            "internal_count": len(internal),
            "external_count": len(external),
            "word_count": len(text.split()),
            "h1s": len(soup.find_all('h1')),
            "sentiment": "Positive" if sentiment > 0.1 else ("Negative" if sentiment < -0.1 else "Neutral"),
            "entities": set(entities),
            "js_risk": len(links) < 5
        }
    except Exception as e:
        print(f"Error: {e}")
        return None

def run_omega():
    target_url = input("\nEnter Target URL: ")
    comp_url = input("Enter Competitor URL (Optional): ")
    
    sys.stdout = OmegaLogger()
    print(f"\n{Fore.CYAN}{Style.BRIGHT}=== TITAN SEO AUDITOR REPORT ===")

    # 1. Performance
    score, lcp = get_psi_data(target_url)
    
    # 2. Main Audit
    data = full_audit(target_url)
    
    if data:
        print(f"\n{Fore.YELLOW}[2/10] FOUNDATION & SECURITY")
        print(f"  - Status: {data['status']} | HTTPS: {data['https']}")
        print(f"  - Redirects: {data['redirects']} | Canonical: {data['canonical']}")

        print(f"\n{Fore.YELLOW}[3/10] EXPERIENCE & PERFORMANCE")
        if score: print(f"  - Lighthouse Score: {score:.0f}/100 | LCP: {lcp}")
        print(f"  - Mobile Viewport: {'✓ Found' if data['viewport'] else '✗ Missing'}")
        print(f"  - Heavy Images (>100KB): {data['heavy_images']}")

        print(f"\n{Fore.YELLOW}[4/10] LINK EQUITY & PAGE RANK")
        print(f"  - Internal Links: {data['internal_count']} | External: {data['external_count']}")

        print(f"\n{Fore.YELLOW}[5/10] RENDERING & ARCHITECTURE")
        print(f"  - Schema Types: {', '.join(data['schemas']) if data['schemas'] else 'None Found'}")
        if data['js_risk']: print(f"  - {Fore.RED}⚠️ HIGH RISK: Site relies on JS rendering for content.")

        print(f"\n{Fore.YELLOW}[6/10] CONTENT & AI SENTIMENT")
        print(f"  - Word Count: {data['word_count']} | H1 Tags: {data['h1s']}")
        print(f"  - Brand Tone: {data['sentiment']}")

        print(f"\n{Fore.YELLOW}[7/10] SEMANTIC KNOWLEDGE GRAPH")
        print(f"  - Top Entities: {', '.join(list(data['entities'])[:8])}")

        if comp_url:
            print(f"\n{Fore.MAGENTA}[8/10] COMPETITIVE GAP ANALYSIS")
            c_data = full_audit(comp_url)
            if c_data:
                gap = c_data['entities'] - data['entities']
                print(f"  - Missing Topics: {', '.join(list(gap)[:10]) if gap else 'None'}")

    print(f"\n{Fore.CYAN}=== [10/10] AUDIT COMPLETE | SAVED TO TITAN_SEO_AUDITOR.txt ===")
    sys.stdout.log.close()
    sys.stdout = sys.stdout.terminal

if __name__ == "__main__":
    run_omega()