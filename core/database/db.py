from pathlib import Path
from typing import NoReturn, Any

from loguru import logger
from sqlalchemy.orm import sessionmaker
from sqlalchemy import (
    create_engine, 
    select,
    func
)

from ..models import Base, Product, Response, create_product
from ..errors import ProductError

class DataBaseEngine:
    def __init__(
        self,
        url: str,
        **kwargs: Any
    ):
        self.engine = create_engine(url, **kwargs)
        self.Session = sessionmaker(self.engine)
        Base.metadata.create_all(self.engine)
    
    def find_product(self, query: str, page: int = 1, per_page: int = 10) -> Response:
        """Ищет продукты по названию

        Args:
            query (str): название продукта
            page (int): Страница продуктов
            per_page (int): Количество продуктов на странице

        Returns:
            List[Product]: Обьекты Product
            
        Raises:
            ValueError: Если количество продуктов больше 30 или меньше 1 или количество страниц отрицательно
        """
        if not (0 < per_page <= 30):
            raise ValueError("Количество обьектов на странице недопустимое")
        elif 0 > page:
            raise ValueError("Количество страниц никак не можеты быть меньше нуля")
        logger.info("Поиск продуктов по параметрам (query={}, page={}, per_page{})".format(
            query, page, per_page
        ))
        offset = (page - 1) * per_page
        prod_count_stmt = select(func.count(Product.id)).where(Product.title.ilike(f"%{query}%"))
        prod_find_stmt = select(Product).where(Product.title.ilike(f"%:query%").params(query=query)).offset(offset).limit(per_page)
        
        with self.Session() as session:
            try:
                total_page = session.scalar(prod_count_stmt)
                response = Response(
                    products = list(session.scalars(prod_find_stmt).all()),
                    total_page = total_page,
                    has_next = (page * per_page) < total_page
                )
                logger.success(f"Найдено {len(response.products)} продуктов, полное количество страниц {response.total_page}.")
                return response
            except Exception as e:
                logger.error(f"Неизвестная ошибка во время поиска: {e}")
                return Response([], 0, False)
    
    def increase_product_quantity(self, product_id: int | Product | str, quantity: int) -> None:
        """Увеличивает количество товара на указанное значение.
        
        Args:
            product_id: ID товара
            quantity: Количество для добавления (может быть отрицательным для уменьшения)
        """
        try:
            id = self.get_id(product_id)
        except AttributeError as e:
            logger.error(f"Отсутсвует атрибут id")
            raise e
        
        except TypeError as e:
            logger.error("это неподдерживаемый тип данных")
            raise e
        
        if not isinstance(quantity, int):
            logger.error(f"Неподдерживаемый тип данных для quantity: {type(quantity).__name__}")
            raise TypeError(f"Неподдерживаемый тип данных для quantity: {type(quantity).__name__}")
        
        logger.info(f"Увеличить количество продуктов {id}, на {quantity}")
        with self.Session() as session:
            try:
                product = session.get(Product, id)
                if product:
                    if (product.quantity + quantity) < 0:
                        logger.error(f"Невозможно удалить {quantity} товаров из БД так-как при удалении количество продуктов становится отрицательным")
                        raise ProductError(f"Невозможно удалить {quantity} товаров из БД так-как при удалении количество продуктов становится отрицательным")
                        
                    product.quantity += quantity
                    session.commit()
                    logger.success(f"Успешно добавлено {quantity} продуктов на склад для id: {id}")
                else:
                    logger.warning("Ни один продукт не обнаружен")
                    raise ProductError(f"Не найден ни одни продукт с id: {id}")
                
            except Exception as e:
                logger.error(f"Неизвестаня ошибка: {e}")
                raise e

    def add_product(self,     
        title: str,
        poster: str | Path,
        price: float,
        description: str,
        quantity: int = 0
    ) -> NoReturn:
        """Добавляет продукты

        Args:
            title (str): название
            poster (str | Path): путь к постеру (локально)
            price (float): цена
            description (str): описание
            quantity (int, optional): Количество продуктов. Defaults to 0.
        Raises:
            ProductError: Если введён неккоректный тип данных или продукт с такими обьектами уже существует
            FileNotFoundError: Если путь к постеру не существует
        """
        product = create_product(title = title, poster = poster, price = price, description = description, quantity = quantity)
        with self.Session() as session:
            try:
                if session.scalar(select(Product).where(Product.sku == product.sku)):
                    logger.warning(f"Продукт: {product.title} уже находится в БД")
                    raise ProductError(f"Продукт: {product.title} уже находится в БД")
                    
                session.add(product)
                session.commit()
                logger.success(f"Добавлен новый продукт: {product.id}")
            except Exception as e:
                logger.error(f"Неизвестная ошибка: {e}")
                raise e
    
    def add_products_bulk(self, products_data: list[dict]) -> None:
        """Добавление нескольких продуктов за одну транзакцию"""
        with self.Session() as session:
            products = [create_product(**data) for data in products_data]
            session.add_all(products)
            session.commit()  
                
    def get_product(self, product_id: int | Product | str) -> Product | None:
        """Получает продукт по ID
        Raises:
            AttributeError: Если в типе данных Product отсутсвует атрибут id
            TypeError: Если это неподдерживаемый тип данных
        """
        id = self.get_id(product_id)
        with self.Session() as session:
            return session.get(Product, id)

    def delete_product(self, product_id: int | Product | str) -> bool:
        """Удаляет продукт, возвращает успех операции
        Raises:
            AttributeError: Если в типе данных Product отсутсвует атрибут id
            TypeError: Если это неподдерживаемый тип данных
        """
        id = self.get_id(product_id)
        with self.Session() as session:
            product = session.get(Product, id)
            if product:
                session.delete(product)
                session.commit()
                logger.success(f"Успешно удалён id: {id}")
                return True
            logger.warning(f"Не найден продукт с id: {id}")
            return False
        
    @staticmethod
    def get_id(product_id: int | Product | str) -> int:
        if isinstance(product_id, int):
            id = product_id
        elif isinstance(product_id, str) and product_id.isdigit():
            id = int(product_id)
        elif isinstance(product_id, Product):
            if not product_id.id:
                raise AttributeError("Отсутствует важный атрибут ID")
            id = product_id.id
        else:
            raise TypeError(f"Неподдерживаемый тип данных: {type(product_id).__name__}")
        return id
    
    def get_all_products(self, page: int = 1, per_page: int = 10) -> Response:
        """Возращает все продукты

        Args:
            page (int): Страница продуктов
            per_page (int): Количество продуктов на странице

        Returns:
            List[Product]: Обьекты Product
            
        Raises:
            ValueError: Если количество продуктов больше 30 или меньше 1 или количество страниц отрицательно
        """
        if not (0 < per_page <= 30):
            raise ValueError("Количество обьектов на странице недопустимое")
        elif 0 > page:
            raise ValueError("Количество страниц никак не можеты быть меньше нуля")
        logger.info("Поиск продуктов по параметрам (page={}, per_page{})".format(
            page, per_page
        ))
        offset = (page - 1) * per_page
        prod_count_stmt = select(func.count(Product.id))
        prod_find_stmt = select(Product).offset(offset).limit(per_page)
        
        with self.Session() as session:
            try:
                total_page = session.scalar(prod_count_stmt)
                response = Response(
                    products = list(session.scalars(prod_find_stmt).all()),
                    total_page = total_page,
                    has_next = (page * per_page) < total_page
                )
                logger.success(f"Найдено {len(response.products)} продуктов, полное количество страниц {response.total_page}.")
                return response
            except Exception as e:
                logger.error(f"Неизвестная ошибка во время поиска: {e}")
                return Response([], 0, False)