from flask import Flask, render_template, request, redirect, url_for, make_response, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'insecure_secret_key'

def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL)''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        

        try:
            conn = sqlite3.connect('database.db')
            c = conn.cursor()
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", 
                     (username, password))
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
        except:
            return "Ошибка регистрации"
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        print(f"[DEBUG] SQL запрос: {query}")
        
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute(query)
        user = c.fetchone()
        conn.close()
        
        if user:
            response = make_response(redirect(url_for('welcome')))
            response.set_cookie('user_id', str(user[0]))
            response.set_cookie('username', user[1])
            return response
        else:
            return "Неверные учетные данные"
    
    return render_template('login.html')

@app.route('/welcome')
def welcome():
    username = request.cookies.get('username')
    if not username:
        return redirect(url_for('login'))
    
    return render_template('welcome.html', username=username)

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)