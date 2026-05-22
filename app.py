from flask import Flask
from config import Config
from models import db
from auth import login_manager


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    from routes.auth_routes import auth_bp
    from routes.customer_routes import customer_bp
    from routes.dashboard_routes import dashboard_bp
    from routes.export_routes import export_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(export_bp)

    with app.app_context():
        db.create_all()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
