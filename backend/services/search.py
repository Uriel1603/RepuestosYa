from __future__ import annotations
from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import selectinload, joinedload
from ..models import SessionLocal, Product, Offer

def search_products(q: str = "", min_price: Optional[float] = None, max_price: Optional[float] = None,
                    categoria: Optional[str] = None, veh: Optional[str] = None, brand: Optional[str] = None):
    s = SessionLocal()
    try:
        products = s.scalars(select(Product).options(selectinload(Product.offers))).all()

        if q:
            ql = q.lower()
            products = [p for p in products if ql in (p.titulo or "").lower()
                        or ql in (p.sku or "").lower()
                        or ql in (p.categoria or "").lower()
                        or ql in (p.marca or "").lower()]

        if categoria:
            products = [p for p in products if (p.categoria or "").lower() == categoria.lower()]

        if brand:
            products = [p for p in products if (p.marca or "").lower() == brand.lower()]

        if veh:
            vl = veh.lower()
            def match_veh(p: Product):
                vs = (p.vehiculos or [])
                return any(vl in (str(v) or "").lower() for v in vs)
            products = [p for p in products if match_veh(p)]

        def min_total(p: Product):
            if not p.offers: return None
            return min([(o.precio or 1e18) + (o.costo_envio or 0) for o in p.offers])

        if min_price is not None:
            products = [p for p in products if (min_total(p) or 0) >= min_price]
        if max_price is not None:
            products = [p for p in products if (min_total(p) or 1e18) <= max_price]

        return products
    finally:
        s.close()

def offers_for_product(product_id: int):
    s = SessionLocal()
    try:
        p = s.get(Product, product_id)
        offers = s.scalars(select(Offer).options(joinedload(Offer.merchant)).where(Offer.product_id == product_id)).all()
        return p, offers
    finally:
        s.close()
