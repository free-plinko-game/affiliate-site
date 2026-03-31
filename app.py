import os
from datetime import datetime, timezone
from flask import Flask
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')

from api import api_bp
import api.publish  # noqa: F401 — registers publish routes on api_bp
import api.brands   # noqa: F401 — registers brand data routes on api_bp
from routes.guides import guides_bp

app.register_blueprint(api_bp)
app.register_blueprint(guides_bp)


@app.context_processor
def inject_globals():
    return {'current_year': datetime.now(timezone.utc).year}


@app.route('/')
def index():
    return '<h1>NigeriaWager.com</h1><p>Affiliate site is running.</p>'


@app.route('/health')
def health():
    return {'status': 'ok'}


if __name__ == '__main__':
    port = int(os.environ.get('FLASK_PORT', 5002))
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)
