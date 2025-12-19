from abc import ABC, abstractmethod
from typing import AsyncGenerator


class BaseLLMProvider(ABC):

    @abstractmethod
    async def completion(self, **kwargs) -> dict:
        """Non-streaming completion call."""
        pass

    @abstractmethod
    async def stream(self, **kwargs) -> AsyncGenerator[str, None]:
        """Streaming completion call, yields text chunks."""
        pass
