from flask import Blueprint, render_template, request
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from backend.models import SessionLocal, Product, Merchant
from backend.services.search import search_products, offers_for_product
from backend.services.offers import refresh_offers_for_product

bp = Blueprint("pages", __name__)

@bp.route("/")
def home():
    s = SessionLocal()
    try:
        prods = s.scalars(select(Product).options(selectinload(Product.offers)).limit(12)).all()
    finally:
        s.close()
    return render_template("home.html", productos=prods)

@bp.route("/buscar")
def buscar():
    q     = request.args.get("q", "").strip()
    min_p = request.args.get("min", type=float)
    max_p = request.args.get("max", type=float)
    cat   = request.args.get("cat", "").strip() or None
    veh   = request.args.get("veh", "").strip() or None
    brand = request.args.get("brand", "").strip() or None

    productos = search_products(q=q, min_price=min_p, max_price=max_p,
                                categoria=cat, veh=veh, brand=brand)
    return render_template("buscar.html", resultados=productos, q=q,
                           min=min_p, max=max_p, cat=cat, veh=veh, brand=brand)

@bp.route("/comercios")
def comercios():
    s = SessionLocal()
    try:
        shops = s.scalars(select(Merchant)).all()
    finally:
        s.close()
    q = request.args.get("q", "").lower().strip()
    if q:
        shops = [m for m in shops if q in (m.nombre or "").lower() or q in (m.ciudad or "").lower() or q in (m.provincia or "").lower()]
    return render_template("comercios.html", comercios=shops, q=q)

@bp.route("/producto/<int:pid>")
def producto(pid: int):
    if request.args.get("refresh"):
        refresh_offers_for_product(pid)
    p, offers = offers_for_product(pid)
    if not p:
        return render_template("producto.html", producto=None), 404
    offers_sorted = sorted(offers, key=lambda o: (o.precio or 1e18) + (o.costo_envio or 0))
    cheapest = offers_sorted[0] if offers_sorted else None
    return render_template("producto.html", producto=p, ofertas=offers_sorted, barato=cheapest)
