from flask import Flask
from flask_cors import CORS

from config.settings import DEBUG, HOST, PORT, SECRET_KEY
from database import init_app
from middlewares.error_handler import register_error_handlers
from views.routes import api_bp


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = SECRET_KEY
    app.config["DEBUG"] = DEBUG
    CORS(app)
    init_app(app)
    app.register_blueprint(api_bp)
    register_error_handlers(app)
    return app


app = create_app()


if __name__ == "__main__":
    print("=" * 50)
    print("SERVIDOR INICIADO")
    print(f"Rodando em http://localhost:{PORT}")
    print("=" * 50)
    app.run(host=HOST, port=PORT, debug=DEBUG)
