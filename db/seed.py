import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env'))

from db.models import Base, Bookmaker, Bonus, get_engine, get_session, create_tables


BOOKMAKERS = [
    {
        'name': 'Bet9ja',
        'slug': 'bet9ja',
        'logo_url': '/static/img/logos/bet9ja.png',
        'affiliate_link': 'https://register.bet9ja.com/?ref=affiliate',
        'rating': 4.5,
        'founded': 2013,
        'licence': 'Lagos State Lotteries Board',
        'min_deposit_naira': 100,
        'payment_methods': ['OPay', 'PalmPay', 'Bank Transfer', 'USSD', 'Visa', 'Verve'],
        'withdrawal_time': '1-24 hours',
        'bonus': {
            'bonus_type': 'welcome',
            'bonus_value': '₦100,000',
            'wagering_requirement': '10x',
            'min_deposit_naira': 100,
            'promo_code': 'SPORTMAX',
            'expiry_days': 30,
        },
    },
    {
        'name': 'SportyBet',
        'slug': 'sportybet',
        'logo_url': '/static/img/logos/sportybet.png',
        'affiliate_link': 'https://www.sportybet.com/ng/?ref=affiliate',
        'rating': 4.3,
        'founded': 2018,
        'licence': 'National Lottery Regulatory Commission (NLRC)',
        'min_deposit_naira': 50,
        'payment_methods': ['OPay', 'PalmPay', 'Bank Transfer', 'USSD'],
        'withdrawal_time': 'Instant - 2 hours',
        'bonus': {
            'bonus_type': 'welcome',
            'bonus_value': '₦50,000',
            'wagering_requirement': '5x',
            'min_deposit_naira': 50,
            'promo_code': None,
            'expiry_days': 7,
        },
    },
    {
        'name': '1xBet Nigeria',
        'slug': '1xbet-nigeria',
        'logo_url': '/static/img/logos/1xbet.png',
        'affiliate_link': 'https://refpa.top/L?tag=d_affiliate&site=1xbet-ng',
        'rating': 4.2,
        'founded': 2007,
        'licence': 'National Lottery Regulatory Commission (NLRC)',
        'min_deposit_naira': 200,
        'payment_methods': ['OPay', 'PalmPay', 'Bank Transfer', 'USSD', 'Visa', 'Crypto'],
        'withdrawal_time': '1-24 hours',
        'bonus': {
            'bonus_type': 'welcome',
            'bonus_value': '₦189,280',
            'wagering_requirement': '5x',
            'min_deposit_naira': 400,
            'promo_code': '1XNIGERIA',
            'expiry_days': 30,
        },
    },
    {
        'name': 'Betking',
        'slug': 'betking',
        'logo_url': '/static/img/logos/betking.png',
        'affiliate_link': 'https://www.betking.com/?ref=affiliate',
        'rating': 4.1,
        'founded': 2018,
        'licence': 'National Lottery Regulatory Commission (NLRC)',
        'min_deposit_naira': 100,
        'payment_methods': ['OPay', 'PalmPay', 'Bank Transfer', 'USSD', 'Visa'],
        'withdrawal_time': '2-12 hours',
        'bonus': {
            'bonus_type': 'welcome',
            'bonus_value': '₦25,000',
            'wagering_requirement': '6x',
            'min_deposit_naira': 100,
            'promo_code': None,
            'expiry_days': 14,
        },
    },
    {
        'name': 'Parimatch Nigeria',
        'slug': 'parimatch-nigeria',
        'logo_url': '/static/img/logos/parimatch.png',
        'affiliate_link': 'https://www.parimatch.ng/?ref=affiliate',
        'rating': 4.0,
        'founded': 1994,
        'licence': 'National Lottery Regulatory Commission (NLRC)',
        'min_deposit_naira': 200,
        'payment_methods': ['OPay', 'Bank Transfer', 'USSD', 'Visa'],
        'withdrawal_time': '1-48 hours',
        'bonus': {
            'bonus_type': 'welcome',
            'bonus_value': '₦150,000',
            'wagering_requirement': '8x',
            'min_deposit_naira': 500,
            'promo_code': 'PARI150',
            'expiry_days': 30,
        },
    },
]


def seed():
    create_tables()
    session = get_session()

    existing = session.query(Bookmaker).count()
    if existing > 0:
        print(f"Database already has {existing} bookmakers. Skipping seed.")
        session.close()
        return

    for data in BOOKMAKERS:
        bonus_data = data.pop('bonus')

        bookmaker = Bookmaker(**data)
        session.add(bookmaker)
        session.flush()

        bonus = Bonus(
            bookmaker_id=bookmaker.id,
            last_verified=datetime.utcnow(),
            **bonus_data,
        )
        session.add(bonus)

    session.commit()

    count = session.query(Bookmaker).count()
    print(f"Seeded {count} bookmakers with welcome bonuses.")

    bookmakers = session.query(Bookmaker).order_by(Bookmaker.rating.desc()).all()
    for bm in bookmakers:
        print(f"  - {bm.name} (rating: {bm.rating}, slug: {bm.slug})")

    session.close()


if __name__ == '__main__':
    seed()
