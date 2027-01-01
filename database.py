import sqlite3

DB_FILE_NAME= "sholminion.db"

conn = sqlite3.connect(DB_FILE_NAME , check_same_thread=False)
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL
    )
''')
conn.commit()
   

def insert_user(username : str,password: str):
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO users (username, password)
        VALUES (?, ?)
    ''', (username, password))
    conn.commit()
    return cursor.lastrowid

def get_user_id(username: str ,password: str):
    cursor = conn.cursor()
    cursor.execute('''
    SELECT * FROM users WHERE username = ? AND password = ?
    ''',(username,password))
    return cursor.fetchone()

