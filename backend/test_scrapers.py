"""
Test script for all scrapers
"""

import logging
from services.scrapers import (
    search_arxiv,
    fetch_rss_papers,
    search_google_scholar,
    scrape_blogs
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


def test_arxiv_scraper():
    """Test arXiv scraper"""
    print("\n" + "=" * 60)
    print("Testing arXiv Scraper")
    print("=" * 60)

    keywords = ["transformer", "attention mechanism"]
    papers = search_arxiv(keywords, max_results=5, days_back=30)

    print(f"\nFound {len(papers)} papers from arXiv")
    for i, paper in enumerate(papers[:3], 1):
        print(f"\n{i}. {paper['title']}")
        print(f"   Authors: {paper['authors']}")
        print(f"   URL: {paper['url']}")
        print(f"   Matched: {paper['matched_keyword']}")


def test_rss_scraper():
    """Test RSS feed scraper"""
    print("\n" + "=" * 60)
    print("Testing RSS Feed Scraper")
    print("=" * 60)

    keywords = ["machine learning", "deep learning"]
    papers = fetch_rss_papers(keywords, days_back=30)

    print(f"\nFound {len(papers)} papers from RSS feeds")
    for i, paper in enumerate(papers[:3], 1):
        print(f"\n{i}. {paper['title']}")
        print(f"   Source: {paper['source']}")
        print(f"   URL: {paper['url']}")
        if paper['matched_keyword']:
            print(f"   Matched: {paper['matched_keyword']}")


def test_scholar_scraper():
    """Test Google Scholar scraper"""
    print("\n" + "=" * 60)
    print("Testing Google Scholar Scraper")
    print("=" * 60)
    print("⚠️  WARNING: This may be rate-limited by Google")

    keywords = ["neural networks"]
    papers = search_google_scholar(keywords, max_results=5, days_back=30)

    print(f"\nFound {len(papers)} papers from Google Scholar")
    for i, paper in enumerate(papers[:3], 1):
        print(f"\n{i}. {paper['title']}")
        if paper['authors']:
            print(f"   Authors: {paper['authors']}")
        print(f"   URL: {paper['url']}")
        print(f"   Matched: {paper['matched_keyword']}")


def test_blog_scraper():
    """Test blog scraper"""
    print("\n" + "=" * 60)
    print("Testing Blog Scraper")
    print("=" * 60)

    keywords = ["AI", "research"]
    articles = scrape_blogs(keywords, days_back=30)

    print(f"\nFound {len(articles)} articles from blogs")
    for i, article in enumerate(articles[:3], 1):
        print(f"\n{i}. {article['title']}")
        print(f"   Source: {article['source']}")
        print(f"   URL: {article['url']}")
        if article['matched_keyword']:
            print(f"   Matched: {article['matched_keyword']}")


def main():
    """Run all scraper tests"""
    print("\n🔍 Paper Scraper Test Suite\n")

    try:
        # Test arXiv (most reliable)
        test_arxiv_scraper()

        # Test RSS feeds
        test_rss_scraper()

        # Test blogs
        test_blog_scraper()

        # Test Google Scholar (may be rate-limited)
        response = input("\n\nTest Google Scholar? (may be rate-limited) [y/N]: ")
        if response.lower() == 'y':
            test_scholar_scraper()

        print("\n\n" + "=" * 60)
        print("✅ Scraper tests completed!")
        print("=" * 60)

    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
