"""
db.py
Small helper that hands back a MySQL connection.
Everything about the database login lives here so the rest of the
app doesn't have to worry about it. Change these values to match
your own MySQL setup.
"""

import mysql.connector

# --- edit these to match your machine ---
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_password_here",          # <-- put your MySQL password here
    "database": "movie_booking",
}


def get_connection():
    """Open a fresh connection to the database and return it."""
    return mysql.connector.connect(**DB_CONFIG)
