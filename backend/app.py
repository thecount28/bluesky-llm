from flask import Flask
from flask_cors import CORS
from api_routes import bp
import os

def create_app():
    # Serve frontend from ../frontend/dist if it exists
    app = Flask(
        __name__, 
        static_folder="../frontend/dist", 
        static_url_path="/"
    )
    
    # Enable CORS
    CORS(app)
    
    # Register your API blueprint
    app.register_blueprint(bp, url_prefix="/api")
    
    @app.route("/")
    def index():
        # Serve index.html if frontend is built
        index_path = os.path.join(app.static_folder or "", "index.html")
        if os.path.exists(index_path):
            return app.send_static_file("index.html")
        # Otherwise return a simple JSON status
        return {"status": "BlueskyLocal backend running"}
    
    return app

if __name__ == "__main__":
    # Create the app instance
    app = create_app()
    # Run Flask with debug logs and explicit host
    app.run(host="0.0.0.0", port=5000, debug=True)