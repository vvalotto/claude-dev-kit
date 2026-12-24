"""Main entry point for the Flask blog application."""
from webapp import create_app

app = create_app()

if __name__ == '__main__':
    app.run(port=5001)
