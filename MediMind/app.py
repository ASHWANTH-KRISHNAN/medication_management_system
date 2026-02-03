import os
import logging
from flask import Flask
from flask_cors import CORS
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-change-in-production")
CORS(app)

# In-memory storage for the MVP
app_data = {
    'patients': {},
    'prescriptions': {},
    'medications': {},
    'schedules': {},
    'history': [],
    'notifications': []
}

# Import routes after app creation to avoid circular imports
from routes import init_routes
init_routes(app, app_data)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
