from db.models import Page, Bookmaker, get_session


def get_page_by_slug(slug, template=None):
    session = get_session()
    try:
        query = session.query(Page).filter(
            Page.slug == slug,
            Page.active.is_(True),
        )
        if template:
            query = query.filter(Page.template == template)
        return query.first()
    finally:
        session.close()


def get_top_bookmakers(limit=3):
    session = get_session()
    try:
        bookmakers = (
            session.query(Bookmaker)
            .filter(Bookmaker.active.is_(True))
            .order_by(Bookmaker.rating.desc())
            .limit(limit)
            .all()
        )
        # Eagerly load bonuses before session closes
        for bm in bookmakers:
            _ = bm.bonuses
        return bookmakers
    finally:
        session.close()
