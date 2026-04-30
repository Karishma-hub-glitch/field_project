from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"


# ================================================================
# DATABASE CONNECTION
# ================================================================
def get_db():
    conn = sqlite3.connect("nearnest.db")
    conn.row_factory = sqlite3.Row
    return conn


# ================================================================
# CREATE & MIGRATE ALL TABLES
# ================================================================
def create_table():
    conn = get_db()

    # Users table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)

    # Properties table (with all columns)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS properties (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            location TEXT,
            price TEXT,
            image TEXT,
            description TEXT,
            bedrooms INTEGER DEFAULT 2,
            bathrooms INTEGER DEFAULT 1,
            area TEXT DEFAULT '1000 sqft'
        )
    """)

    # Favorites table — one row per (user, property)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            property_id INTEGER NOT NULL,
            UNIQUE(user_email, property_id),
            FOREIGN KEY (property_id) REFERENCES properties(id)
        )
    """)

    # Cart table — one row per (user, property)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS cart (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            property_id INTEGER NOT NULL,
            UNIQUE(user_email, property_id),
            FOREIGN KEY (property_id) REFERENCES properties(id)
        )
    """)

    # Migrate properties: add columns if missing (safe on existing DBs)
    for col, definition in [
        ("description", "TEXT"),
        ("bedrooms",    "INTEGER DEFAULT 2"),
        ("bathrooms",   "INTEGER DEFAULT 1"),
        ("area",        "TEXT DEFAULT '1000 sqft'"),
    ]:
        try:
            conn.execute(f"ALTER TABLE properties ADD COLUMN {col} {definition}")
        except Exception:
            pass  # Column already exists — skip

    conn.commit()
    conn.close()


# ================================================================
# INSERT SAMPLE DATA (30 PROPERTIES — only if table is empty)
# ================================================================
def insert_sample_data():
    conn = get_db()
    count = conn.execute("SELECT COUNT(*) FROM properties").fetchone()[0]

    if count == 0:
        properties = [
            ("2BHK Apartment",   "Vijayawada",     "10,000", "house1.png",
             "A beautifully designed 2BHK apartment in the heart of Vijayawada with modern amenities and excellent connectivity.", 2, 2, "950 sqft"),
            ("3BHK Villa",       "Visakhapatnam",  "18,000", "house2.png",
             "Spacious 3BHK villa in Visakhapatnam with a private garden, parking space, and sea breeze.", 3, 3, "2100 sqft"),
            ("1BHK Studio",      "Guntur",         "7,000",  "house3.png",
             "Cozy and affordable 1BHK studio in Guntur perfect for students and working professionals.", 1, 1, "450 sqft"),
            ("Luxury Flat",      "Vijayawada",     "22,000", "house4.png",
             "Premium luxury flat with top-notch interiors, modular kitchen, and rooftop access in Vijayawada.", 3, 2, "1500 sqft"),
            ("Independent House","Guntur",         "15,000", "house5.png",
             "Independent house with a large yard in a quiet residential area of Guntur.", 3, 2, "1800 sqft"),
            ("Modern Apartment", "Visakhapatnam",  "13,000", "house6.png",
             "Modern apartment with smart home features and city views in Visakhapatnam.", 2, 2, "1100 sqft"),
            ("Budget Room",      "Vijayawada",     "5,000",  "house7.png",
             "Budget-friendly single room ideal for bachelors, close to markets and transport.", 1, 1, "350 sqft"),
            ("Family Villa",     "Guntur",         "20,000", "house8.png",
             "Elegant family villa with 3 bedrooms, spacious living area, and dedicated parking.", 3, 3, "2500 sqft"),
            ("City Apartment",   "Visakhapatnam",  "12,000", "house9.png",
             "Well-maintained city apartment in a prime locality of Visakhapatnam with amenities.", 2, 1, "900 sqft"),
            ("2BHK Flat",        "Vijayawada",     "9,000",  "house10.png",
             "Comfortable 2BHK flat with fully furnished interiors and nearby schools.", 2, 2, "850 sqft"),
            ("3BHK Flat",        "Guntur",         "16,000", "house11.png",
             "Bright and airy 3BHK flat with balcony views in a gated community.", 3, 2, "1400 sqft"),
            ("Studio Room",      "Visakhapatnam",  "6,000",  "house12.png",
             "Minimalist studio room with attached bathroom, perfect for solo living.", 1, 1, "400 sqft"),
            ("Premium Villa",    "Vijayawada",     "25,000", "house13.png",
             "Premium villa with high-end fittings, private pool access, and 24/7 security.", 4, 3, "3200 sqft"),
            ("Compact House",    "Guntur",         "8,000",  "house14.png",
             "Compact house with courtyard, ideal for small families in a peaceful locality.", 2, 1, "700 sqft"),
            ("Sea View Apartment","Visakhapatnam", "30,000", "house15.png",
             "Stunning sea view apartment on high floor with panoramic ocean vistas in Vizag.", 3, 2, "1600 sqft"),
            ("Furnished Flat",   "Vijayawada",     "14,000", "house16.png",
             "Fully furnished flat with air conditioning, smart TV, and gym access included.", 2, 2, "1050 sqft"),
            ("Luxury Bungalow",  "Guntur",         "35,000", "house17.png",
             "Extravagant bungalow with landscaped garden, home theater, and solar panels.", 4, 4, "4000 sqft"),
            ("Affordable Room",  "Visakhapatnam",  "4,000",  "house18.png",
             "Affordable single room near bus stand, suitable for daily commuters.", 1, 1, "300 sqft"),
            ("Duplex House",     "Vijayawada",     "28,000", "house19.png",
             "Stylish duplex house over two floors with modern design and private terrace.", 3, 3, "2800 sqft"),
            ("Townhouse",        "Guntur",         "17,000", "house20.png",
             "Townhouse with a private entrance and covered parking in a central location.", 3, 2, "1700 sqft"),
            ("Urban Flat",       "Visakhapatnam",  "11,000", "house21.png",
             "Urban flat with open floor plan and walking distance to tech parks.", 2, 1, "950 sqft"),
            ("Classic Villa",    "Vijayawada",     "24,000", "house22.png",
             "Classic villa with traditional architecture, pooja room, and large kitchen.", 4, 3, "3000 sqft"),
            ("Economy Apartment","Guntur",         "7,500",  "house23.png",
             "Economy apartment ideal for budget-conscious renters with basic amenities.", 1, 1, "500 sqft"),
            ("Penthouse",        "Visakhapatnam",  "40,000", "house24.png",
             "Luxurious penthouse on the top floor with private terrace and city skyline views.", 4, 4, "5000 sqft"),
            ("Mini Flat",        "Vijayawada",     "6,500",  "house25.png",
             "Compact and well-lit mini flat with attached bath and kitchen facilities.", 1, 1, "420 sqft"),
            ("Spacious Villa",   "Guntur",         "27,000", "house26.png",
             "Spacious villa with 4 bedrooms, kids play area, and swimming pool access.", 4, 3, "3500 sqft"),
            ("Rental Room",      "Visakhapatnam",  "3,500",  "house27.png",
             "Simple rental room with shared kitchen, water and electricity included.", 1, 1, "280 sqft"),
            ("Lake View House",  "Vijayawada",     "32,000", "house28.png",
             "Beautiful lake-view house with open green surroundings and peaceful neighborhood.", 3, 2, "2200 sqft"),
            ("Budget Flat",      "Guntur",         "6,000",  "house29.png",
             "Budget flat in a well-connected area with supermarkets and hospitals nearby.", 2, 1, "650 sqft"),
            ("Luxury Apartment", "Visakhapatnam",  "26,000", "house30.png",
             "Deluxe apartment with gym, swimming pool, and community hall in Vizag.", 3, 2, "1400 sqft"),
        ]
        conn.executemany(
            "INSERT INTO properties (name, location, price, image, description, bedrooms, bathrooms, area) VALUES (?,?,?,?,?,?,?,?)",
            properties
        )
        conn.commit()

    conn.close()


# ================================================================
# INITIALIZE ON STARTUP
# ================================================================
create_table()
insert_sample_data()


# ================================================================
# HELPER — get IDs the user has already favorited / carted
# ================================================================
def get_user_favorites(email):
    """Return a set of property_id values the user has favorited."""
    conn = get_db()
    rows = conn.execute(
        "SELECT property_id FROM favorites WHERE user_email = ?", (email,)
    ).fetchall()
    conn.close()
    return {r["property_id"] for r in rows}


def get_user_cart(email):
    """Return a set of property_id values in the user's cart."""
    conn = get_db()
    rows = conn.execute(
        "SELECT property_id FROM cart WHERE user_email = ?", (email,)
    ).fetchall()
    conn.close()
    return {r["property_id"] for r in rows}


