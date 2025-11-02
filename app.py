import os

from dataclasses import asdict

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from core import DataBaseEngine
from core.models.basemodels import ProductQuantityRequest
from config import config

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, "var/templates")
STATIC_DIR = os.path.join(BASE_DIR, "var/static")

db = DataBaseEngine("sqlite:///var/database/db.db")
templates = Jinja2Templates(directory="var/templates")
app = FastAPI()
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
API_BASE_PATH = config.api_path

class BaseAPI:
    @app.get(API_BASE_PATH + "version")
    def version():
        return {
            "version": config.version
        }
        
    @app.get(API_BASE_PATH + "products/find_by_title/{query}")
    def find_by_title(query: str, page: int = 1, per_page = 10):
        try:
            return {
                "ok": True,
                "response": asdict(db.find_product(query, page, per_page))
            }
        except Exception as e:
            return {
                "ok": False,
                "error": str(e)
            }
        
    @app.post(API_BASE_PATH + "products/add")
    def add_product(  
        title: str,
        poster: str,
        price: float,
        description: str,
        quantity: int = 0
    ):
        try:
            db.add_product(title, poster, price, description, quantity)
            return {
                'ok': True
            }
        except Exception as e:
            return {
                'ok': False,
                'error': str(e)
            }
    
    @app.post(API_BASE_PATH + "products/product_quantity")
    def product_quantity(request: ProductQuantityRequest):
        try:
            db.increase_product_quantity(
                product_id = request.product_id,
                quantity = request.quantity
            )
            return {'ok': True}
        except Exception as e:
            return {
                'ok': False,
                'error': str(e)
            }
            
    @app.get(API_BASE_PATH + "product/{product_id}")
    def get_product(product_id: int):
        try:
            result = db.get_product(product_id)
            return {
                'ok': True,
                'response': result.asdict() if result else None
            }
        except Exception as e:
            return {
                'ok': False,
                'error': str(e)
            }

@app.exception_handler(404)
async def custom_404_handler(request: Request, exc: Exception):
    accept = request.headers.get("accept", "")
    
    if "text/html" in accept:
        return templates.TemplateResponse(
            "404.html",
            {"request": request},
            status_code=404
        )
    else:
        return JSONResponse(
            status_code=404,
            content={
                "ok": False,
                "error": "Not Found",
                "detail": "The requested resource was not found",
                "path": request.url.path
            }
        )
  
@app.get("/", response_class=HTMLResponse)
async def main_page(request: Request):
    return templates.TemplateResponse(
        "index.html", 
        {"request": request, "title": "Мини-магазин"}
    )
    
@app.get("/catalog", response_class=HTMLResponse)
async def catalog_page(request: Request, page: int = 1):
    products_response = db.get_all_products(page, per_page=12)
    return templates.TemplateResponse(
        "catalog.html", 
        {
            "request": request,
            "products": [x.asdict() for x in products_response.products],
            "current_page": page,
            "has_next": products_response.has_next
        }
    )
    
@app.get("/product/{id}", response_class=HTMLResponse)
async def catalog_page(request: Request, id: int, page: int = 1):
    product = db.get_product(id)
    if product:
        return templates.TemplateResponse(
            "product.html", 
            {
                "request": request,
                'product': product.asdict()
            }
        )
    else:
        return templates.TemplateResponse(
            "404.html", 
            {
                "request": request
            },
            status_code=404
        )