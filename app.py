
from flask import Flask, render_template, jsonify, request
import sqlite3
from pathlib import Path

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "agrimitra.db"

# Demonstration locations
LOCATIONS = {
    "Hassan": {
        "taluks": ["Hassan", "Arsikere", "Belur", "Sakleshpur",
                   "Channarayapatna", "Holenarsipur", "Alur"],
        "markets": ["Hassan APMC", "Arsikere APMC", "Belur APMC",
                    "Sakleshpur APMC", "Channarayapatna APMC"]
    },
    "Mysuru": {
        "taluks": ["Mysuru", "Nanjangud", "Hunsur", "T. Narasipura"],
        "markets": ["Mysuru APMC", "Nanjangud APMC", "Hunsur APMC"]
    },
    "Mandya": {
        "taluks": ["Mandya", "Maddur", "Malavalli", "Pandavapura"],
        "markets": ["Mandya APMC", "Maddur APMC", "Malavalli APMC"]
    },
    "Tumakuru": {
        "taluks": ["Tumakuru", "Tiptur", "Kunigal", "Sira"],
        "markets": ["Tumakuru APMC", "Tiptur APMC", "Sira APMC"]
    },
    "Chikkamagaluru": {
        "taluks": ["Chikkamagaluru", "Kadur", "Tarikere"],
        "markets": ["Chikkamagaluru APMC", "Kadur APMC"]
    },
    "Shivamogga": {
        "taluks": ["Shivamogga", "Bhadravathi", "Sagar"],
        "markets": ["Shivamogga APMC", "Sagar APMC"]
    },
    "Bengaluru Rural": {
        "taluks": ["Devanahalli", "Doddaballapura", "Hoskote"],
        "markets": ["Devanahalli APMC", "Doddaballapura APMC"]
    },
    "Dharwad": {
        "taluks": ["Dharwad", "Hubballi", "Navalgund"],
        "markets": ["Dharwad APMC", "Hubballi APMC"]
    }
}

CROPS = [
    "Turmeric", "Maize", "Paddy", "Ragi",
    "Groundnut", "Onion", "Tomato", "Potato",
    "Arecanut", "Coconut", "Red Chilli",
    "Sunflower", "Sugarcane", "Cotton"
]

# Clearly labelled SAMPLE prices, not live APMC quotations.
SAMPLE_PRICES = [
    ("Hassan", "Hassan APMC", "Turmeric", "Local", 8500, 10500, 9500),
    ("Hassan", "Hassan APMC", "Maize", "Hybrid", 2100, 2400, 2250),
    ("Hassan", "Arsikere APMC", "Turmeric", "Local", 8200, 11000, 9800),
    ("Hassan", "Arsikere APMC", "Maize", "Hybrid", 2150, 2450, 2300),
    ("Hassan", "Belur APMC", "Paddy", "Common", 2200, 2600, 2400),
    ("Mysuru", "Mysuru APMC", "Turmeric", "Local", 8000, 10800, 9400),
    ("Mysuru", "Nanjangud APMC", "Groundnut", "Local", 5500, 6500, 6000),
    ("Mandya", "Mandya APMC", "Paddy", "Common", 2100, 2500, 2300),
    ("Mandya", "Maddur APMC", "Ragi", "Local", 3200, 3800, 3500),
    ("Tumakuru", "Tiptur APMC", "Coconut", "Copra", 9000, 12000, 10500),
    ("Chikkamagaluru", "Kadur APMC", "Maize", "Hybrid", 2050, 2350, 2200),
    ("Shivamogga", "Shivamogga APMC", "Arecanut", "Local", 35000, 48000, 42000),
    ("Dharwad", "Hubballi APMC", "Red Chilli", "Local", 12000, 18000, 15000),
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS market_prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            district TEXT NOT NULL,
            market TEXT NOT NULL,
            crop TEXT NOT NULL,
            variety TEXT,
            min_price REAL NOT NULL,
            max_price REAL NOT NULL,
            modal_price REAL NOT NULL,
            price_date TEXT DEFAULT 'Demo data'
        )
    """)

    count = conn.execute(
        "SELECT COUNT(*) FROM market_prices"
    ).fetchone()[0]

    if count == 0:
        conn.executemany("""
            INSERT INTO market_prices
            (district, market, crop, variety,
             min_price, max_price, modal_price)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, SAMPLE_PRICES)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template(
        "index.html",
        districts=sorted(LOCATIONS.keys()),
        crops=CROPS
    )


@app.route("/api/locations")
def locations():
    district = request.args.get("district", "")

    if district not in LOCATIONS:
        return jsonify({"taluks": [], "markets": []})

    return jsonify(LOCATIONS[district])


@app.route("/api/prices")
def prices():
    district = request.args.get("district", "")
    crop = request.args.get("crop", "")
    market = request.args.get("market", "")

    query = "SELECT * FROM market_prices WHERE 1=1"
    params = []

    if district:
        query += " AND district = ?"
        params.append(district)

    if crop:
        query += " AND crop = ?"
        params.append(crop)

    if market:
        query += " AND market = ?"
        params.append(market)

    conn = get_db()
    results = conn.execute(query, params).fetchall()
    conn.close()

    return jsonify([dict(row) for row in results])


@app.route("/api/profit", methods=["POST"])
def calculate_profit():
    data = request.get_json()

    quantity = float(data.get("quantity", 0))
    price = float(data.get("price", 0))
    transport = float(data.get("transport", 0))
    other_costs = float(data.get("other_costs", 0))

    if quantity <= 0 or price < 0 or transport < 0 or other_costs < 0:
        return jsonify({"error": "Enter valid positive values."}), 400

    gross = quantity * price
    net = gross - transport - other_costs

    return jsonify({
        "gross": round(gross, 2),
        "expenses": round(transport + other_costs, 2),
        "net": round(net, 2)
    })


if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)
