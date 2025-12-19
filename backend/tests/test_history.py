"""
Unit tests for history and memory utilities.
"""
import pytest
from app.core.memory import should_write_memory
from app.core.history_to_prompt import convert_history_to_messages


class TestMemoryTriggers:
    """Tests for memory write triggers."""

    @pytest.mark.asyncio
    async def test_triggers_on_name(self):
        """Should trigger on 'my name is' pattern."""
        result = await should_write_memory("my name is Alice", "Hello Alice!")
        assert result is True

    @pytest.mark.asyncio
    async def test_triggers_on_preference(self):
        """Should trigger on 'I prefer' pattern."""
        result = await should_write_memory("i prefer dark mode", "Noted!")
        assert result is True

    @pytest.mark.asyncio
    async def test_triggers_on_like(self):
        """Should trigger on 'I like' pattern."""
        result = await should_write_memory("i like Python", "Python is great!")
        assert result is True

    @pytest.mark.asyncio
    async def test_triggers_on_work(self):
        """Should trigger on 'I work on' pattern."""
        result = await should_write_memory("i work on AI projects", "Cool!")
        assert result is True

    @pytest.mark.asyncio
    async def test_no_trigger_on_regular_message(self):
        """Should not trigger on regular messages."""
        result = await should_write_memory("What is the weather?", "It's sunny.")
        assert result is False


class TestHistoryToPrompt:
    """Tests for history conversion to LLM messages."""

    def test_converts_user_messages(self):
        """Should convert user messages correctly."""
        history = ["user:Hello", "assistant:Hi there!"]
        system_prompt = "You are helpful."
        
        messages = convert_history_to_messages(history, system_prompt)
        
        assert messages[0]["role"] == "system"
        assert messages[0]["content"] == system_prompt
        assert messages[1]["role"] == "user"
        assert messages[1]["content"] == "Hello"
        assert messages[2]["role"] == "assistant"
        assert messages[2]["content"] == "Hi there!"

    def test_handles_empty_history(self):
        """Should handle empty history."""
        history = []
        system_prompt = "You are helpful."
        
        messages = convert_history_to_messages(history, system_prompt)
        
        assert len(messages) == 1
        assert messages[0]["role"] == "system"

    def test_handles_content_with_colons(self):
        """Should handle message content containing colons."""
        history = ["user:What is this: a test?", "assistant:Yes: it's a test."]
        system_prompt = "System"
        
        messages = convert_history_to_messages(history, system_prompt)
        
        assert messages[1]["content"] == "What is this: a test?"
        assert messages[2]["content"] == "Yes: it's a test."
