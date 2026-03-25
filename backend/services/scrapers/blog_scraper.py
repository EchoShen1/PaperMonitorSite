"""
Generic Blog/Website Scraper
Fetches papers and articles from researcher blogs and websites
"""

import logging
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

logger = logging.getLogger(__name__)


class BlogScraper:
    """Generic scraper for researcher blogs and websites"""

    # Common researcher blogs and websites
    DEFAULT_SITES = [
        "https://ai.googleblog.com/",
        "https://blog.research.google/",
        "https://www.deepmind.com/blog",
        "https://blog.openai.com/",
        "https://ai.meta.com/blog/",
        "https://www.microsoft.com/en-us/research/blog/",
    ]

    def __init__(self, custom_sites: Optional[List[str]] = None):
        """
        Initialize blog scraper

        Args:
            custom_sites: Optional list of custom blog URLs
        """
        self.sites = custom_sites if custom_sites else self.DEFAULT_SITES
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        logger.info(f"BlogScraper initialized with {len(self.sites)} sites")

    def scrape_all_sites(
        self,
        keywords: Optional[List[str]] = None,
        days_back: int = 7
    ) -> List[Dict]:
        """
        Scrape all configured sites

        Args:
            keywords: Optional keywords to filter by
            days_back: How many days back to scrape

        Returns:
            List of article/paper dictionaries
        """
        all_articles = []

        for site_url in self.sites:
            try:
                articles = self.scrape_site(site_url, keywords)
                all_articles.extend(articles)
                logger.info(f"Scraped {len(articles)} articles from {site_url}")
            except Exception as e:
                logger.error(f"Error scraping {site_url}: {e}")
                continue

        # Remove duplicates by URL
        unique_articles = {article['url']: article for article in all_articles}
        return list(unique_articles.values())

    def scrape_site(
        self,
        site_url: str,
        keywords: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        Scrape a single site

        Args:
            site_url: URL of the site to scrape
            keywords: Optional keywords to filter by

        Returns:
            List of article dictionaries
        """
        articles = []

        try:
            response = self.session.get(site_url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Try to find article links
            # This is a generic approach - may need customization per site
            article_links = self._find_article_links(soup, site_url)

            for link in article_links[:20]:  # Limit to 20 articles per site
                try:
                    article = self._scrape_article(link, keywords)
                    if article:
                        articles.append(article)
                except Exception as e:
                    logger.error(f"Error scraping article {link}: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error scraping site {site_url}: {e}")

        return articles

    def _find_article_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Find article links on a page"""
        links = []

        # Common patterns for blog article links
        selectors = [
            'article a',
            '.post a',
            '.blog-post a',
            'h2 a',
            'h3 a',
            '.entry-title a',
        ]

        for selector in selectors:
            elements = soup.select(selector)
            for elem in elements:
                href = elem.get('href')
                if href:
                    # Convert relative URLs to absolute
                    full_url = urljoin(base_url, href)
                    # Only include URLs from the same domain
                    if urlparse(full_url).netloc == urlparse(base_url).netloc:
                        if full_url not in links:
                            links.append(full_url)

        return links

    def _scrape_article(
        self,
        article_url: str,
        keywords: Optional[List[str]] = None
    ) -> Optional[Dict]:
        """Scrape a single article"""
        try:
            response = self.session.get(article_url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract title
            title = None
            title_elem = soup.find('h1')
            if title_elem:
                title = title_elem.get_text(strip=True)

            if not title:
                return None

            # Extract content/abstract
            abstract = None
            # Try common content selectors
            content_selectors = [
                'article',
                '.post-content',
                '.entry-content',
                '.content',
                'main'
            ]

            for selector in content_selectors:
                content_elem = soup.select_one(selector)
                if content_elem:
                    # Get first few paragraphs as abstract
                    paragraphs = content_elem.find_all('p', limit=3)
                    abstract = ' '.join([p.get_text(strip=True) for p in paragraphs])
                    break

            # Extract author
            authors = None
            author_selectors = [
                '.author',
                '.byline',
                '[rel="author"]',
                '.post-author'
            ]

            for selector in author_selectors:
                author_elem = soup.select_one(selector)
                if author_elem:
                    authors = author_elem.get_text(strip=True)
                    break

            # Extract date
            published_date = None
            date_selectors = [
                'time',
                '.date',
                '.published',
                '[datetime]'
            ]

            for selector in date_selectors:
                date_elem = soup.select_one(selector)
                if date_elem:
                    datetime_attr = date_elem.get('datetime')
                    if datetime_attr:
                        try:
                            published_date = datetime.fromisoformat(datetime_attr.replace('Z', '+00:00'))
                        except:
                            pass
                    break

            # Filter by keywords if provided
            if keywords:
                text = f"{title} {abstract or ''}".lower()
                matched_keyword = None
                for keyword in keywords:
                    if keyword.lower() in text:
                        matched_keyword = keyword
                        break

                if not matched_keyword:
                    return None
            else:
                matched_keyword = None

            # Extract source from URL
            source = f"blog:{urlparse(article_url).netloc}"

            return {
                'title': title,
                'url': article_url,
                'source': source,
                'authors': authors,
                'abstract': abstract,
                'published_date': published_date or datetime.utcnow(),
                'matched_keyword': matched_keyword
            }

        except Exception as e:
            logger.error(f"Error scraping article {article_url}: {e}")
            return None

    def add_site(self, site_url: str):
        """Add a new site to scrape"""
        if site_url not in self.sites:
            self.sites.append(site_url)
            logger.info(f"Added site: {site_url}")

    def remove_site(self, site_url: str):
        """Remove a site"""
        if site_url in self.sites:
            self.sites.remove(site_url)
            logger.info(f"Removed site: {site_url}")


# Global instance
blog_scraper = BlogScraper()


def scrape_blogs(keywords: Optional[List[str]] = None, days_back: int = 7) -> List[Dict]:
    """Scrape articles from blogs"""
    return blog_scraper.scrape_all_sites(keywords, days_back)


def add_blog_site(site_url: str):
    """Add a custom blog site"""
    blog_scraper.add_site(site_url)


def remove_blog_site(site_url: str):
    """Remove a blog site"""
    blog_scraper.remove_site(site_url)
