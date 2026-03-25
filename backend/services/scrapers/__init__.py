"""
Scrapers Package
Unified interface for all paper scrapers
"""

from services.scrapers.arxiv_scraper import search_arxiv, get_arxiv_paper
from services.scrapers.rss_scraper import fetch_rss_papers, add_rss_feed, remove_rss_feed
from services.scrapers.scholar_scraper import search_google_scholar
from services.scrapers.blog_scraper import scrape_blogs, add_blog_site, remove_blog_site

__all__ = [
    'search_arxiv',
    'get_arxiv_paper',
    'fetch_rss_papers',
    'add_rss_feed',
    'remove_rss_feed',
    'search_google_scholar',
    'scrape_blogs',
    'add_blog_site',
    'remove_blog_site',
]
