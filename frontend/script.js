const API = "http://127.0.0.1:5000/api";
let currentShow = null;
let seatPrice = 0;
let selectedSeats = [];

document.addEventListener("DOMContentLoaded", loadMovies);

function loadMovies() {
    fetch(`${API}/movies`)
        .then(res => res.json())
        .then(movies => {
            const grid = document.getElementById("movies");
            grid.innerHTML = "";
            movies.forEach(m => {
                const card = document.createElement("div");
                card.className = "movie-card";
                card.innerHTML = `
                    <img src="${m.poster_url}" alt="${m.title}"
                         onerror="this.src='https://via.placeholder.com/180x260?text=No+Image'">
                    <div class="info">
                        <h3>${m.title}</h3>
                        <p class="meta">${m.genre} · ${m.language} · ${m.rating}</p>
                    </div>`;
                card.onclick = () => loadShows(m);
                grid.appendChild(card);
            });
        })
        .catch(() => alert("Could not reach the server. Is app.py running?"));
}

function loadShows(movie) {
    swapSection("shows-section");
    document.getElementById("shows-title").textContent = `${movie.title} - Show timings`;
    fetch(`${API}/movies/${movie.id}/shows`)
        .then(res => res.json())
        .then(shows => {
            const box = document.getElementById("shows");
            box.innerHTML = "";
            if (shows.length === 0) {
                box.innerHTML = "<p>No shows scheduled for this movie yet.</p>";
                return;
            }
            shows.forEach(s => {
                const chip = document.createElement("div");
                chip.className = "show-chip";
                chip.innerHTML = `
                    <div class="time">${s.show_time.slice(0, 5)}</div>
                    <div class="small">${s.show_date} · ${s.screen}</div>
                    <div class="small">₹${s.price}</div>`;
                chip.onclick = () => loadSeats(s);
                box.appendChild(chip);
            });
        });
}

function loadSeats(show) {
    currentShow = show;
    selectedSeats = [];
    swapSection("booking-section");
    document.getElementById("message").textContent = "";
    fetch(`${API}/shows/${show.id}/seats`)
        .then(res => res.json())
        .then(data => {
            seatPrice = data.price;
            drawSeatMap(data.total_seats, data.booked);
            updateSummary();
        });
}

function drawSeatMap(totalSeats, bookedList) {
    const map = document.getElementById("seat-map");
    map.innerHTML = "";
    const perRow = 10;
    const rows = Math.ceil(totalSeats / perRow);
    const letters = "ABCDEFGHIJKLMNOP";
    let count = 0;
    for (let r = 0; r < rows; r++) {
        for (let c = 1; c <= perRow; c++) {
            if (count >= totalSeats) break;
            count++;
            const seatNo = letters[r] + c;
            const seat = document.createElement("div");
            seat.className = "seat";
            seat.textContent = seatNo;
            if (bookedList.includes(seatNo)) {
                seat.classList.add("booked");
            } else {
                seat.onclick = () => toggleSeat(seat, seatNo);
            }
            map.appendChild(seat);
        }
    }
}

function toggleSeat(seatEl, seatNo) {
    if (seatEl.classList.contains("selected")) {
        seatEl.classList.remove("selected");
        selectedSeats = selectedSeats.filter(s => s !== seatNo);
    } else {
        seatEl.classList.add("selected");
        selectedSeats.push(seatNo);
    }
    updateSummary();
}

function updateSummary() {
    document.getElementById("chosen-seats").textContent =
        selectedSeats.length ? selectedSeats.join(", ") : "none";
    document.getElementById("total-amount").textContent =
        (selectedSeats.length * seatPrice).toFixed(2);
}

function confirmBooking() {
    const name  = document.getElementById("cust-name").value.trim();
    const email = document.getElementById("cust-email").value.trim();
    const phone = document.getElementById("cust-phone").value.trim();
    if (!name) { showMessage("Please enter your name.", "err"); return; }
    if (selectedSeats.length === 0) { showMessage("Please select at least one seat.", "err"); return; }
    fetch(`${API}/book`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            show_id: currentShow.id,
            name: name, email: email, phone: phone,
            seats: selectedSeats,
        }),
    })
        .then(res => res.json().then(body => ({ ok: res.ok, body })))
        .then(({ ok, body }) => {
            if (ok) {
                showMessage(`✅ ${body.message} Booking #${body.booking_id}, ₹${body.amount}. Enjoy the movie!`, "ok");
                loadSeats(currentShow);
                document.getElementById("cust-name").value = "";
            } else {
                showMessage(body.error || "Something went wrong.", "err");
            }
        })
        .catch(() => showMessage("Could not reach the server.", "err"));
}

function showMessage(text, type) {
    const msg = document.getElementById("message");
    msg.textContent = text;
    msg.className = "message " + type;
}

function swapSection(idToShow) {
    ["movies-section", "shows-section", "booking-section"].forEach(id => {
        document.getElementById(id).classList.add("hidden");
    });
    document.getElementById(idToShow).classList.remove("hidden");
    window.scrollTo(0, 0);
}

function backToMovies() { swapSection("movies-section"); }
function backToShows()  { swapSection("shows-section"); }