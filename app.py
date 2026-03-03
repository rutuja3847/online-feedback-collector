from flask import Flask, render_template, request, redirect, jsonify, send_file
import sqlite3
from datetime import datetime
import csv
import io

app = Flask(__name__)

# Create database table
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            rating INTEGER,
            comments TEXT,
            date_submitted TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# Home page
@app.route("/")
def home():
    return render_template("index.html")

# Submit feedback
@app.route("/submit-feedback", methods=["POST"])
def submit_feedback():
    name = request.form["name"]
    email = request.form["email"]
    rating = request.form["rating"]
    comments = request.form["comments"]
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO feedback (name,email,rating,comments,date_submitted) VALUES (?,?,?,?,?)",
                   (name, email, rating, comments, date))
    conn.commit()
    conn.close()

    return redirect("/")

# Admin dashboard
@app.route("/admin-dashboard")
def admin_dashboard():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM feedback")
    data = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM feedback")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(rating) FROM feedback")
    avg = cursor.fetchone()[0]
    avg = round(avg, 2) if avg else 0

    conn.close()

    ratings = [row[3] for row in data]

    return render_template("admin.html", data=data, total=total, avg=avg, ratings=ratings)

# API endpoint
@app.route("/api/feedback")
def api_feedback():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM feedback")
    rows = cursor.fetchall()
    conn.close()

    feedback_list = []
    for row in rows:
        feedback_list.append({
            "id": row[0],
            "name": row[1],
            "email": row[2],
            "rating": row[3],
            "comments": row[4],
            "date": row[5]
        })

    return jsonify(feedback_list)

# Export CSV
@app.route("/export-csv")
def export_csv():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM feedback")
    rows = cursor.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID","Name","Email","Rating","Comments","Date"])
    writer.writerows(rows)
    output.seek(0)

    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype="text/csv",
        as_attachment=True,
        download_name="feedback_data.csv"
    )

if __name__ == "__main__":
    app.run(debug=True)