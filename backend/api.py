from flask import Flask
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from backend.models import init_db_and_seed
from backend.pages import bp as pages_bp
from backend.services.offers import refresh_all_products

scheduler = BackgroundScheduler(daemon=True)

def _fmt_currency(value):
    try:
        return f"${int(value):,}".replace(",", ".")
    except Exception:
        return value

def _timeago(dt):
    if not isinstance(dt, datetime): return ""
    diff = datetime.utcnow() - dt
    s = int(diff.total_seconds())
    if s < 60: return f"hace {s}s"
    m = s // 60
    if m < 60: return f"hace {m} min"
    h = m // 60
    if h < 24: return f"hace {h} h"
    d = h // 24
    return f"hace {d} d"

def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.jinja_env.filters["money"] = _fmt_currency
    app.jinja_env.filters["timeago"] = _timeago
    init_db_and_seed()
    app.register_blueprint(pages_bp)
    if not scheduler.running:
        scheduler.add_job(lambda: refresh_all_products(limit=20), "interval", minutes=120, id="refresh_offers")
        scheduler.start()
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
