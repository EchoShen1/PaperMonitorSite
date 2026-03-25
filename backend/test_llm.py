"""
Test script for LLM service
"""

from services.llm_service import (
    discuss_paper,
    summarize_paper,
    explain_concept,
    suggest_keywords
)


def test_paper_discussion():
    """Test paper discussion functionality"""
    print("=" * 60)
    print("Testing Paper Discussion")
    print("=" * 60)

    paper_title = "Attention Is All You Need"
    paper_abstract = """
    The dominant sequence transduction models are based on complex recurrent or
    convolutional neural networks that include an encoder and a decoder. The best
    performing models also connect the encoder and decoder through an attention
    mechanism. We propose a new simple network architecture, the Transformer,
    based solely on attention mechanisms, dispensing with recurrence and convolutions
    entirely. Experiments on two machine translation tasks show these models to be
    superior in quality while being more parallelizable and requiring significantly
    less time to train.
    """
    paper_authors = "Vaswani et al."

    print("\n1. General Discussion:")
    print("-" * 60)
    response = discuss_paper(paper_title, paper_abstract, paper_authors)
    print(response)

    print("\n\n2. Specific Question:")
    print("-" * 60)
    response = discuss_paper(
        paper_title,
        paper_abstract,
        paper_authors,
        user_question="What is the main advantage of the Transformer architecture?"
    )
    print(response)


def test_paper_summary():
    """Test paper summarization"""
    print("\n\n" + "=" * 60)
    print("Testing Paper Summary")
    print("=" * 60)

    paper_title = "BERT: Pre-training of Deep Bidirectional Transformers"
    paper_abstract = """
    We introduce a new language representation model called BERT, which stands for
    Bidirectional Encoder Representations from Transformers. Unlike recent language
    representation models, BERT is designed to pre-train deep bidirectional
    representations from unlabeled text by jointly conditioning on both left and
    right context in all layers. As a result, the pre-trained BERT model can be
    fine-tuned with just one additional output layer to create state-of-the-art
    models for a wide range of tasks.
    """

    summary = summarize_paper(paper_title, paper_abstract)
    print(summary)


def test_concept_explanation():
    """Test concept explanation"""
    print("\n\n" + "=" * 60)
    print("Testing Concept Explanation")
    print("=" * 60)

    concept = "self-attention mechanism"
    context = "Used in Transformer models to weigh the importance of different words in a sequence"

    explanation = explain_concept(concept, context)
    print(explanation)


def test_keyword_suggestion():
    """Test keyword suggestion"""
    print("\n\n" + "=" * 60)
    print("Testing Keyword Suggestion")
    print("=" * 60)

    paper_title = "GPT-4 Technical Report"
    paper_abstract = """
    We report the development of GPT-4, a large-scale, multimodal model which can
    accept image and text inputs and produce text outputs. While less capable than
    humans in many real-world scenarios, GPT-4 exhibits human-level performance on
    various professional and academic benchmarks.
    """

    keywords = suggest_keywords(paper_title, paper_abstract)
    print("Suggested keywords:")
    for kw in keywords:
        print(f"  • {kw}")


if __name__ == "__main__":
    print("\n🤖 LLM Service Test Suite\n")

    try:
        test_paper_discussion()
        test_paper_summary()
        test_concept_explanation()
        test_keyword_suggestion()

        print("\n\n" + "=" * 60)
        print("✅ All tests completed successfully!")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure you have:")
        print("1. Created a .env file with LLM_BASE_URL, LLM_API_KEY, LLM_MODEL_ID")
        print("2. Valid API credentials")
