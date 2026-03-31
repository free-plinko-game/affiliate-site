from datetime import datetime, timezone
from flask import Blueprint, render_template, abort
from services.page_service import get_page_by_slug, get_top_bookmakers

guides_bp = Blueprint('guides', __name__)


@guides_bp.route('/<path:url_prefix>/<slug>/')
def show_page(url_prefix, slug):
    page = get_page_by_slug(slug, template='guide')
    if not page:
        abort(404)

    bookmakers = get_top_bookmakers(limit=3)

    return render_template(
        'guide.html',
        page=page,
        bookmakers=bookmakers,
        current_year=datetime.now(timezone.utc).year,
    )
