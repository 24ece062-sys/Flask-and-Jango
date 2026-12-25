
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from authlib.integrations.flask_client import OAuth
from config import Config

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
oauth = OAuth()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "warning"

    oauth.init_app(app)

    oauth.register(
        name="google",
        client_id=app.config["GOOGLE_CLIENT_ID"],
        client_secret=app.config["GOOGLE_CLIENT_SECRET"],
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        client_kwargs={
            "scope": "openid email profile"
        }
    )

    from app.routes import auth, events, participants, checkin, dashboard, sessions, checkers, admin
    app.register_blueprint(auth.bp)
    app.register_blueprint(events.bp)
    app.register_blueprint(participants.bp)
    app.register_blueprint(checkin.bp)
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(sessions.bp)
    app.register_blueprint(checkers.bp)
    app.register_blueprint(admin.bp)
    

    @app.route("/")
    def home():
        from flask import render_template
        return render_template("index.html")

    return app
