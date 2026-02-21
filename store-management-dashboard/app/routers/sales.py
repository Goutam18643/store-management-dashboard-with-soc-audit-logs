"""Sales API - SQL and audit."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Product, Sale
from app.schemas import SaleCreate, SaleResponse
from app.soc import log_audit

router = APIRouter(prefix="/api/sales", tags=["sales"])


@router.get("", response_model=list[SaleResponse])
async def list_sales(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Sale).order_by(Sale.sold_at.desc()).limit(200))
    return result.scalars().all()


@router.post("", response_model=SaleResponse)
async def create_sale(s: SaleCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).where(Product.id == s.product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(404, "Product not found")
    if product.quantity < s.quantity:
        raise HTTPException(400, "Insufficient stock")
    total = product.price * s.quantity
    product.quantity -= s.quantity
    sale = Sale(product_id=s.product_id, quantity=s.quantity, total=total)
    db.add(sale)
    await db.flush()
    await log_audit(db, "create", "sale", resource_id=str(sale.id), details=f"total={total}")
    return sale
