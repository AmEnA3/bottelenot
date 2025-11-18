import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import logging
import re
from urllib.parse import urljoin

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set a realistic user-agent to avoid blocking
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

# Keywords to filter announcements - only posts containing these Arabic words are considered announcements
ANNOUNCEMENT_KEYWORDS = ["إعلان", "اعلان"]


def get_pdf_from_post(post_url: str) -> Optional[str]:
    """Extract PDF link from announcement page.
    
    Only extracts links that end with .pdf
    
    Args:
        post_url: URL of the announcement page
        
    Returns:
        PDF URL or None if not found
    """
    try:
        logger.info("Fetching PDF from post: %s", post_url)
        response = requests.get(post_url, headers=HEADERS, timeout=15)
        response.raise_for_status()
        response.encoding = "utf-8"
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Find all links that end with .pdf
        for link in soup.find_all("a", href=True):
            href = link.get("href", "")
            if href and href.endswith(".pdf"):
                # Convert relative URL to absolute
                pdf_url = urljoin(post_url, href)
                logger.info("Found PDF: %s", pdf_url)
                return pdf_url
        
        logger.debug("No PDF found in post: %s", post_url)
        return None
        
    except Exception as e:
        logger.error("Error fetching PDF from post %s: %s", post_url, e)
        return None


def fetch_announcements(url: str, max_items: int = 4) -> List[Dict]:
    """Fetch latest announcements from a faculty page.
    
    Args:
        url: Faculty page URL
        max_items: Maximum number of announcements to return (default 4)
        
    Returns:
        List of dicts with keys: 'title', 'date', 'pdf'
        Note: Does NOT include webpage link
    """
    if not url:
        logger.warning("Empty URL provided to fetch_announcements")
        return []

    try:
        logger.info("Fetching announcements from %s", url)
        resp = requests.get(url, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        resp.encoding = "utf-8"
    except requests.exceptions.Timeout:
        logger.error("Timeout fetching %s", url)
        return []
    except requests.exceptions.ConnectionError as e:
        logger.error("Connection error fetching %s: %s", url, e)
        return []
    except requests.exceptions.HTTPError as e:
        logger.error("HTTP error %s for %s", e.response.status_code, url)
        return []
    except Exception as exc:
        logger.exception("Unexpected error fetching %s: %s", url, exc)
        return []

    announcements = parse_announcements(resp.text, base_url=url)
    
    # Extract PDF for each announcement
    results = []
    for ann in announcements[:max_items]:
        post_link = ann.get("link")
        pdf_link = None
        if post_link:
            pdf_link = get_pdf_from_post(post_link)
        
        # Create result with only title, date, and pdf (no webpage link)
        result = {
            "title": ann.get("title", ""),
            "date": ann.get("date"),
            "pdf": pdf_link if pdf_link else "❌ No PDF available"
        }
        results.append(result)
    
    logger.info("Parsed %d announcements with PDFs from %s", len(results), url)
    return results


def parse_announcements(html: str, base_url: str = "") -> List[Dict]:
    """استخراج الإعلانات من HTML.
    
    يبحث عن روابط <a> التي تحتوي على كلمات "اعلان" أو "إعلان" في النص.
    
    Returns:
        قائمة من القواميس تحتوي على: 'title', 'link', 'date'
    """
    soup = BeautifulSoup(html, "lxml")
    announcements = []

    # البحث عن جميع روابط <a> التي تحتوي على كلمات الإعلان
    all_links = soup.find_all("a", href=True)
    
    for link in all_links:
        try:
            title = link.get_text(strip=True)
            
            # تخطي إذا كان العنوان قصيراً أو لا يحتوي على كلمات الإعلان
            if len(title) < 5 or not any(keyword in title for keyword in ANNOUNCEMENT_KEYWORDS):
                continue
            
            # الحصول على الرابط
            href = link.get("href", "")
            if not href:
                continue
            
            # تحويل الرابط النسبي إلى مطلق
            if href.startswith("http"):
                full_url = href
            else:
                full_url = urljoin(base_url, href)
            
            # تخطي الروابط غير الصالحة
            if not full_url.startswith("http"):
                continue
            if "mailto:" in full_url or "tel:" in full_url:
                continue
            
            # البحث عن التاريخ في العناصر المجاورة
            date_text = None
            parent = link.find_parent()
            if parent:
                date_text = extract_date(parent)
            
            announcements.append({
                "title": title,
                "link": full_url,
                "date": date_text
            })
            logger.debug("Found announcement: %s", title[:50])
            
        except Exception as e:
            logger.debug("Error processing link: %s", e)
            continue

    # إزالة التكرارات مع الحفاظ على الترتيب
    seen = set()
    unique = []
    for ann in announcements:
        key = ann["title"].strip().lower()
        if key not in seen:
            seen.add(key)
            unique.append(ann)

    logger.info("Total unique announcements found: %d", len(unique))
    return unique


def extract_announcement_from_item(item, base_url: str = "") -> Optional[Dict]:
    """Extract announcement (title, link, date) from a single HTML element.

    Returns a dict with 'title', 'link', 'date' or None if extraction fails.
    """
    try:
        # Try to find title in common elements
        title_elem = item.find(["h1", "h2", "h3", "h4", "a"])
        if not title_elem:
            return None

        title = title_elem.get_text(strip=True)
        if not title or len(title) < 5:
            return None

        # Try to find a link
        link_elem = item.find("a")
        link = None
        if link_elem:
            href = link_elem.get("href", "")
            link = urljoin(base_url, href) if href else None

        # Try to find a date
        date_text = extract_date(item)

        return {"title": title, "link": link, "date": date_text}
    except Exception as e:
        logger.debug(f"Error extracting announcement: {e}")
        return None


def extract_date(element) -> Optional[str]:
    """Try to extract a date string from an element.

    Looks for:
    - data-date attributes
    - time elements
    - Date-like text patterns (DD/MM/YYYY, DD-MM-YYYY, etc.)
    """
    try:
        # Look for time element
        time_elem = element.find("time")
        if time_elem:
            date_str = time_elem.get("datetime") or time_elem.get_text(strip=True)
            if date_str:
                return date_str

        # Look for data-date attribute
        data_date = element.get("data-date")
        if data_date:
            return data_date

        # Search for date pattern in text
        text = element.get_text()
        # Pattern: DD/MM/YYYY or DD-MM-YYYY or DD/MM/YY
        date_match = re.search(r"\d{1,2}[-/]\d{1,2}[-/]\d{2,4}", text)
        if date_match:
            return date_match.group(0)

        return None
    except Exception as e:
        logger.debug(f"Error extracting date: {e}")
        return None


def fetch_last_announcements(faculty_url: str, limit: int = 4) -> List[Dict]:
    """Fetch last announcements from a faculty.
    
    Args:
        faculty_url: URL of the faculty page
        limit: Maximum number of announcements to fetch (default 4)
        
    Returns:
        List of dicts with 'title', 'date', 'pdf'
    """
    return fetch_announcements(faculty_url, max_items=limit)
