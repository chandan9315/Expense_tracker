from flask import Flask, render_template, request, redirect, session, url_for
import mysql.connector
import matplotlib.pyplot as plt
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

# Database connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Chandan@123",
    database="expense_tracker"
)
cursor = conn.cursor()

# ---------- HOME ----------
@app.route('/')
def home():
    return render_template("index.html")

# ---------- REGISTER ----------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        cursor.execute(
            "INSERT INTO users (name,email,password) VALUES (%s,%s,%s)",
            (name, email, password)
        )
        conn.commit()
        return "Registered Successfully"

    return render_template("register.html")

# ---------- LOGIN ----------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cursor.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )
        user = cursor.fetchone()

        if user:
            session['user_id'] = user[0]
            return redirect('/dashboard')
        else:
            return "Invalid Login"

    return render_template("login.html")

# ---------- DASHBOARD ----------
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')

    user_id = session['user_id']

    # Fetch all user expenses
    cursor.execute("SELECT * FROM expenses WHERE user_id=%s ORDER BY date ASC", (user_id,))
    expenses = cursor.fetchall()

    # Ensure static folder exists
    if not os.path.exists("static"):
        os.makedirs("static")

    # ----- Category-wise Pie Chart -----
    cursor.execute("SELECT category, SUM(amount) FROM expenses WHERE user_id=%s GROUP BY category", (user_id,))
    data = cursor.fetchall()
    if data:
        categories = [row[0] for row in data]
        amounts = [row[1] for row in data]
        plt.figure(figsize=(6,6))
        plt.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90, colors=plt.cm.tab20.colors)
        plt.title("Expenses by Category")
        plt.savefig("static/category_chart.png")
        plt.close()

    # ----- Monthly Expenses Bar Chart -----
    cursor.execute("""
        SELECT MONTH(date), SUM(amount) 
        FROM expenses 
        WHERE user_id=%s 
        GROUP BY MONTH(date) 
        ORDER BY MONTH(date)
    """, (user_id,))
    data = cursor.fetchall()
    if data:
        months = [datetime(2026, row[0], 1).strftime('%b') for row in data]
        amounts = [row[1] for row in data]
        plt.figure(figsize=(8,4))
        plt.bar(months, amounts, color='skyblue')
        plt.title("Monthly Expenses")
        plt.xlabel("Month")
        plt.ylabel("Total Amount")
        plt.savefig("static/monthly_chart.png")
        plt.close()

    # ----- Daily Expenses Line Chart -----
    cursor.execute("""
        SELECT date, SUM(amount) 
        FROM expenses 
        WHERE user_id=%s 
        GROUP BY date 
        ORDER BY date
    """, (user_id,))
    data = cursor.fetchall()
    if data:
        dates = [row[0] for row in data]
        amounts = [row[1] for row in data]
        plt.figure(figsize=(8,4))
        plt.plot(dates, amounts, marker='o', linestyle='-', color='green')
        plt.title("Daily Expenses")
        plt.xlabel("Date")
        plt.ylabel("Amount")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig("static/daily_chart.png")
        plt.close()

    return render_template('dashboard.html', expenses=expenses)

# ---------- ADD EXPENSE ----------
@app.route('/add_expense', methods=['GET','POST'])
def add_expense():
    if request.method == 'POST':
        user_id = session.get('user_id')
        amount = request.form['amount']
        category = request.form['category']
        description = request.form['description']

        cursor.execute(
            "INSERT INTO expenses (user_id,amount,category,description) VALUES (%s,%s,%s,%s)",
            (user_id, amount, category, description)
        )
        conn.commit()

        return redirect('/dashboard')

    return render_template('add_expense.html')

# ---------- DELETE EXPENSE ----------
@app.route('/delete/<int:id>')
def delete(id):
    cursor.execute("DELETE FROM expenses WHERE id=%s", (id,))
    conn.commit()
    return redirect('/dashboard')

# ---------- EDIT EXPENSE ----------
@app.route('/edit/<int:id>', methods=['GET','POST'])
def edit(id):
    if request.method == 'POST':
        amount = request.form['amount']
        category = request.form['category']
        description = request.form['description']

        cursor.execute(
            "UPDATE expenses SET amount=%s, category=%s, description=%s WHERE id=%s",
            (amount, category, description, id)
        )
        conn.commit()
        return redirect('/dashboard')

    cursor.execute("SELECT * FROM expenses WHERE id=%s", (id,))
    data = cursor.fetchone()
    return render_template('edit_expense.html', data=data)

# ---------- LOGOUT ----------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == "__main__":
    app.run(debug=True) 

