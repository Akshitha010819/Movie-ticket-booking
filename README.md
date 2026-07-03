# 🎬 Movie Ticket Booking System

A small full-stack mini project. You pick a movie, pick a show time,
choose your seats on a seat map, and book. Booked seats are stored in
MySQL so they stay booked.

**Stack**
- Frontend: HTML, CSS, JavaScript (plain, no framework)
- Backend: Python + Flask (REST API)
- Database: MySQL

```
movie-booking/
├── database/
│   └── schema.sql          # creates the DB, tables and sample data
├── backend/
│   ├── app.py              # Flask API (the endpoints)
│   ├── db.py               # MySQL connection settings
│   └── requirements.txt    # python packages
└── frontend/
    ├── index.html
    ├── style.css
    └── script.js
```

## How it works
The browser (script.js) calls the Flask API with `fetch()`:

| Method | Endpoint                          | What it does                     |
|--------|-----------------------------------|----------------------------------|
| GET    | `/api/movies`                     | list all movies                  |
| GET    | `/api/movies/<id>/shows`          | show timings for a movie         |
| GET    | `/api/shows/<id>/seats`           | seat count + already booked seats|
| POST   | `/api/book`                       | make a booking                   |

Flask reads/writes the MySQL database. A `UNIQUE` key on
`(show_id, seat_no)` makes sure the same seat can never be sold twice.

## Setup

### 1. Create the database
Make sure MySQL is installed and running, then:
```bash
mysql -u root -p < database/schema.sql
```

### 2. Set your MySQL password
Open `backend/db.py` and change the `password` value to your MySQL
password (the default in the file is `root`).

### 3. Install the Python packages
```bash
cd backend
pip install -r requirements.txt
```

### 4. Run the backend
```bash
python app.py
```
It starts at `http://127.0.0.1:5000`. Leave this running.

### 5. Open the frontend
Just open `frontend/index.html` in your browser.
(If images or requests act up, serve it instead:
`cd frontend` then `python -m http.server 8000` and visit
`http://127.0.0.1:8000`.)

## Notes
- Sample movies and shows are inserted automatically by `schema.sql`.
  Shows are created for *today* using `CURDATE()`, so there's always
  something to book.
- Seat rows are labelled A, B, C… with 10 seats per row (A1–A10,
  B1–B10, …). Grey seats are already booked.
- This is a learning project, so passwords etc. are kept in plain
  files for simplicity — don't use it as-is in production.
