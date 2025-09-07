from flask import Flask, request, redirect, render_template
import sqlite3, string, random

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("urls.db")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_url TEXT,
            short_code TEXT UNIQUE,
            clicks INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

def generate_code(length=6):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        original_url = request.form["url"]

        short_code = generate_code()

        conn = sqlite3.connect("urls.db")
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO urls (original_url, short_code) VALUES (?, ?)",
                        (original_url, short_code))
            conn.commit()
        except Exception as e:
            conn.close()
            return f"Error saving URL: {e}"
        conn.close()

        return render_template("index.html",
                               short_url=f"http://127.0.0.1:5000/{short_code}")

    return render_template("index.html", short_url=None)

@app.route("/<short_code>")
def redirect_url(short_code):
    conn = sqlite3.connect("urls.db")
    cur = conn.cursor()
    cur.execute("SELECT original_url, clicks FROM urls WHERE short_code=?", (short_code,))
    row = cur.fetchone()

    if row:
        original_url, clicks = row
        cur.execute("UPDATE urls SET clicks=? WHERE short_code=?", (clicks+1, short_code))
        conn.commit()
        conn.close()
        return redirect(original_url)
    else:
        conn.close()
        return "Invalid URL", 404

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
