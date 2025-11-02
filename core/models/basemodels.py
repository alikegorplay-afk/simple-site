from pydantic import BaseModel

class ProductQuantityRequest(BaseModel):
    product_id: int
    quantity: int