__all__ = [
    "Product",
    "Base",
    "create_product",
    "Response"
]
import json

from hashlib import sha256
from pathlib import Path
from os.path import exists

from .entites import Product, Base
from .response import Response
from ..errors import ProductError

def create_product(
    title: str,
    poster: str | Path,
    price: float,
    description: str,
    quantity: int = 0
):
    if any(
        [
            not isinstance(title, str),
            not isinstance(poster, (str, Path)),
            not isinstance(description, str),
            not isinstance(quantity, int),
            not isinstance(price, (float, int))
        ]
    ):
        raise ProductError(
            "Один из атрибутов не имеет правильный тип данных"
        )
    elif quantity < 0:
        raise ProductError("Невозможное количество товаров")
    
    elif price < 0:
        raise ProductError("Цена должна быть положительной")
    
    return Product(
        title = title,
        poster = str(poster),
        description = description,
        quantity = quantity,
        _price = float(price),
        sku = sha256(json.dumps(
            {
                'title': title,
                'poster': str(poster),
                'price': price,
                'description': description
            }
        ).encode()).hexdigest()[:16]
    )