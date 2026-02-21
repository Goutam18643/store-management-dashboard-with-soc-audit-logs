"""Products API - linked to SQL and audit (SOC)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Product
from app.schemas import ProductCreate, ProductResponse
from app.soc import log_audit

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("", response_model=list[ProductResponse])
async def list_products(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).order_by(Product.name))
    return result.scalars().all()


@router.post("", response_model=ProductResponse)
async def create_product(p: ProductCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(Product).where(Product.sku == p.sku))
    if existing.scalar_one_or_none():
        raise HTTPException(400, "SKU already exists")
    product = Product(name=p.name, sku=p.sku, price=p.price, quantity=p.quantity, category=p.category)
    db.add(product)
    await db.flush()
    await log_audit(db, "create", "product", resource_id=str(product.id), details=p.model_dump_json())
    return product


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(404, "Product not found")
    return product


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(product_id: int, p: ProductCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(404, "Product not found")
    product.name = p.name
    product.sku = p.sku
    product.price = p.price
    product.quantity = p.quantity
    product.category = p.category
    await log_audit(db, "update", "product", resource_id=str(product_id), details=p.model_dump_json())
    return product


@router.delete("/{product_id}")
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(404, "Product not found")
    await db.delete(product)
    await log_audit(db, "delete", "product", resource_id=str(product_id), severity="warning")
    return {"ok": True}
