from dataclasses import dataclass
from typing import List

from .entites import Product


@dataclass
class Response:
    products: List[Product]
    total_page: int
    has_next: bool