from dataclasses import dataclass
from typing import Optional, List
from abc import ABC, abstractmethod


@dataclass
class Post:
    source: str
    source_url: Optional[str]
    title: str
    content: str


class BaseScraper(ABC):
    name: str

    @abstractmethod
    def fetch(self) -> List[Post]:
        pass
