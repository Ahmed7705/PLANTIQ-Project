"""Vercel WSGI entry point for the PLANTIQ Flask application."""
from backend.app import create_app

app = create_app()
