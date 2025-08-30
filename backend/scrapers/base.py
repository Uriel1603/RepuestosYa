from __future__ import annotations
from abc import ABC, abstractmethod
from ..models import SessionLocal, Merchant, Offer, Product
from sqlalchemy import select

class BaseScraper(ABC):
    merchant_name: str = ""

    def __init__(self, session: SessionLocal):
        self.session = session
        m = self.session.execute(select(Merchant).where(Merchant.nombre == self.merchant_name)).scalar_one_or_none()
        if m is None:
            m = Merchant(nombre=self.merchant_name, tiene_tienda_online=True)
            self.session.add(m); self.session.commit()
        self.merchant = m

    @abstractmethod
    def search_product_offers(self, product: Product) -> list[Offer]:
        ...

