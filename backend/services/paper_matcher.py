"""
Paper Matcher Service
Matches papers from scrapers to user keywords and stores them in database
"""

import logging
import json
from typing import List, Dict, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from models import User, Keyword, Paper, UserPaper
from services.scrapers import (
    search_arxiv,
    fetch_rss_papers,
    search_google_scholar,
    scrape_blogs
)

logger = logging.getLogger(__name__)


class PaperMatcherService:
    """Service for matching papers to user keywords"""

    def __init__(self):
        logger.info("PaperMatcherService initialized")

    def fetch_all_papers(
        self,
        db: Session,
        keywords: List[str],
        days_back: int = 7,
        use_scholar: bool = False,
        max_total: int = 20
    ) -> List[Dict]:
        """
        Fetch papers from all sources until we have enough unique, non-duplicate, MATCHING papers

        Args:
            db: Database session
            keywords: List of keywords to search for
            days_back: How many days back to search
            use_scholar: Whether to use Google Scholar (may be rate-limited)
            max_total: Target number of NEW, MATCHING papers to fetch

        Returns:
            List of paper dictionaries that match keywords
        """
        all_papers = []
        current_days_back = days_back

        # Get existing paper URLs to avoid duplicates
        existing_urls = set()
        existing_papers = db.query(Paper.url).all()
        for (url,) in existing_papers:
            existing_urls.add(url)

        logger.info(f"Found {len(existing_urls)} existing papers in database")
        logger.info(f"Target: {max_total} NEW papers matching keywords: {keywords}")

        # Helper function to check if paper matches keywords
        def matches_keywords(paper_dict):
            text = f"{paper_dict['title']} {paper_dict.get('abstract', '')}".lower()
            for keyword in keywords:
                if keyword.lower() in text:
                    return True
            return False

        # Try fetching with increasing date ranges until we get enough NEW MATCHING papers
        max_attempts = 5  # Increase attempts
        for attempt in range(max_attempts):
            logger.info(f"Attempt {attempt + 1}/{max_attempts}: Fetching papers from last {current_days_back} days...")
            logger.info(f"Current count: {len(all_papers)}/{max_total}")

            # Fetch from arXiv
            try:
                logger.info(f"Fetching papers from arXiv...")
                # Request more to account for duplicates and filtering
                arxiv_papers = search_arxiv(keywords, max_results=max_total * 3, days_back=current_days_back)
                logger.info(f"Got {len(arxiv_papers)} papers from arXiv")

                # Filter out duplicates AND non-matching papers
                for paper in arxiv_papers:
                    if paper['url'] not in existing_urls and matches_keywords(paper):
                        all_papers.append(paper)
                        existing_urls.add(paper['url'])
                        if len(all_papers) >= max_total:
                            break

                logger.info(f"After filtering: {len(all_papers)} new matching papers")
            except Exception as e:
                logger.error(f"Error fetching from arXiv: {e}")

            # If we have enough, stop
            if len(all_papers) >= max_total:
                logger.info(f"Success! Got {len(all_papers)} new matching papers (target: {max_total})")
                break

            # Fetch from RSS feeds if we need more
            try:
                logger.info(f"Fetching papers from RSS feeds...")
                rss_papers = fetch_rss_papers(keywords, days_back=current_days_back)
                logger.info(f"Got {len(rss_papers)} papers from RSS")

                for paper in rss_papers:
                    if paper['url'] not in existing_urls and matches_keywords(paper):
                        all_papers.append(paper)
                        existing_urls.add(paper['url'])
                        if len(all_papers) >= max_total:
                            break

                logger.info(f"After filtering: {len(all_papers)} new matching papers")
            except Exception as e:
                logger.error(f"Error fetching from RSS: {e}")

            # If we have enough, stop
            if len(all_papers) >= max_total:
                logger.info(f"Success! Got {len(all_papers)} new matching papers (target: {max_total})")
                break

            # Fetch from blogs if we need more
            try:
                logger.info(f"Fetching articles from blogs...")
                blog_articles = scrape_blogs(keywords, days_back=current_days_back)
                logger.info(f"Got {len(blog_articles)} articles from blogs")

                for paper in blog_articles:
                    if paper['url'] not in existing_urls and matches_keywords(paper):
                        all_papers.append(paper)
                        existing_urls.add(paper['url'])
                        if len(all_papers) >= max_total:
                            break

                logger.info(f"After filtering: {len(all_papers)} new matching papers")
            except Exception as e:
                logger.error(f"Error fetching from blogs: {e}")

            # If we have enough, stop
            if len(all_papers) >= max_total:
                logger.info(f"Success! Got {len(all_papers)} new matching papers (target: {max_total})")
                break

            # If not enough and not last attempt, expand date range
            if attempt < max_attempts - 1:
                logger.info(f"Only got {len(all_papers)} new matching papers, expanding date range...")
                current_days_back = current_days_back * 2  # Double the date range
            else:
                logger.warning(f"Reached max attempts, only got {len(all_papers)} matching papers")

        logger.info(f"Final result: {len(all_papers)} new unique matching papers")
        return all_papers[:max_total]  # Limit to max_total

    def store_paper(self, db: Session, paper_dict: Dict) -> Optional[Paper]:
        """
        Store a paper in the database (if not already exists)

        Args:
            db: Database session
            paper_dict: Paper dictionary from scraper

        Returns:
            Paper object or None
        """
        try:
            # Check if paper already exists
            existing = db.query(Paper).filter(Paper.url == paper_dict['url']).first()
            if existing:
                return existing

            # Create new paper
            paper = Paper(
                title=paper_dict['title'],
                url=paper_dict['url'],
                source=paper_dict['source'],
                authors=paper_dict.get('authors'),
                abstract=paper_dict.get('abstract'),
                published_date=paper_dict.get('published_date'),
                discovered_at=datetime.utcnow()
            )

            db.add(paper)
            db.commit()
            db.refresh(paper)

            logger.info(f"Stored new paper: {paper.title[:50]}...")
            return paper

        except Exception as e:
            logger.error(f"Error storing paper: {e}")
            db.rollback()
            return None

    def match_papers_to_users(self, db: Session, papers: List[Dict]) -> Dict[int, List[Paper]]:
        """
        Match papers to users based on their keywords

        Args:
            db: Database session
            papers: List of paper dictionaries

        Returns:
            Dictionary mapping user_id to list of matched papers
        """
        user_matches = {}

        # Get all users with keywords
        users = db.query(User).join(Keyword).distinct().all()

        for user in users:
            # Get user's keywords
            keywords = [kw.keyword.lower() for kw in user.keywords]

            if not keywords:
                continue

            matched_papers = []

            for paper_dict in papers:
                # Check if paper matches any user keyword
                matched_keywords = self._get_matched_keywords(paper_dict, keywords)

                if matched_keywords:
                    # Store paper in database
                    paper = self.store_paper(db, paper_dict)

                    if paper:
                        # Check if user-paper relationship already exists
                        existing_relation = db.query(UserPaper).filter(
                            UserPaper.user_id == user.id,
                            UserPaper.paper_id == paper.id
                        ).first()

                        if not existing_relation:
                            # Create user-paper relationship
                            user_paper = UserPaper(
                                user_id=user.id,
                                paper_id=paper.id,
                                matched_keywords=json.dumps(matched_keywords),
                                notified=False,
                                created_at=datetime.utcnow()
                            )
                            db.add(user_paper)
                            matched_papers.append(paper)

            if matched_papers:
                user_matches[user.id] = matched_papers
                logger.info(f"Matched {len(matched_papers)} papers for user {user.id}")

        db.commit()
        return user_matches

    def _get_matched_keywords(self, paper_dict: Dict, user_keywords: List[str]) -> List[str]:
        """
        Check which user keywords match a paper

        Args:
            paper_dict: Paper dictionary
            user_keywords: List of user's keywords (lowercase)

        Returns:
            List of matched keywords
        """
        # Combine title and abstract for matching
        text = f"{paper_dict['title']} {paper_dict.get('abstract', '')}".lower()

        matched = []
        for keyword in user_keywords:
            if keyword in text:
                matched.append(keyword)

        return matched

    def get_latest_papers_for_user(
        self,
        db: Session,
        user_id: int,
        limit: int = 5,
        only_unnotified: bool = True
    ) -> List[Paper]:
        """
        Get latest papers for a user

        Args:
            db: Database session
            user_id: User ID
            limit: Maximum number of papers to return
            only_unnotified: Only return papers that haven't been notified

        Returns:
            List of Paper objects
        """
        query = db.query(Paper).join(UserPaper).filter(
            UserPaper.user_id == user_id
        )

        if only_unnotified:
            query = query.filter(UserPaper.notified == False)

        papers = query.order_by(Paper.discovered_at.desc()).limit(limit).all()

        return papers

    def mark_papers_as_notified(self, db: Session, user_id: int, paper_ids: List[int]):
        """
        Mark papers as notified for a user

        Args:
            db: Database session
            user_id: User ID
            paper_ids: List of paper IDs
        """
        db.query(UserPaper).filter(
            UserPaper.user_id == user_id,
            UserPaper.paper_id.in_(paper_ids)
        ).update({UserPaper.notified: True}, synchronize_session=False)

        db.commit()
        logger.info(f"Marked {len(paper_ids)} papers as notified for user {user_id}")

    def run_matching_cycle(self, db: Session, days_back: int = 1, use_scholar: bool = False, max_papers: int = 20):
        """
        Run a complete matching cycle: fetch papers and match to users

        Args:
            db: Database session
            days_back: How many days back to search
            use_scholar: Whether to use Google Scholar
            max_papers: Maximum papers to fetch
        """
        logger.info(f"Starting paper matching cycle (max {max_papers} papers)...")

        # Get all unique keywords from all users
        keywords = db.query(Keyword.keyword).distinct().all()
        keyword_list = [kw[0] for kw in keywords]

        if not keyword_list:
            logger.info("No keywords found. Skipping matching cycle.")
            return

        logger.info(f"Fetching papers for {len(keyword_list)} unique keywords")

        # Fetch papers with limit and duplicate checking
        papers = self.fetch_all_papers(db, keyword_list, days_back, use_scholar, max_total=max_papers)

        if not papers:
            logger.info("No papers found. Skipping matching.")
            return

        # Match papers to users
        user_matches = self.match_papers_to_users(db, papers)

        logger.info(f"Matching cycle complete. Matched papers for {len(user_matches)} users")


