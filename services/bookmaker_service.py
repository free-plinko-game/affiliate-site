from datetime import datetime
from db.models import Bookmaker, get_session


UPDATABLE_FIELDS = [
    'name', 'slug', 'logo_url', 'affiliate_link', 'rating', 'founded',
    'licence', 'min_deposit_naira', 'payment_methods', 'withdrawal_time',
    'available_nigeria', 'active', 'last_verified', 'data_source',
]


def _serialize_bookmaker(bm):
    bonuses = [
        {
            'id': b.id,
            'bonus_type': b.bonus_type,
            'bonus_value': b.bonus_value,
            'wagering_requirement': b.wagering_requirement,
            'min_deposit_naira': b.min_deposit_naira,
            'promo_code': b.promo_code,
            'expiry_days': b.expiry_days,
            'last_verified': b.last_verified.isoformat() if b.last_verified else None,
            'data_source': b.data_source,
            'confidence': b.confidence,
            'active': b.active,
        }
        for b in bm.bonuses if b.active
    ]

    return {
        'id': bm.id,
        'name': bm.name,
        'slug': bm.slug,
        'logo_url': bm.logo_url,
        'affiliate_link': bm.affiliate_link,
        'rating': float(bm.rating) if bm.rating else None,
        'founded': bm.founded,
        'licence': bm.licence,
        'min_deposit_naira': bm.min_deposit_naira,
        'payment_methods': bm.payment_methods,
        'withdrawal_time': bm.withdrawal_time,
        'last_verified': bm.last_verified.isoformat() if bm.last_verified else None,
        'data_source': bm.data_source,
        'bonuses': bonuses,
    }


def get_active_bookmakers():
    session = get_session()
    try:
        bookmakers = (
            session.query(Bookmaker)
            .filter(Bookmaker.active.is_(True))
            .order_by(Bookmaker.rating.desc())
            .all()
        )
        return [_serialize_bookmaker(bm) for bm in bookmakers]
    finally:
        session.close()


def get_bookmaker_by_slug(slug):
    session = get_session()
    try:
        bm = (
            session.query(Bookmaker)
            .filter(Bookmaker.slug == slug)
            .first()
        )
        if not bm:
            return None
        return _serialize_bookmaker(bm)
    finally:
        session.close()


def validate_bookmaker_payload(data):
    if not data.get('name'):
        return "Missing required field: name"
    if not data.get('slug'):
        return "Missing required field: slug"
    return None


def create_bookmaker(data):
    session = get_session()
    try:
        existing = session.query(Bookmaker).filter(Bookmaker.slug == data['slug']).first()
        if existing:
            return None, f"Bookmaker with slug '{data['slug']}' already exists"

        last_verified = data.get('last_verified')
        if isinstance(last_verified, str):
            last_verified = datetime.fromisoformat(last_verified)

        bookmaker = Bookmaker(
            name=data['name'],
            slug=data['slug'],
            logo_url=data.get('logo_url'),
            affiliate_link=data.get('affiliate_link'),
            rating=data.get('rating'),
            founded=data.get('founded'),
            licence=data.get('licence'),
            min_deposit_naira=data.get('min_deposit_naira'),
            payment_methods=data.get('payment_methods'),
            withdrawal_time=data.get('withdrawal_time'),
            last_verified=last_verified,
            data_source=data.get('data_source'),
        )
        session.add(bookmaker)
        session.commit()
        return {'id': bookmaker.id, 'slug': bookmaker.slug}, None
    finally:
        session.close()


def update_bookmaker(bookmaker_id, data):
    session = get_session()
    try:
        bm = session.query(Bookmaker).filter(Bookmaker.id == bookmaker_id).first()
        if not bm:
            return None

        for field in UPDATABLE_FIELDS:
            if field in data:
                value = data[field]
                if field == 'last_verified' and isinstance(value, str):
                    value = datetime.fromisoformat(value)
                setattr(bm, field, value)

        session.commit()
        return _serialize_bookmaker(bm)
    finally:
        session.close()
