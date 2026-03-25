"""
RSS Feed Scraper
Fetches papers from RSS feeds (journals, researcher blogs, etc.)
"""

import logging
import feedparser
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


class RSSFeedScraper:
    """Scraper for RSS feeds"""

    # Common academic RSS feeds
    DEFAULT_FEEDS = [
        "http://arxiv.org/rss/cs.AI",  # arXiv AI
        "http://arxiv.org/rss/cs.LG",  # arXiv Machine Learning
        "http://arxiv.org/rss/cs.CL",  # arXiv Computation and Language
        "https://distill.pub/rss.xml",  # Distill
        "https://openai.com/blog/rss/",  # OpenAI Blog
    ]

    def __init__(self, custom_feeds: Optional[List[str]] = None):
        """
        Initialize RSS scraper

        Args:
            custom_feeds: Optional list of custom RSS feed URLs
        """
        self.feeds = custom_feeds if custom_feeds else self.DEFAULT_FEEDS
        logger.info(f"RSSFeedScraper initialized with {len(self.feeds)} feeds")

    def fetch_all_feeds(
        self,
        keywords: Optional[List[str]] = None,
        days_back: int = 7
    ) -> List[Dict]:
        """
        Fetch papers from all RSS feeds

        Args:
            keywords: Optional list of keywords to filter by
            days_back: How many days back to fetch

        Returns:
            List of paper dictionaries
        """
        all_papers = []
        cutoff_date = datetime.utcnow() - timedelta(days=days_back)

        for feed_url in self.feeds:
            try:
                papers = self.fetch_feed(feed_url, keywords, cutoff_date)
                all_papers.extend(papers)
                logger.info(f"Fetched {len(papers)} papers from {feed_url}")
            except Exception as e:
                logger.error(f"Error fetching feed {feed_url}: {e}")
                continue

        # Remove duplicates by URL
        unique_papers = {paper['url']: paper for paper in all_papers}
        return list(unique_papers.values())

    def fetch_feed(
        self,
        feed_url: str,
        keywords: Optional[List[str]] = None,
        cutoff_date: Optional[datetime] = None
    ) -> List[Dict]:
        """
        Fetch papers from a single RSS feed

        Args:
            feed_url: URL of the RSS feed
            keywords: Optional keywords to filter by
            cutoff_date: Optional cutoff date

        Returns:
            List of paper dictionaries
        """
        papers = []

        try:
            # Parse feed
            feed = feedparser.parse(feed_url)

            if feed.bozo:
                logger.warning(f"Feed parsing warning for {feed_url}: {feed.bozo_exception}")

            # Process entries
            for entry in feed.entries:
                try:
                    paper = self._parse_entry(entry, feed_url)

                    if not paper:
                        continue

                    # Filter by date
                    if cutoff_date and paper['published_date']:
                        if paper['published_date'] < cutoff_date:
                            continue

                    # Filter by keywords
                    if keywords:
                        if not self._matches_keywords(paper, keywords):
                            continue

                    papers.append(paper)

                except Exception as e:
                    logger.error(f"Error parsing entry from {feed_url}: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error fetching RSS feed {feed_url}: {e}")

        return papers

    def _parse_entry(self, entry, feed_url: str) -> Optional[Dict]:
        """Parse an RSS feed entry"""
        try:
            # Extract title
            title = entry.get('title', '').strip()
            if not title:
                return None

            # Extract URL
            url = entry.get('link', '')
            if not url:
                return None

            # Extract summary/description
            summary = entry.get('summary', entry.get('description', '')).strip()

            # Extract authors
            authors = None
            if 'authors' in entry:
                authors = ', '.join([author.get('name', '') for author in entry.authors])
            elif 'author' in entry:
                authors = entry.author

            # Extract published date
            published_date = None
            if 'published_parsed' in entry and entry.published_parsed:
                published_date = datetime(*entry.published_parsed[:6])
            elif 'updated_parsed' in entry and entry.updated_parsed:
                published_date = datetime(*entry.updated_parsed[:6])

            # Determine source from feed URL
            source = self._extract_source(feed_url)

            return {
                'title': title,
                'url': url,
                'source': source,
                'authors': authors,
                'abstract': summary,
                'published_date': published_date,
                'matched_keyword': None
            }

        except Exception as e:
            logger.error(f"Error parsing RSS entry: {e}")
            return None

    def _extract_source(self, feed_url: str) -> str:
        """Extract source name from feed URL"""
        try:
            domain = urlparse(feed_url).netloc
            # Remove www. prefix
            domain = domain.replace('www.', '')
            return f"rss:{domain}"
        except:
            return "rss"

    def _matches_keywords(self, paper: Dict, keywords: List[str]) -> bool:
        """Check if paper matches any keyword"""
        text = f"{paper['title']} {paper.get('abstract', '')}".lower()

        for keyword in keywords:
            if keyword.lower() in text:
                paper['matched_keyword'] = keyword
                return True

        return False

    def add_feed(self, feed_url: str):
        """Add a new RSS feed"""
        if feed_url not in self.feeds:
            self.feeds.append(feed_url)
            logger.info(f"Added RSS feed: {feed_url}")

    def remove_feed(self, feed_url: str):
        """Remove an RSS feed"""
        if feed_url in self.feeds:
            self.feeds.remove(feed_url)
            logger.info(f"Removed RSS feed: {feed_url}")


# Global instance
rss_scraper = RSSFeedScraper()


def fetch_rss_papers(keywords: Optional[List[str]] = None, days_back: int = 7) -> List[Dict]:
    """Fetch papers from RSS feeds"""
    return rss_scraper.fetch_all_feeds(keywords, days_back)


def add_rss_feed(feed_url: str):
    """Add a custom RSS feed"""
    rss_scraper.add_feed(feed_url)


def remove_rss_feed(feed_url: str):
    """Remove an RSS feed"""
    rss_scraper.remove_feed(feed_url)