# Global instance
paper_matcher = PaperMatcherService()


def fetch_papers_for_user(db: Session, user_id: int, days_back: int = 7, max_papers: int = 20):
    """
    Fetch papers specifically for a user based on their keywords

    Args:
        db: Database session
        user_id: User ID
        days_back: How many days back to search
        max_papers: Target number of new papers for this user
    """
    from models import User, Keyword

    # Get user and their keywords
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        logger.error(f"User {user_id} not found")
        return

    keywords = db.query(Keyword).filter(Keyword.user_id == user_id).all()
    if not keywords:
        logger.info(f"User {user_id} has no keywords")
        return

    keyword_list = [kw.keyword for kw in keywords]
    logger.info(f"Fetching papers for user {user_id} with keywords: {keyword_list}")

    # Fetch papers matching user's keywords
    papers = paper_matcher.fetch_all_papers(db, keyword_list, days_back, use_scholar=False, max_total=max_papers)

    if not papers:
        logger.warning(f"No new papers found for user {user_id} with keywords {keyword_list}")
        return

    logger.info(f"Fetched {len(papers)} papers for user {user_id}")

    # Match and store papers for this user
    matched_count = 0
    for paper_dict in papers:
        # Check if paper matches user keywords
        matched_keywords = paper_matcher._get_matched_keywords(paper_dict, [k.lower() for k in keyword_list])

        if matched_keywords:
            # Store paper in database
            paper = paper_matcher.store_paper(db, paper_dict)

            if paper:
                # Check if user-paper relationship already exists
                from models import UserPaper
                existing_relation = db.query(UserPaper).filter(
                    UserPaper.user_id == user_id,
                    UserPaper.paper_id == paper.id
                ).first()

                if not existing_relation:
                    # Create user-paper relationship
                    import json
                    from datetime import datetime
                    user_paper = UserPaper(
                        user_id=user_id,
                        paper_id=paper.id,
                        matched_keywords=json.dumps(matched_keywords),
                        notified=False,
                        created_at=datetime.utcnow()
                    )
                    db.add(user_paper)
                    matched_count += 1

    db.commit()
    logger.info(f"Added {matched_count} new papers for user {user_id}")


def fetch_and_match_papers(db: Session, days_back: int = 1, use_scholar: bool = False, max_papers: int = 20):
    """Run paper fetching and matching cycle for all users"""
    paper_matcher.run_matching_cycle(db, days_back, use_scholar, max_papers)


def get_user_papers(db: Session, user_id: int, limit: int = 5, only_unnotified: bool = True) -> List[Paper]:
    """Get latest papers for a user"""
    return paper_matcher.get_latest_papers_for_user(db, user_id, limit, only_unnotified)


def mark_as_notified(db: Session, user_id: int, paper_ids: List[int]):
    """Mark papers as notified"""
    paper_matcher.mark_papers_as_notified(db, user_id, paper_ids)
