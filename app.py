
from flask import Flask, request, redirect, render_template_string
import sqlite3
import urllib.request
from datetime import datetime

app = Flask(__name__)
DB = "helpdesk.db"

def connect_db():
    return sqlite3.connect(DB)

def initialize_db():
    con = connect_db()
    con.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee TEXT,
            issue TEXT,
            category TEXT,
            priority TEXT,
            status TEXT,
            created TEXT
        )
    """)
    con.commit()
    con.close()

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>IT Help Desk System</title>
<style>
body {
    font-family: Arial;
    background: #eef2f7;
    margin: 30px;
}
h1 { color: #183153; }
.card {
    background: white;
    padding: 20px;
    margin: 15px 0;
    border-radius: 10px;
}
input, select, button {
    padding: 10px;
    margin: 5px;
}
button {
    background: #183153;
    color: white;
    border: none;
    cursor: pointer;
}
table {
    width: 100%;
    background: white;
    border-collapse: collapse;
}
td, th {
    padding: 12px;
    border: 1px solid #ddd;
}
th { background: #183153; color: white; }
</style>
</head>
<body>

<h1>IT Infrastructure & Help Desk System</h1>
<p>IT Operations Monitoring Dashboard</p>

<div class="card">
<h2>Dashboard Statistics</h2>
<h3>Total Tickets: {{total}}</h3>
<h3>Open Tickets: {{opened}}</h3>
<h3>Resolved Tickets: {{resolved}}</h3>
</div>

<div class="card">
<h2>Network Connectivity Check</h2>
<p>Status: <b>{{network}}</b></p>
<form action="/network">
<button>Check Connectivity</button>
</form>
</div>

<div class="card">
<h2>Create Support Ticket</h2>
<form method="POST" action="/add">
<input name="employee" placeholder="Employee Name" required>
<input name="issue" placeholder="Describe Issue" required>

<select name="category">
<option>Hardware</option>
<option>Software</option>
<option>Network</option>
<option>Account/Login</option>
<option>Other</option>
</select>

<select name="priority">
<option>Low</option>
<option>Medium</option>
<option>High</option>
<option>Critical</option>
</select>

<button type="submit">Create Ticket</button>
</form>
</div>

<div class="card">
<h2>Incident Management</h2>
<table>
<tr>
<th>ID</th>
<th>Employee</th>
<th>Issue</th>
<th>Category</th>
<th>Priority</th>
<th>Status</th>
<th>Update</th>
</tr>

{% for t in tickets %}
<tr>
<td>{{t[0]}}</td>
<td>{{t[1]}}</td>
<td>{{t[2]}}</td>
<td>{{t[3]}}</td>
<td>{{t[4]}}</td>
<td>{{t[5]}}</td>
<td>
<form method="POST" action="/update/{{t[0]}}">
<select name="status">
<option>Open</option>
<option>In Progress</option>
<option>Resolved</option>
<option>Closed</option>
</select>
<button>Update</button>
</form>
</td>
</tr>
{% endfor %}
</table>
</div>

</body>
</html>
"""

network_status = "Not checked"

@app.route("/")
def home():
    con = connect_db()
    tickets = con.execute(
        "SELECT * FROM tickets ORDER BY id DESC"
    ).fetchall()

    total = len(tickets)
    opened = sum(1 for t in tickets if t[5] == "Open")
    resolved = sum(1 for t in tickets if t[5] == "Resolved")

    con.close()

    return render_template_string(
        HTML,
        tickets=tickets,
        total=total,
        opened=opened,
        resolved=resolved,
        network=network_status
    )

@app.route("/add", methods=["POST"])
def add_ticket():
    employee = request.form["employee"]
    issue = request.form["issue"]
    category = request.form["category"]
    priority = request.form["priority"]

    con = connect_db()
    con.execute("""
        INSERT INTO tickets
        (employee, issue, category, priority, status, created)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        employee, issue, category,
        priority, "Open",
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))
    con.commit()
    con.close()

    return redirect("/")

@app.route("/update/<int:ticket_id>", methods=["POST"])
def update_ticket(ticket_id):
    status = request.form["status"]

    if status not in ["Open", "In Progress", "Resolved", "Closed"]:
        return "Invalid status", 400

    con = connect_db()
    con.execute(
        "UPDATE tickets SET status=? WHERE id=?",
        (status, ticket_id)
    )
    con.commit()
    con.close()

    return redirect("/")

@app.route("/network")
def check_network():
    global network_status

    try:
        urllib.request.urlopen(
            "https://example.com", timeout=3
        )
        network_status = "Connected"
    except Exception:
        network_status = "Connection Unavailable"

    return redirect("/")

if __name__ == "__main__":
    initialize_db()
    print("IT Help Desk System Started!")
    app.run(debug=True)
