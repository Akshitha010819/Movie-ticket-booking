"""
app.py
Backend for the Movie Ticket Booking System.

It's a small Flask app that exposes a few JSON endpoints which the
frontend (index.html + script.js) calls with fetch(). The data is
stored in MySQL - see database/schema.sql.

Run it with:
    python app.py
and it starts on http://127.0.0.1:5000
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector

from db import get_connection

app = Flask(__name__)
CORS(app)          # let the browser call us from the file:// or live-server origin


# ------------------------------------------------------------------
# Movies
# ------------------------------------------------------------------
@app.route("/api/movies", methods=["GET"])
def list_movies():
    """Return every movie that is currently running."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM movies ORDER BY title")
    movies = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(movies)


# ------------------------------------------------------------------
# Shows for a given movie
# ------------------------------------------------------------------
@app.route("/api/movies/<int:movie_id>/shows", methods=["GET"])
def shows_for_movie(movie_id):
    """List all upcoming shows for one movie."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        """
        SELECT id, show_date, show_time, screen, price, total_seats
        FROM shows
        WHERE movie_id = %s
        ORDER BY show_date, show_time
        """,
        (movie_id,),
    )
    shows = cur.fetchall()
    cur.close()
    conn.close()

    # dates/times come back as python objects - turn them into strings
    for s in shows:
        s["show_date"] = str(s["show_date"])
        s["show_time"] = str(s["show_time"])
        s["price"] = float(s["price"])
    return jsonify(shows)


# ------------------------------------------------------------------
# Seat map for one show (which seats are already taken)
# ------------------------------------------------------------------
@app.route("/api/shows/<int:show_id>/seats", methods=["GET"])
def seats_for_show(show_id):
    """
    Give the frontend enough info to draw the seat grid:
    total seats, price, and the list of seats that are already booked.
    """
    conn = get_connection()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT total_seats, price FROM shows WHERE id = %s", (show_id,))
    show = cur.fetchone()
    if show is None:
        cur.close()
        conn.close()
        return jsonify({"error": "Show not found"}), 404

    cur.execute("SELECT seat_no FROM booked_seats WHERE show_id = %s", (show_id,))
    taken = [row["seat_no"] for row in cur.fetchall()]

    cur.close()
    conn.close()

    return jsonify({
        "total_seats": show["total_seats"],
        "price": float(show["price"]),
        "booked": taken,
    })


# ------------------------------------------------------------------
# Make a booking
# ------------------------------------------------------------------
@app.route("/api/book", methods=["POST"])
def make_booking():
    """
    Expected JSON body:
    {
        "show_id": 1,
        "name": "Gowtham",
        "email": "...",
        "phone": "...",
        "seats": ["A1", "A2"]
    }
    """
    data = request.get_json(silent=True) or {}

    show_id = data.get("show_id")
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    phone = (data.get("phone") or "").strip()
    seats = data.get("seats") or []

    # basic validation - never trust what comes from the browser
    if not show_id or not name or not seats:
        return jsonify({"error": "Name, show and at least one seat are required."}), 400

    conn = get_connection()
    cur = conn.cursor(dictionary=True)

    # find the price for this show
    cur.execute("SELECT price FROM shows WHERE id = %s", (show_id,))
    show = cur.fetchone()
    if show is None:
        cur.close()
        conn.close()
        return jsonify({"error": "Show not found"}), 404

    price = float(show["price"])
    amount = price * len(seats)

    try:
        # 1) create the booking row
        cur.execute(
            "INSERT INTO bookings (show_id, customer_name, email, phone, amount) "
            "VALUES (%s, %s, %s, %s, %s)",
            (show_id, name, email, phone, amount),
        )
        booking_id = cur.lastrowid

        # 2) reserve each seat. The UNIQUE key in booked_seats will
        #    raise an error if someone grabbed the seat a moment ago.
        for seat in seats:
            cur.execute(
                "INSERT INTO booked_seats (show_id, booking_id, seat_no) "
                "VALUES (%s, %s, %s)",
                (show_id, booking_id, seat),
            )

        conn.commit()
    except mysql.connector.IntegrityError:
        # this fires when the UNIQUE key rejects an already-booked seat
        conn.rollback()
        cur.close()
        conn.close()
        return jsonify({"error": "Sorry, one of those seats was just taken. Please try again."}), 409

    cur.close()
    conn.close()

    return jsonify({
        "message": "Booking confirmed!",
        "booking_id": booking_id,
        "seats": seats,
        "amount": amount,
    })


if __name__ == "__main__":
    # debug=True auto-reloads while you are developing
    app.run(debug=True)
