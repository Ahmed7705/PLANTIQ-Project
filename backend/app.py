import os
import sys

# Ensure repository root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from flask import Flask, send_from_directory, jsonify, request
from backend.config import Config
from backend.db import close_db_connection

def create_app():
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    app.teardown_appcontext(close_db_connection)

    # Enable CORS & prevent stale HTML/JS/CSS browser cache across role/version updates
    @app.after_request
    def add_cors_headers(response):
        response.headers['Access-Control-Allow-Origin'] = '*'
        response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-Device-Key'
        response.headers['Access-Control-Allow-Credentials'] = 'true'
        if response.mimetype in ('text/html', 'application/javascript', 'text/javascript', 'text/css'):
            response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        return response

    # Register Blueprints
    from backend.routes.auth_routes import auth_bp
    from backend.routes.dashboard_routes import dashboard_bp
    from backend.routes.soil_routes import soil_bp
    from backend.routes.plant_health_routes import plant_health_bp
    from backend.routes.pest_routes import pest_bp
    from backend.routes.devices_routes import devices_bp
    from backend.routes.alerts_routes import alerts_bp
    from backend.routes.reports_routes import reports_bp
    from backend.routes.notifications_routes import notifications_bp
    from backend.routes.admin_routes import admin_bp
    from backend.routes.ai_routes import ai_bp
    from backend.routes.iot_routes import iot_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    app.register_blueprint(soil_bp, url_prefix='/api/soil')
    app.register_blueprint(plant_health_bp, url_prefix='/api/plant-health')
    app.register_blueprint(pest_bp, url_prefix='/api/pest')
    app.register_blueprint(devices_bp, url_prefix='/api/devices')
    app.register_blueprint(alerts_bp, url_prefix='/api/alerts')
    app.register_blueprint(reports_bp, url_prefix='/api/reports')
    app.register_blueprint(notifications_bp, url_prefix='/api/notifications')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(ai_bp, url_prefix='/api/ai')
    app.register_blueprint(iot_bp, url_prefix='/api/iot')

    # History route aliases
    @app.route('/api/history', methods=['GET'])
    def history_alias():
        from backend.routes.reports_routes import get_historical_records
        return get_historical_records()

    @app.route('/api/history/export', methods=['GET'])
    def history_export_alias():
        from backend.routes.reports_routes import export_historical_records_csv
        return export_historical_records_csv()

    # Serve static uploaded files
    @app.route('/uploads/<path:filename>')
    def serve_uploads(filename):
        return send_from_directory(Config.UPLOAD_FOLDER, filename)

    # Serve Frontend static assets
    frontend_dir = os.path.join(Config.BASE_DIR, 'frontend')

    @app.route('/assets/<path:filename>')
    def serve_assets(filename):
        return send_from_directory(os.path.join(frontend_dir, 'assets'), filename)

    @app.route('/css/<path:filename>')
    def serve_css(filename):
        return send_from_directory(os.path.join(frontend_dir, 'css'), filename)

    @app.route('/js/<path:filename>')
    def serve_js(filename):
        return send_from_directory(os.path.join(frontend_dir, 'js'), filename)

    # Single Page Application fallback / Landing page
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_frontend(path):
        # Don't intercept API calls
        if path.startswith('api/'):
            return jsonify({'success': False, 'error': 'Endpoint not found'}), 404
        
        # Check if physical file exists in frontend
        full_path = os.path.join(frontend_dir, path)
        if path and os.path.exists(full_path) and not os.path.isdir(full_path):
            return send_from_directory(frontend_dir, path)
        
        # Return main index.html
        return send_from_directory(frontend_dir, 'index.html')

    # Error Handlers
    @app.errorhandler(404)
    def not_found(e):
        if request.path.startswith('/api/'):
            return jsonify({'success': False, 'error': 'API endpoint not found'}), 404
        return send_from_directory(frontend_dir, 'index.html')

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({'success': False, 'error': 'Internal server error'}), 500

    return app

if __name__ == '__main__':
    app = create_app()
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    port = int(os.getenv('PORT', 5000))
    print(f"Starting PLANTIQ Smart Agriculture Backend on http://0.0.0.0:{port} ...")
    app.run(host='0.0.0.0', port=port, debug=False)

