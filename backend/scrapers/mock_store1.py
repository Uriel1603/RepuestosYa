from __future__ import annotations
import os, json, random
from ..models import Offer, Product
from .base import BaseScraper

class MockStore1(BaseScraper):
    merchant_name = "Casa de Repuestos San Martín"
    def search_product_offers(self, product: Product):
        data = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "mock_offers_store1.json")
        prices = json.load(open(data, encoding="utf-8"))
        base = prices.get(product.sku or "", None)
        if base is None: return []
        return [Offer(merchant_id=self.merchant.id, precio=float(base),
                      costo_envio=6500.0 if base<120000 else 0.0, stock=random.randint(3,40),
                      url_producto=f"https://example.com/sanmartin/{product.id}", estado="ok")]
