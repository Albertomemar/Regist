"""Create a demo company and one demo user per job position (used by the public demo)."""
import sqlite3

from werkzeug.security import generate_password_hash

COMPANY = "Demo"
PASSWORD = "demo1234"
USERS = {"ana": "coordinator", "leo": "saler", "eva": "administrative"}

con = sqlite3.connect("datos.db")
if not con.execute("SELECT 1 FROM bussiness WHERE bussiness = ?", (COMPANY,)).fetchone():
    company_hash = generate_password_hash(PASSWORD)
    con.execute("INSERT INTO bussiness (bussiness, bussiness_password) VALUES (?, ?)", (COMPANY, company_hash))
    con.execute("INSERT INTO users (bussiness, bussiness_password) VALUES (?, ?)", (COMPANY, company_hash))
    for name, position in USERS.items():
        con.execute(
            "INSERT INTO users (username, hash, puesto, bussiness) VALUES (?, ?, ?, ?)",
            (name, generate_password_hash(PASSWORD), position, COMPANY),
        )
    con.commit()
con.close()
