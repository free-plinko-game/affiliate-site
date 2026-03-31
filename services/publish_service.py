from datetime import datetime, timezone
from db.models import Page, get_session


REQUIRED_FIELDS = ['site_id', 'slug', 'title', 'content', 'template']
VALID_TEMPLATES = ['guide', 'review', 'comparison', 'news']


def validate_publish_payload(data):
    missing = [f for f in REQUIRED_FIELDS if not data.get(f)]
    if missing:
        return f"Missing required fields: {', '.join(missing)}"

    if data['template'] not in VALID_TEMPLATES:
        return f"Invalid template '{data['template']}'. Must be one of: {', '.join(VALID_TEMPLATES)}"

    return None


def publish_page(data):
    session = get_session()
    try:
        page = Page(
            site_id=data['site_id'],
            slug=data['slug'],
            url_prefix=data.get('url_prefix'),
            title=data['title'],
            meta_description=data.get('meta_description'),
            content=data['content'],
            template=data['template'],
            word_count=data.get('word_count'),
            target_kw=data.get('target_kw'),
            pipeline_run_id=data.get('pipeline_run_id'),
            published_at=datetime.now(timezone.utc),
        )
        session.add(page)
        session.commit()

        url_prefix = data.get('url_prefix', '/')
        url = f"https://{data['site_id']}{url_prefix}{data['slug']}/"

        result = {
            'page_id': page.id,
            'url': url,
            'status': 'published',
        }
        return result
    finally:
        session.close()
