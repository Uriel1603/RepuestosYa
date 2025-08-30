from __future__ import annotations
from datetime import datetime
from sqlalchemy import select, delete
from ..models import SessionLocal, Product, Offer
from ..scrapers.mock_store1 import MockStore1
from ..scrapers.mock_store2 import MockStore2

SCRAPERS = [MockStore1, MockStore2]

def refresh_offers_for_product(product_id: int) -> int:
    s = SessionLocal()
    try:
        p = s.get(Product, product_id)
        if not p: return 0
        s.execute(delete(Offer).where(Offer.product_id == product_id))
        s.commit()
        count = 0
        for Scraper in SCRAPERS:
            sc = Scraper(s)
            for o in sc.search_product_offers(p):
                o.product_id = product_id
                o.actualizado_en = datetime.utcnow()
                s.add(o); count += 1
        s.commit()
        return count
    finally:
        s.close()

def refresh_all_products(limit: int | None = None) -> int:
    s = SessionLocal()
    try:
        ids = [p.id for p in s.scalars(select(Product)).all()]
    finally:
        s.close()
    if limit: ids = ids[:limit]
    total = 0
    for pid in ids:
        total += refresh_offers_for_product(pid)
    return total
