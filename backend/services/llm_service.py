"""
LLM Service
Handles interactions with LLM API for paper discussions
"""

import logging
from typing import Optional, List, Dict
from openai import OpenAI
from config.settings import settings

logger = logging.getLogger(__name__)


class LLMService:
    """Service for interacting with LLM API"""

    def __init__(self):
        """Initialize LLM client with configurable base URL and API key"""
        self.client = OpenAI(
            base_url=settings.llm_base_url,
            api_key=settings.llm_api_key
        )
        self.model_id = settings.llm_model_id
        logger.info(f"LLM Service initialized with model: {self.model_id}")

    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.7) -> str:
        """
        Send chat messages to LLM and get response

        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature (0-2)

        Returns:
            LLM response text
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model_id,
                messages=messages,
                temperature=temperature
            )
            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"LLM API error: {e}")
            raise

    def discuss_paper(
        self,
        paper_title: str,
        paper_abstract: str,
        paper_authors: Optional[str] = None,
        user_question: Optional[str] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """
        Discuss a paper with the LLM

        Args:
            paper_title: Title of the paper
            paper_abstract: Abstract of the paper
            paper_authors: Authors of the paper
            user_question: Optional specific question from user
            conversation_history: Optional list of previous messages

        Returns:
            LLM response about the paper
        """
        # Build paper context
        paper_context = f"Title: {paper_title}\n\n"
        if paper_authors:
            paper_context += f"Authors: {paper_authors}\n\n"
        paper_context += f"Abstract: {paper_abstract}"

        # Build system prompt
        system_prompt = """You are a helpful research assistant that helps users understand academic papers.
Your role is to:
- Explain complex concepts in simple terms
- Highlight key findings and contributions
- Discuss methodology and results
- Answer questions about the paper
- Provide context and related work when relevant

Be concise, clear, and accurate. If you're unsure about something, say so."""

        # Build messages list
        messages = [
            {"role": "system", "content": system_prompt}
        ]

        # Add conversation history if provided
        if conversation_history:
            # Add paper context as first user message if not in history
            if not any(paper_context in msg.get("content", "") for msg in conversation_history):
                messages.append({
                    "role": "user",
                    "content": f"Here's a research paper:\n\n{paper_context}"
                })
            # Add history
            messages.extend(conversation_history)

        # Build current user message
        if user_question:
            if conversation_history:
                # If we have history, just add the question
                user_message = user_question
            else:
                # First message, include paper context
                user_message = f"Here's a research paper:\n\n{paper_context}\n\nQuestion: {user_question}"
        else:
            user_message = f"Here's a research paper:\n\n{paper_context}\n\nPlease provide a brief summary of this paper, highlighting its main contributions and key findings."

        messages.append({"role": "user", "content": user_message})

        return self.chat(messages)

    def summarize_paper(
        self,
        paper_title: str,
        paper_abstract: str,
        paper_authors: Optional[str] = None
    ) -> str:
        """
        Generate a concise summary of a paper

        Args:
            paper_title: Title of the paper
            paper_abstract: Abstract of the paper
            paper_authors: Authors of the paper

        Returns:
            Brief summary of the paper
        """
        paper_context = f"Title: {paper_title}\n\n"
        if paper_authors:
            paper_context += f"Authors: {paper_authors}\n\n"
        paper_context += f"Abstract: {paper_abstract}"

        messages = [
            {
                "role": "system",
                "content": "You are a research assistant. Provide concise 2-3 sentence summaries of papers."
            },
            {
                "role": "user",
                "content": f"Summarize this paper in 2-3 sentences:\n\n{paper_context}"
            }
        ]

        return self.chat(messages, temperature=0.5)

    def explain_concept(self, concept: str, context: Optional[str] = None) -> str:
        """
        Explain a technical concept from a paper

        Args:
            concept: The concept to explain
            context: Optional context from the paper

        Returns:
            Explanation of the concept
        """
        user_message = f"Explain this concept in simple terms: {concept}"
        if context:
            user_message += f"\n\nContext from paper: {context}"

        messages = [
            {
                "role": "system",
                "content": "You are a helpful teacher explaining technical concepts to students. Use simple language and examples."
            },
            {
                "role": "user",
                "content": user_message
            }
        ]

        return self.chat(messages)

    def compare_papers(
        self,
        papers: List[Dict[str, str]]
    ) -> str:
        """
        Compare multiple papers

        Args:
            papers: List of paper dicts with 'title', 'abstract', 'authors'

        Returns:
            Comparison of the papers
        """
        papers_text = ""
        for i, paper in enumerate(papers, 1):
            papers_text += f"\n\nPaper {i}:\n"
            papers_text += f"Title: {paper['title']}\n"
            if paper.get('authors'):
                papers_text += f"Authors: {paper['authors']}\n"
            papers_text += f"Abstract: {paper['abstract']}\n"

        messages = [
            {
                "role": "system",
                "content": "You are a research assistant helping compare academic papers. Highlight similarities, differences, and relative strengths."
            },
            {
                "role": "user",
                "content": f"Compare these papers:{papers_text}\n\nProvide a comparison highlighting their main differences and similarities."
            }
        ]

        return self.chat(messages)

    def suggest_related_keywords(
        self,
        paper_title: str,
        paper_abstract: str
    ) -> List[str]:
        """
        Suggest related keywords based on a paper

        Args:
            paper_title: Title of the paper
            paper_abstract: Abstract of the paper

        Returns:
            List of suggested keywords
        """
        messages = [
            {
                "role": "system",
                "content": "You are a research assistant. Extract 5-10 relevant keywords or key phrases from papers. Return only the keywords, one per line."
            },
            {
                "role": "user",
                "content": f"Extract relevant keywords from this paper:\n\nTitle: {paper_title}\n\nAbstract: {paper_abstract}"
            }
        ]

        response = self.chat(messages, temperature=0.3)
        # Parse keywords from response
        keywords = [kw.strip().strip('-•*').strip() for kw in response.split('\n') if kw.strip()]
        return keywords[:10]  # Limit to 10 keywords


# Global LLM service instance
llm_service = LLMService()


# Convenience functions
def discuss_paper(
    paper_title: str,
    paper_abstract: str,
    paper_authors: Optional[str] = None,
    user_question: Optional[str] = None,
    conversation_history: Optional[List[Dict[str, str]]] = None
) -> str:
    """Discuss a paper with LLM"""
    return llm_service.discuss_paper(paper_title, paper_abstract, paper_authors, user_question, conversation_history)


def summarize_paper(
    paper_title: str,
    paper_abstract: str,
    paper_authors: Optional[str] = None
) -> str:
    """Summarize a paper"""
    return llm_service.summarize_paper(paper_title, paper_abstract, paper_authors)


def explain_concept(concept: str, context: Optional[str] = None) -> str:
    """Explain a concept"""
    return llm_service.explain_concept(concept, context)


def compare_papers(papers: List[Dict[str, str]]) -> str:
    """Compare multiple papers"""
    return llm_service.compare_papers(papers)


def suggest_keywords(paper_title: str, paper_abstract: str) -> List[str]:
    """Suggest keywords from a paper"""
    return llm_service.suggest_related_keywords(paper_title, paper_abstract)
