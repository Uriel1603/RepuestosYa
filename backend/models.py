from __future__ import annotations
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Boolean, JSON, Index
from sqlalchemy.orm import declarative_base, relationship, sessionmaker, scoped_session
import os, json

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database", "repuestosya.db")
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False, future=True)
SessionLocal = scoped_session(sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False))

Base = declarative_base()

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    titulo = Column(String, nullable=False)
    marca = Column(String, nullable=True)
    sku = Column(String, nullable=True, index=True)
    mpn = Column(String, nullable=True)
    categoria = Column(String, nullable=True, index=True)
    vehiculos = Column(JSON, nullable=True)  # lista de strings
    img_url = Column(String, nullable=True)
    offers = relationship("Offer", back_populates="product", cascade="all, delete-orphan")

class Merchant(Base):
    __tablename__ = "merchants"
    id = Column(Integer, primary_key=True)
    nombre = Column(String, unique=True, nullable=False)
    url_base = Column(String, nullable=True)
    ciudad = Column(String, nullable=True)
    provincia = Column(String, nullable=True)
    tiene_tienda_online = Column(Boolean, default=True)
    offers = relationship("Offer", back_populates="merchant", cascade="all, delete-orphan")

class Offer(Base):
    __tablename__ = "offers"
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id"), index=True, nullable=False)
    merchant_id = Column(Integer, ForeignKey("merchants.id"), index=True, nullable=False)
    precio = Column(Float, nullable=False)
    moneda = Column(String, default="ARS")
    costo_envio = Column(Float, nullable=True)
    stock = Column(Integer, nullable=True)
    url_producto = Column(String, nullable=True)
    actualizado_en = Column(DateTime, default=datetime.utcnow)
    estado = Column(String, default="ok")
    product = relationship("Product", back_populates="offers")
    merchant = relationship("Merchant", back_populates="offers")

Index("ix_offer_unique", Offer.product_id, Offer.merchant_id, unique=False)

def init_db_and_seed():
    Base.metadata.create_all(engine)
    from sqlalchemy import select
    s = SessionLocal()
    try:
        has_prod = s.execute(select(Product).limit(1)).first()
        has_merch = s.execute(select(Merchant).limit(1)).first()
        data_dir = os.path.join(os.path.dirname(__file__), "data")
        if not has_prod:
            with open(os.path.join(data_dir, "seed_products.json"), encoding="utf-8") as f:
                for p in json.load(f):
                    s.add(Product(**p))
            s.commit()
        if not has_merch:
            with open(os.path.join(data_dir, "merchants.json"), encoding="utf-8") as f:
                for m in json.load(f):
                    s.add(Merchant(**m))
            s.commit()
    finally:
        s.close()
