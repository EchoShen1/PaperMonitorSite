"""
arXiv Scraper
Fetches papers from arXiv using their official API
"""

import logging
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class ArxivScraper:
    """Scraper for arXiv papers using official API"""

    BASE_URL = "http://export.arxiv.org/api/query"

    def __init__(self):
        self.session = requests.Session()
        logger.info("ArxivScraper initialized")

    def search_papers(
        self,
        keywords: List[str],
        max_results: int = 100,
        days_back: int = 7
    ) -> List[Dict]:
        """
        Search for papers on arXiv matching keywords

        Args:
            keywords: List of keywords to search for
            max_results: Maximum TOTAL number of results to return (across all keywords)
            days_back: How many days back to search

        Returns:
            List of paper dictionaries
        """
        papers = []
        # Request enough per keyword to ensure we get 20+ after filtering
        # Each keyword gets at least 10 results
        results_per_keyword = max(10, max_results)

        for keyword in keywords:
            # Stop if we already have enough papers
            if len(papers) >= max_results:
                logger.info(f"Already have {len(papers)} papers, stopping search")
                break

            try:
                # Build search query
                query = f'all:{keyword}'

                # Calculate date range
                end_date = datetime.utcnow()
                start_date = end_date - timedelta(days=days_back)

                params = {
                    'search_query': query,
                    'start': 0,
                    'max_results': results_per_keyword,
                    'sortBy': 'submittedDate',
                    'sortOrder': 'descending'
                }

                logger.info(f"Searching arXiv for keyword: {keyword} (max {results_per_keyword} results)")
                response = self.session.get(self.BASE_URL, params=params, timeout=30)
                response.raise_for_status()

                # Parse XML response
                root = ET.fromstring(response.content)
                namespace = {'atom': 'http://www.w3.org/2005/Atom'}

                entries = root.findall('atom:entry', namespace)
                logger.info(f"Found {len(entries)} papers for keyword: {keyword}")

                for entry in entries:
                    # Stop if we have enough papers
                    if len(papers) >= max_results:
                        break

                    try:
                        paper = self._parse_entry(entry, namespace, keyword)
                        if paper and self._is_within_date_range(paper['published_date'], start_date):
                            papers.append(paper)
                    except Exception as e:
                        logger.error(f"Error parsing entry: {e}")
                        continue

            except Exception as e:
                logger.error(f"Error searching arXiv for keyword '{keyword}': {e}")
                continue

        # Remove duplicates by URL
        unique_papers = {paper['url']: paper for paper in papers}
        result = list(unique_papers.values())[:max_results]
        logger.info(f"Returning {len(result)} unique papers from arXiv")
        return result

    def _parse_entry(self, entry, namespace: Dict, keyword: str) -> Optional[Dict]:
        """Parse an arXiv entry XML element"""
        try:
            # Extract fields
            title = entry.find('atom:title', namespace).text.strip().replace('\n', ' ')
            summary = entry.find('atom:summary', namespace).text.strip().replace('\n', ' ')
            published = entry.find('atom:published', namespace).text
            url = entry.find('atom:id', namespace).text

            # Extract authors
            authors = []
            for author in entry.findall('atom:author', namespace):
                name = author.find('atom:name', namespace)
                if name is not None:
                    authors.append(name.text)

            authors_str = ', '.join(authors) if authors else None

            # Parse published date
            published_date = datetime.strptime(published, '%Y-%m-%dT%H:%M:%SZ')

            return {
                'title': title,
                'url': url,
                'source': 'arxiv',
                'authors': authors_str,
                'abstract': summary,
                'published_date': published_date,
                'matched_keyword': keyword
            }

        except Exception as e:
            logger.error(f"Error parsing arXiv entry: {e}")
            return None

    def _is_within_date_range(self, published_date: datetime, start_date: datetime) -> bool:
        """Check if paper is within date range"""
        return published_date >= start_date

    def get_paper_by_id(self, arxiv_id: str) -> Optional[Dict]:
        """
        Get a specific paper by arXiv ID

        Args:
            arxiv_id: arXiv paper ID (e.g., "2301.12345")

        Returns:
            Paper dictionary or None
        """
        try:
            params = {
                'id_list': arxiv_id,
                'max_results': 1
            }

            response = self.session.get(self.BASE_URL, params=params, timeout=30)
            response.raise_for_status()

            root = ET.fromstring(response.content)
            namespace = {'atom': 'http://www.w3.org/2005/Atom'}

            entry = root.find('atom:entry', namespace)
            if entry is not None:
                return self._parse_entry(entry, namespace, '')

            return None

        except Exception as e:
            logger.error(f"Error fetching arXiv paper {arxiv_id}: {e}")
            return None


# Global instance
arxiv_scraper = ArxivScraper()


def search_arxiv(keywords: List[str], max_results: int = 100, days_back: int = 7) -> List[Dict]:
    """Search arXiv for papers matching keywords"""
    return arxiv_scraper.search_papers(keywords, max_results, days_back)


def get_arxiv_paper(arxiv_id: str) -> Optional[Dict]:
    """Get specific arXiv paper by ID"""
    return arxiv_scraper.get_paper_by_id(arxiv_id)
