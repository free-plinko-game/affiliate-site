from db.models import ContentReference, get_session


def get_content_references(bookmaker_id):
    session = get_session()
    try:
        refs = (
            session.query(ContentReference)
            .filter(ContentReference.bookmaker_id == bookmaker_id)
            .all()
        )

        return [_serialize_ref(r) for r in refs]
    finally:
        session.close()


def validate_content_reference_payload(data):
    required = ['bookmaker_id', 'entity_type', 'fact']
    missing = [f for f in required if not data.get(f)]
    if missing:
        return f"Missing required fields: {', '.join(missing)}"
    return None


def create_content_reference(data):
    session = get_session()
    try:
        ref = ContentReference(
            bookmaker_id=data['bookmaker_id'],
            entity_type=data['entity_type'],
            fact=data['fact'],
            value=data.get('value'),
            source=data.get('source'),
            confidence=data.get('confidence'),
        )
        session.add(ref)
        session.commit()
        return {'id': ref.id}
    finally:
        session.close()


def _serialize_ref(r):
    return {
        'id': r.id,
        'bookmaker_id': r.bookmaker_id,
        'entity_type': r.entity_type,
        'fact': r.fact,
        'value': r.value,
        'source': r.source,
        'confidence': r.confidence,
        'last_updated': r.last_updated.isoformat() if r.last_updated else None,
    }
