from decimal import Decimal
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models import Product
from app.schemas import ProductCreate, ProductUpdate

def get_product_by_id(db: Session, product_id: int) -> Optional[Product]:
    return db.get(Product, product_id)

def get_products(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    category: Optional[str] = None,
    is_active: Optional[bool] = None,
    min_price: Optional[Decimal] = None,
    max_price: Optional[Decimal] = None,
) -> tuple[int, list[Product]]:
    query = select(Product)
    count_query = select(func.count()).select_from(Product)

    if category is not None:
        query = query.where(Product.category == category)
        count_query = count_query.where(Product.category == category)
    if is_active is not None:
        query = query.where(Product.is_active == is_active)
        count_query = count_query.where(Product.is_active == is_active)
    if min_price is not None:
        query = query.where(Product.price >= min_price)
        count_query = count_query.where(Product.price >= min_price)
    if max_price is not None:
        query = query.where(Product.price <= max_price)
        count_query = count_query.where(Product.price <= max_price)

    total = db.scalar(count_query) or 0
    query = query.order_by(Product.created_at.desc()).offset(skip).limit(limit)
    items = list(db.scalars(query).all())
    return total, items

def create_product(db: Session, product_in: ProductCreate) -> Product:
    db_product = Product(**product_in.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def replace_product(db: Session, db_product: Product, product_in: ProductCreate) -> Product:
    for key, value in product_in.model_dump().items():
        setattr(db_product, key, value)
    db.commit()
    db.refresh(db_product)
    return db_product

def update_product(db: Session, db_product: Product, product_in: ProductUpdate) -> Product:
    update_data = product_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_product, key, value)
    db.commit()
    db.refresh(db_product)
    return db_product

def soft_delete_product(db: Session, db_product: Product) -> None:
    db_product.is_active = False
    db.commit()

def adjust_product_stock(db: Session, db_product: Product, change: int) -> Product:
    db_product.quantity += change
    db.commit()
    db.refresh(db_product)
    return db_product
