from datetime import datetime, timezone
from db.models import Bonus, get_session


REQUIRED_FIELDS = ['bookmaker_id', 'bonus_type', 'bonus_value']

UPDATABLE_FIELDS = [
    'bonus_type', 'bonus_value', 'wagering_requirement', 'min_deposit_naira',
    'promo_code', 'expiry_days', 'last_verified', 'data_source', 'confidence',
    'active',
]


def validate_bonus_payload(data):
    missing = [f for f in REQUIRED_FIELDS if not data.get(f)]
    if missing:
        return f"Missing required fields: {', '.join(missing)}"
    return None


def create_bonus(data):
    session = get_session()
    try:
        last_verified = data.get('last_verified')
        if isinstance(last_verified, str):
            last_verified = datetime.fromisoformat(last_verified)

        bonus = Bonus(
            bookmaker_id=data['bookmaker_id'],
            bonus_type=data['bonus_type'],
            bonus_value=data['bonus_value'],
            wagering_requirement=data.get('wagering_requirement'),
            min_deposit_naira=data.get('min_deposit_naira'),
            promo_code=data.get('promo_code'),
            expiry_days=data.get('expiry_days'),
            last_verified=last_verified,
            data_source=data.get('data_source'),
            confidence=data.get('confidence'),
        )
        session.add(bonus)
        session.commit()
        return {'id': bonus.id}
    finally:
        session.close()


def update_bonus(bonus_id, data):
    session = get_session()
    try:
        bonus = session.query(Bonus).filter(Bonus.id == bonus_id).first()
        if not bonus:
            return None

        for field in UPDATABLE_FIELDS:
            if field in data:
                value = data[field]
                if field == 'last_verified' and isinstance(value, str):
                    value = datetime.fromisoformat(value)
                setattr(bonus, field, value)

        session.commit()

        return {
            'id': bonus.id,
            'bookmaker_id': bonus.bookmaker_id,
            'bonus_type': bonus.bonus_type,
            'bonus_value': bonus.bonus_value,
            'wagering_requirement': bonus.wagering_requirement,
            'min_deposit_naira': bonus.min_deposit_naira,
            'promo_code': bonus.promo_code,
            'expiry_days': bonus.expiry_days,
            'last_verified': bonus.last_verified.isoformat() if bonus.last_verified else None,
            'data_source': bonus.data_source,
            'confidence': bonus.confidence,
            'active': bonus.active,
        }
    finally:
        session.close()
