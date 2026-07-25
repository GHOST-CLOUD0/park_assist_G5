from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from marshmallow import ValidationError
from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError

from config import config_by_name

db = SQLAlchemy()


@event.listens_for(Engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection, connection_record):
    # SQLite ignores FOREIGN KEY constraints unless explicitly told not to.
    # Without this, the foreign-key demo in tests/test_constraints.py would
    # silently succeed instead of raising IntegrityError.
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def create_app(config_name="development"):
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    db.init_app(app)

    # Models must be imported after db.init_app so they register on this app's
    # metadata, and schemas must be imported after models so SQLAlchemyAutoSchema
    # can introspect them.
    with app.app_context():
        from . import models  # noqa: F401

    from .routes import bp as api_bp

    app.register_blueprint(api_bp)

    register_error_handlers(app)

    @app.get("/")
    def index():
        return jsonify(message="Constraints & Validations demo API — see /users and /posts")

    return app


def register_error_handlers(app):
    """Translate the two layers of defense into clean, predictable JSON errors."""

    @app.errorhandler(ValidationError)
    def handle_marshmallow_error(err):
        # Layer 1: bad shape/content, caught before it ever becomes a model.
        return jsonify(error="validation_error", messages=err.messages), 400

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(err):
        # Layer 2: the database rejected it — e.g. a UNIQUE or CHECK constraint.
        db.session.rollback()
        return jsonify(error="constraint_violation", message=str(err.orig)), 409

    @app.errorhandler(404)
    def handle_not_found(err):
        return jsonify(error="not_found", message=str(err)), 404