# ================================================================
# STANDARD ROUTES
# ================================================================

@app.route("/")
def landing():
    return render_template("landingpage.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email    = request.form.get("email")
        password = request.form.get("password")
        conn = get_db()
        try:
            conn.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, password))
            conn.commit()
            conn.close()
            return redirect(url_for("login"))
        except Exception:
            conn.close()
            return "User already exists"
    return render_template("signuppage.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email    = request.form.get("email")
        password = request.form.get("password")
        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE email=? AND password=?", (email, password)
        ).fetchone()
        conn.close()
        if user:
            session["user"] = email
            return redirect(url_for("home"))
        else:
            return "Invalid Credentials"
    return render_template("loginpage.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


@app.route("/home", methods=["GET", "POST"])
def home():
    if "user" not in session:
        return redirect(url_for("login"))

    conn   = get_db()
    search = request.form.get("location")

    if search:
        houses = conn.execute(
            "SELECT * FROM properties WHERE location LIKE ?", ("%" + search + "%",)
        ).fetchall()
    else:
        houses = conn.execute("SELECT * FROM properties").fetchall()
    conn.close()

    # Pass the user's current favorites & cart sets so the template
    # can mark buttons as already-active
    user_favs = get_user_favorites(session["user"])
    user_cart = get_user_cart(session["user"])

    return render_template(
        "homepage.html",
        houses=houses,
        user_favs=user_favs,
        user_cart=user_cart,
    )


@app.route("/properties")
def properties():
    if "user" not in session:
        return redirect(url_for("login"))
    conn   = get_db()
    houses = conn.execute("SELECT * FROM properties").fetchall()
    conn.close()
    user_favs = get_user_favorites(session["user"])
    user_cart = get_user_cart(session["user"])
    return render_template("homepage.html", houses=houses,
                           user_favs=user_favs, user_cart=user_cart)


@app.route("/property/<int:property_id>")
def property_detail(property_id):
    if "user" not in session:
        return redirect(url_for("login"))
    conn  = get_db()
    house = conn.execute("SELECT * FROM properties WHERE id = ?", (property_id,)).fetchone()
    conn.close()
    if not house:
        return "Property not found", 404

    user_favs = get_user_favorites(session["user"])
    user_cart = get_user_cart(session["user"])
    return render_template("property_detail.html", house=house,
                           user_favs=user_favs, user_cart=user_cart)


@app.route("/services")
def services():
    return render_template("services.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


# ================================================================
# FAVORITES ROUTES
# ================================================================

@app.route("/add_favorite/<int:property_id>", methods=["POST"])
def add_favorite(property_id):
    """Toggle-add a property to favorites. Returns JSON for AJAX calls."""
    if "user" not in session:
        return jsonify({"status": "error", "message": "Not logged in"}), 401

    email = session["user"]
    conn  = get_db()
    try:
        conn.execute(
            "INSERT INTO favorites (user_email, property_id) VALUES (?, ?)",
            (email, property_id)
        )
        conn.commit()
        message = "Added to favorites"
        action  = "added"
    except Exception:
        # UNIQUE constraint hit — already favorited
        message = "Already in favorites"
        action  = "exists"
    conn.close()

    # If the request is AJAX return JSON, else redirect back
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"status": "ok", "action": action, "message": message})
    return redirect(request.referrer or url_for("home"))


