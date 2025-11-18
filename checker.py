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


def fetch_announcements(url: str, max_items: int = 4) -> List[Dict]:
    """Fetch announcements from a faculty page.

    Args:
        url: The faculty announcement page URL
        max_items: Maximum number of announcements to return (default 4)

    Returns:
        List of dicts with keys: 'title', 'link', 'date'
        Returns empty list on error.
    """
    if not url:
        logger.warning("Empty URL provided to fetch_announcements")
        return []

    try:
        logger.info("Fetching announcements from %s", url)
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        resp.encoding = "utf-8"  # Ensure proper encoding for Arabic text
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
    logger.info("Parsed %d announcements from %s", len(announcements), url)
    return announcements[:max_items]


def parse_announcements(html: str, base_url: str = "") -> List[Dict]:
    """Parse announcements from HTML.

    Returns list of dicts with 'title', 'link', 'date' keys.
    Extracts announcements from common blog/news page structures.
    """
    soup = BeautifulSoup(html, "lxml")
    announcements = []

    # Common selectors for news/announcement items
    # Try to find article containers, post items, or news blocks
    selectors = [
        "article",  # semantic HTML5
        ".post",  # common class name
        ".news-item",
        ".announcement",
        ".actualite",
        "[role='article']",  # ARIA role
        ".item",  # generic item
    ]

    for selector in selectors:
        try:
            items = soup.select(selector)
            if items:
                logger.debug(f"Found {len(items)} items with selector: {selector}")
                for item in items:
                    ann = extract_announcement_from_item(item, base_url)
                    if ann and ann["title"]:
                        announcements.append(ann)
        except Exception as e:
            logger.debug(f"Error with selector {selector}: {e}")
            continue

    # If no items found with selectors, fallback: look for all links
    if not announcements:
        logger.debug("No items found with selectors, trying fallback: all links")
        for link in soup.find_all("a", limit=20):  # limit to avoid spam
            title = link.get_text(strip=True)
            if len(title) > 10:  # filter out short/junk links
                href = link.get("href", "")
                href = urljoin(base_url, href) if href else None
                if href and href.startswith("http"):
                    announcements.append({"title": title, "link": href, "date": None})

    # Remove duplicates while preserving order
    seen = set()
    unique = []
    for ann in announcements:
        key = ann["title"]
        if key not in seen:
            seen.add(key)
            unique.append(ann)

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


def format_announcements(announcements: List[Dict], faculty_name: str) -> str:
    """Format a list of announcements in the exact requested format.

    Args:
        announcements: List of announcement dicts from fetch_announcements
        faculty_name: Arabic name of the faculty

    Returns:
        Formatted message string with exact format: العنوان, التاريخ, الرابط
    """
    if not announcements:
        return f"📭 لم نجد إعلانات في {faculty_name}\n\nحاول لاحقاً."

    msg = f"📢 أحدث الإعلانات من {faculty_name}\n"
    msg += "=" * 50 + "\n\n"

    for i, ann in enumerate(announcements, 1):
        msg += f"📌 الإعلان #{i}\n"
        msg += f"العنوان: {ann['title']}\n"
        if ann.get("date"):
            msg += f"التاريخ: {ann['date']}\n"
        if ann.get("link"):
            msg += f"الرابط: {ann['link']}\n"
        msg += "\n" + "-" * 50 + "\n\n"

    return msg
