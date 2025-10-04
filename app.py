from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "your_secret_key"  # required for flash messages

DATABASE = "database.db"

# Initialize database (run once)
def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            note TEXT,
            date TEXT NOT NULL
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS limits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            monthly_limit REAL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# Helper to get current monthly limit
def get_monthly_limit():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("SELECT monthly_limit FROM limits ORDER BY id DESC LIMIT 1")
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

# Home route - add/view expenses
@app.route("/", methods=["GET", "POST"])
def index():
    monthly_limit = get_monthly_limit()

    if request.method == "POST":
        amount = float(request.form["amount"])
        category = request.form["category"]
        note = request.form["note"]
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Insert new expense
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute("INSERT INTO expenses (amount, category, note, date) VALUES (?, ?, ?, ?)",
                  (amount, category, note, date))
        conn.commit()
        conn.close()

        # Check if limit exceeded
        if monthly_limit:
            conn = sqlite3.connect(DATABASE)
            c = conn.cursor()
            c.execute("SELECT SUM(amount) FROM expenses WHERE strftime('%Y-%m', date) = strftime('%Y-%m', 'now')")
            total = c.fetchone()[0] or 0
            conn.close()
            if total > monthly_limit:
                flash("⚠️ You crossed the expenses limit! Spend wisely.", "danger")

        flash("Expense added successfully!", "success")
        return redirect(url_for("index"))

    # Show expenses (newest first)
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("SELECT * FROM expenses ORDER BY id DESC")
    expenses = c.fetchall()
    conn.close()

    return render_template("index.html", expenses=expenses, monthly_limit=monthly_limit)


# Set monthly limit
@app.route("/set_limit", methods=["POST"])
def set_limit():
    limit_amount = float(request.form["limit_amount"])
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("INSERT INTO limits (monthly_limit) VALUES (?)", (limit_amount,))
    conn.commit()
    conn.close()
    flash(f"Monthly limit set to ₹{limit_amount}", "success")
    return redirect(url_for("index"))


# Dashboard
@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("SELECT category, amount FROM expenses")
    data = c.fetchall()
    conn.close()

    # Prepare data for pie chart
    categories = ["Food", "Travel", "Entertainment", "Others"]
    amounts = [0, 0, 0, 0]
    for d in data:
        if d[0] in categories:
            amounts[categories.index(d[0])] += d[1]

    # Total expenses & remaining budget
    total_expenses = sum([d[1] for d in data])
    monthly_limit = get_monthly_limit() or 0
    remaining_budget = monthly_limit - total_expenses

    return render_template("dashboard.html",
                           total_expenses=total_expenses,
                           remaining_budget=remaining_budget,
                           monthly_limit=monthly_limit,
                           categories=categories,
                           amounts=amounts)


if __name__ == "__main__":
    app.run(debug=True)
