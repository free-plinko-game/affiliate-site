from sqlalchemy import (
    create_engine, Column, Integer, Text, Numeric, Boolean, DateTime,
    ForeignKey, ARRAY, func
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
import os

Base = declarative_base()


class Bookmaker(Base):
    __tablename__ = 'bookmakers'

    id = Column(Integer, primary_key=True)
    name = Column(Text, nullable=False)
    slug = Column(Text, unique=True, nullable=False)
    logo_url = Column(Text)
    affiliate_link = Column(Text)
    rating = Column(Numeric(3, 1))
    founded = Column(Integer)
    licence = Column(Text)
    min_deposit_naira = Column(Integer)
    payment_methods = Column(ARRAY(Text))
    withdrawal_time = Column(Text)
    available_nigeria = Column(Boolean, default=True)
    active = Column(Boolean, default=True)
    last_verified = Column(DateTime)
    data_source = Column(Text)
    created_at = Column(DateTime, server_default=func.now())

    bonuses = relationship('Bonus', back_populates='bookmaker')
    odds_snapshots = relationship('OddsSnapshot', back_populates='bookmaker')
    content_references = relationship('ContentReference', back_populates='bookmaker')


class Bonus(Base):
    __tablename__ = 'bonuses'

    id = Column(Integer, primary_key=True)
    bookmaker_id = Column(Integer, ForeignKey('bookmakers.id'))
    bonus_type = Column(Text)
    bonus_value = Column(Text)
    wagering_requirement = Column(Text)
    min_deposit_naira = Column(Integer)
    promo_code = Column(Text)
    expiry_days = Column(Integer)
    last_verified = Column(DateTime)
    data_source = Column(Text)
    confidence = Column(Text)
    active = Column(Boolean, default=True)

    bookmaker = relationship('Bookmaker', back_populates='bonuses')


class Page(Base):
    __tablename__ = 'pages'

    id = Column(Integer, primary_key=True)
    site_id = Column(Text, nullable=False)
    slug = Column(Text, nullable=False)
    url_prefix = Column(Text)
    title = Column(Text)
    meta_description = Column(Text)
    content = Column(Text)
    template = Column(Text)
    word_count = Column(Integer)
    target_kw = Column(Text)
    pipeline_run_id = Column(Text)
    published_at = Column(DateTime)
    updated_at = Column(DateTime, server_default=func.now())
    active = Column(Boolean, default=True)


class OddsSnapshot(Base):
    __tablename__ = 'odds_snapshots'

    id = Column(Integer, primary_key=True)
    bookmaker_id = Column(Integer, ForeignKey('bookmakers.id'))
    event_name = Column(Text)
    market = Column(Text)
    odds_value = Column(Numeric(6, 2))
    captured_at = Column(DateTime, server_default=func.now())

    bookmaker = relationship('Bookmaker', back_populates='odds_snapshots')


class ContentReference(Base):
    __tablename__ = 'content_references'

    id = Column(Integer, primary_key=True)
    bookmaker_id = Column(Integer, ForeignKey('bookmakers.id'))
    entity_type = Column(Text)
    fact = Column(Text)
    value = Column(Text)
    source = Column(Text)
    confidence = Column(Text)
    last_updated = Column(DateTime, server_default=func.now())

    bookmaker = relationship('Bookmaker', back_populates='content_references')


class SiteConfig(Base):
    __tablename__ = 'site_config'

    id = Column(Integer, primary_key=True)
    site_id = Column(Text, unique=True, nullable=False)
    top_picks = Column(ARRAY(Integer))
    featured_bonus = Column(Integer, ForeignKey('bonuses.id'))
    nav_structure = Column(JSONB)
    updated_at = Column(DateTime, server_default=func.now())


def get_engine():
    database_url = os.environ.get('DATABASE_URL')
    return create_engine(database_url)


def get_session():
    engine = get_engine()
    Session = sessionmaker(bind=engine)
    return Session()


def create_tables():
    engine = get_engine()
    Base.metadata.create_all(engine)