@app.route("/remove_favorite/<int:property_id>", methods=["POST"])
def remove_favorite(property_id):
    """Remove a property from the user's favorites."""
    if "user" not in session:
        return redirect(url_for("login"))

    email = session["user"]
    conn  = get_db()
    conn.execute(
        "DELETE FROM favorites WHERE user_email = ? AND property_id = ?",
        (email, property_id)
    )
    conn.commit()
    conn.close()

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"status": "ok", "action": "removed"})
    return redirect(request.referrer or url_for("favorites"))


@app.route("/favorites")
def favorites():
    """Show all properties the logged-in user has favorited."""
    if "user" not in session:
        return redirect(url_for("login"))

    email = session["user"]
    conn  = get_db()
    houses = conn.execute("""
        SELECT p.* FROM properties p
        INNER JOIN favorites f ON p.id = f.property_id
        WHERE f.user_email = ?
        ORDER BY f.id DESC
    """, (email,)).fetchall()
    conn.close()

    return render_template("favorites.html", houses=houses)


# ================================================================
# CART ROUTES
# ================================================================

@app.route("/add_to_cart/<int:property_id>", methods=["POST"])
def add_to_cart(property_id):
    """Toggle-add a property to cart. Returns JSON for AJAX calls."""
    if "user" not in session:
        return jsonify({"status": "error", "message": "Not logged in"}), 401

    email = session["user"]
    conn  = get_db()
    try:
        conn.execute(
            "INSERT INTO cart (user_email, property_id) VALUES (?, ?)",
            (email, property_id)
        )
        conn.commit()
        message = "Added to cart"
        action  = "added"
    except Exception:
        message = "Already in cart"
        action  = "exists"
    conn.close()

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"status": "ok", "action": action, "message": message})
    return redirect(request.referrer or url_for("home"))


@app.route("/remove_cart/<int:property_id>", methods=["POST"])
def remove_cart(property_id):
    """Remove a property from the user's cart."""
    if "user" not in session:
        return redirect(url_for("login"))

    email = session["user"]
    conn  = get_db()
    conn.execute(
        "DELETE FROM cart WHERE user_email = ? AND property_id = ?",
        (email, property_id)
    )
    conn.commit()
    conn.close()

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"status": "ok", "action": "removed"})
    return redirect(request.referrer or url_for("cart"))


@app.route("/cart")
def cart():
    """Show all properties in the logged-in user's cart."""
    if "user" not in session:
        return redirect(url_for("login"))

    email = session["user"]
    conn  = get_db()
    houses = conn.execute("""
        SELECT p.* FROM properties p
        INNER JOIN cart c ON p.id = c.property_id
        WHERE c.user_email = ?
        ORDER BY c.id DESC
    """, (email,)).fetchall()
    conn.close()

    return render_template("cart.html", houses=houses)


# ================================================================
# RUN
# ================================================================
if __name__ == "__main__":
    app.run(debug=True)
