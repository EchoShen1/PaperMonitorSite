"""
Google Scholar Scraper
Fetches papers from Google Scholar (with rate limiting)
Note: Google Scholar doesn't have an official API, so this uses web scraping
"""

import logging
import time
import random
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class GoogleScholarScraper:
    """
    Scraper for Google Scholar
    WARNING: Google Scholar may block requests. Use with caution and rate limiting.
    """

    BASE_URL = "https://scholar.google.com/scholar"

    def __init__(self):
        self.session = requests.Session()
        # Use a realistic user agent
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.last_request_time = 0
        self.min_delay = 5  # Minimum 5 seconds between requests
        logger.info("GoogleScholarScraper initialized")

    def search_papers(
        self,
        keywords: List[str],
        max_results: int = 20,
        days_back: int = 7
    ) -> List[Dict]:
        """
        Search for papers on Google Scholar

        Args:
            keywords: List of keywords to search for
            max_results: Maximum results per keyword (keep low to avoid blocking)
            days_back: How many days back to search

        Returns:
            List of paper dictionaries
        """
        papers = []
        current_year = datetime.utcnow().year

        for keyword in keywords:
            try:
                logger.info(f"Searching Google Scholar for: {keyword}")

                # Rate limiting
                self._rate_limit()

                # Build query
                params = {
                    'q': keyword,
                    'hl': 'en',
                    'as_ylo': current_year,  # Only current year
                    'num': min(max_results, 20)  # Max 20 per request
                }

                response = self.session.get(
                    self.BASE_URL,
                    params=params,
                    timeout=30
                )

                if response.status_code == 429:
                    logger.warning("Rate limited by Google Scholar. Waiting...")
                    time.sleep(60)  # Wait 1 minute
                    continue

                response.raise_for_status()

                # Parse results
                soup = BeautifulSoup(response.content, 'html.parser')
                results = soup.find_all('div', class_='gs_ri')

                logger.info(f"Found {len(results)} results for: {keyword}")

                for result in results:
                    try:
                        paper = self._parse_result(result, keyword)
                        if paper:
                            papers.append(paper)
                    except Exception as e:
                        logger.error(f"Error parsing result: {e}")
                        continue

            except Exception as e:
                logger.error(f"Error searching Google Scholar for '{keyword}': {e}")
                continue

        # Remove duplicates by URL
        unique_papers = {paper['url']: paper for paper in papers if paper.get('url')}
        return list(unique_papers.values())

    def _parse_result(self, result, keyword: str) -> Optional[Dict]:
        """Parse a Google Scholar search result"""
        try:
            # Extract title and URL
            title_elem = result.find('h3', class_='gs_rt')
            if not title_elem:
                return None

            # Get link
            link = title_elem.find('a')
            if link:
                title = link.get_text(strip=True)
                url = link.get('href', '')
            else:
                title = title_elem.get_text(strip=True)
                url = ''

            # Remove [PDF] or [HTML] tags
            title = title.replace('[PDF]', '').replace('[HTML]', '').strip()

            if not title or not url:
                return None

            # Extract authors and publication info
            authors_elem = result.find('div', class_='gs_a')
            authors = None
            if authors_elem:
                authors_text = authors_elem.get_text(strip=True)
                # Authors are usually before the first '-'
                if '-' in authors_text:
                    authors = authors_text.split('-')[0].strip()

            # Extract abstract/snippet
            abstract_elem = result.find('div', class_='gs_rs')
            abstract = abstract_elem.get_text(strip=True) if abstract_elem else None

            return {
                'title': title,
                'url': url,
                'source': 'scholar',
                'authors': authors,
                'abstract': abstract,
                'published_date': datetime.utcnow(),  # Scholar doesn't provide exact dates easily
                'matched_keyword': keyword
            }

        except Exception as e:
            logger.error(f"Error parsing Google Scholar result: {e}")
            return None

    def _rate_limit(self):
        """Implement rate limiting to avoid being blocked"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time

        if time_since_last < self.min_delay:
            sleep_time = self.min_delay - time_since_last
            # Add random jitter
            sleep_time += random.uniform(1, 3)
            logger.info(f"Rate limiting: sleeping for {sleep_time:.2f} seconds")
            time.sleep(sleep_time)

        self.last_request_time = time.time()


# Global instance
scholar_scraper = GoogleScholarScraper()


def search_google_scholar(
    keywords: List[str],
    max_results: int = 20,
    days_back: int = 7
) -> List[Dict]:
    """
    Search Google Scholar for papers

    Note: Use sparingly to avoid being blocked
    """
    return scholar_scraper.search_papers(keywords, max_results, days_back)
