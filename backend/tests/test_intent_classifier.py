"""
Unit tests for intent classifier.
"""
import pytest
from app.core.intent_classifier import classify_intent, classify_doc_source


class TestIntentClassifier:
    """Tests for keyword-based intent classification."""

    @pytest.mark.asyncio
    async def test_websearch_intent(self):
        """Should classify websearch queries correctly."""
        queries = [
            "what's happening today in technology",
            "latest news about AI",
            "current stock price of Apple",
        ]
        for query in queries:
            result = await classify_intent(query)
            assert result == "use_websearch", f"Failed for: {query}"

    @pytest.mark.asyncio
    async def test_company_context_intent(self):
        """Should classify company context queries correctly."""
        queries = [
            "tell me about our company policy",
            "what does company do",
            "internal process for deployment",
            "our team structure",
        ]
        for query in queries:
            result = await classify_intent(query)
            assert result == "use_context", f"Failed for: {query}"

    @pytest.mark.asyncio
    async def test_memory_intent(self):
        """Should classify memory-related queries correctly."""
        queries = [
            "my name is John",
            "I told you earlier about my project",
            "remember when we discussed this",
            "What is my name?",  # recall pattern
            "Do you remember my email?",  # recall pattern
        ]
        for query in queries:
            result = await classify_intent(query)
            assert result == "use_memory", f"Failed for: {query}"

    @pytest.mark.asyncio
    async def test_thinking_intent(self):
        """Should classify deep thinking queries correctly."""
        queries = [
            "analyze this problem for me",
            "compare these two approaches",
            "think through the pros and cons",
        ]
        for query in queries:
            result = await classify_intent(query)
            assert result == "use_deep_thinking", f"Failed for: {query}"

    @pytest.mark.asyncio
    async def test_direct_intent_for_simple_queries(self):
        """Should classify simple queries as direct."""
        queries = [
            "hello",
            "hi there",
            "thanks",
            "explain quantum computing",
        ]
        for query in queries:
            result = await classify_intent(query)
            assert result == "direct_answer", f"Failed for: {query}"


class TestDocSourceClassifier:
    """Tests for document source classification."""

    def test_user_doc_queries(self):
        """Should identify when user wants their uploaded document."""
        queries = [
            "summarize this document",
            "what does the file say about X",
            "explain my uploaded document",
            "in the document I attached",
        ]
        for query in queries:
            result = classify_doc_source(query)
            assert result == "user_docs", f"Failed for: {query}"

    def test_company_doc_queries(self):
        """Should identify when user wants company docs."""
        queries = [
            "what is the company policy on vacation",
            "tell me about our internal processes",
            "what does company do",
            "show me the knowledge base",
        ]
        for query in queries:
            result = classify_doc_source(query)
            assert result == "company_docs", f"Failed for: {query}"

    def test_no_doc_queries(self):
        """Should identify when no documents are needed."""
        queries = [
            "hello",
            "what is 2+2",
            "explain quantum computing",
        ]
        for query in queries:
            result = classify_doc_source(query)
            assert result == "none", f"Failed for: {query}"