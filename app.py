from flask import Flask, render_template, request, redirect, url_for, flash, session
import pymysql
from werkzeug.security import generate_password_hash, check_password_hash
import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key'

db_config = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': 'kala@2004',
    'database': 'smart_library',
    'port': 3306,
    'cursorclass': pymysql.cursors.DictCursor
}

# Home Page - Display Books
@app.route('/', methods=['GET'])
def index():
    search_query = request.args.get('search', '')
    connection = pymysql.connect(**db_config)
    try:
        with connection.cursor() as cursor:
            if search_query:
                sql = "SELECT * FROM books WHERE title LIKE %s OR author LIKE %s OR category LIKE %s"
                like_query = f"%{search_query}%"
                cursor.execute(sql, (like_query, like_query, like_query))
            else:
                cursor.execute("SELECT * FROM books")
            books = cursor.fetchall()
    finally:
        connection.close()
    return render_template('index.html', books=books, search_query=search_query)

# Signup Page
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['student_name']
        student_id = request.form['student_id']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])
        
        connection = pymysql.connect(**db_config)
        try:
            with connection.cursor() as cursor:
                sql = "INSERT INTO users (student_name, student_id, email, password) VALUES (%s, %s, %s, %s)"
                cursor.execute(sql, (name, student_id, email, password))
            connection.commit()
        except pymysql.err.IntegrityError:
            flash("Email or Student ID already exists!", "danger")
            return redirect(url_for('signup'))
        finally:
            connection.close()
        
        flash("Signup successful! Please login.", "success")
        return redirect(url_for('login'))
    return render_template('signup.html')

# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        student_id = request.form['student_id']
        password = request.form['password']
        
        connection = pymysql.connect(**db_config)
        try:
            with connection.cursor() as cursor:
                sql = "SELECT * FROM users WHERE student_id=%s"
                cursor.execute(sql, (student_id,))
                user = cursor.fetchone()
        finally:
            connection.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['user_id']
            session['student_name'] = user['student_name']
            flash("Login successful!", "success")
            return redirect(url_for('index'))
        else:
            flash("Invalid Student ID or password!", "danger")
            return redirect(url_for('login'))
    
    return render_template('login.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for('login'))

# Protect Book Request Page
@app.route('/request', methods=['GET', 'POST'])
def book_request():
    if 'user_id' not in session:
        flash("Please login to request a book.", "warning")
        return redirect(url_for('login'))

    if request.method == 'POST':
        student_name = session['student_name']
        student_id = session['user_id']
        book_title = request.form['book_title']
        request_date = datetime.date.today()

        connection = pymysql.connect(**db_config)
        try:
            with connection.cursor() as cursor:
                sql = "INSERT INTO book_requests (student_name, student_id, book_title, request_date) VALUES (%s, %s, %s, %s)"
                cursor.execute(sql, (student_name, student_id, book_title, request_date))
            connection.commit()
        finally:
            connection.close()
        
        flash('Book request submitted successfully!', 'success')
        return redirect(url_for('index'))
    return render_template('request.html')

# Run the Flask app
if __name__ == "__main__":
    app.run(debug=True)
