from dataclasses import dataclass, asdict
from hashlib import sha256

from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Float, Integer

class Base(DeclarativeBase):
    ...

@dataclass
class Product(Base):
    """
    Модель товара для интернет-магазина.
    
    Attributes:
        id: Уникальный идентификатор товара
        title: Название товара (до 255 символов)
        poster: Ссылка на изображение товара (до 255 символов)
        price: Цена товара, округленная до десятых
        description: Описание товара (до 1024 символов)
        quantity: Количество товара на складе
        sku: Уникальный ID на основе всех атрибутов
    """
    __tablename__ = 'products'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255), index=True)
    poster: Mapped[str] = mapped_column(String(255))
    _price: Mapped[float] = mapped_column(Float())
    description: Mapped[str] = mapped_column(String(1024))
    
    quantity: Mapped[int] = mapped_column(Integer, default=0)
    sku: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    
    @property
    def price(self) -> float:
        return round(self._price, 1)

    @price.setter
    def price(self, value: float):
        if isinstance(value, (int, float)):
            self._price = round(float(value), 1)
        else:
            raise TypeError("Неподдерживаемый тип данных")
        
    @property
    def is_aviable(self):
        return self.quantity > 0
    
    def __hash__(self):
        return self.sku
    
    def asdict(self):
        return {
            'id': self.id,
            'title': self.title,
            'poster': self.poster,
            'price': self.price,
            'description': self.description,
            'quantity': self.quantity,
            'sku': self.sku
        }
        