from datetime import date, datetime
from pathlib import Path
import sqlite3

from flask import Flask, flash, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "openhr.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret-key-before-deployment"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_code TEXT NOT NULL UNIQUE,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            department TEXT NOT NULL,
            job_title TEXT NOT NULL,
            employment_status TEXT NOT NULL DEFAULT 'Active',
            joining_date TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            check_in TEXT,
            check_out TEXT,
            status TEXT NOT NULL DEFAULT 'Present',
            UNIQUE(employee_id, attendance_date),
            FOREIGN KEY(employee_id) REFERENCES employees(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS leaves (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            leave_type TEXT NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            reason TEXT,
            status TEXT NOT NULL DEFAULT 'Pending',
            applied_at TEXT NOT NULL,
            FOREIGN KEY(employee_id) REFERENCES employees(id) ON DELETE CASCADE
        );
        """)

        count = db.execute("SELECT COUNT(*) FROM employees").fetchone()[0]
        if count == 0:
            sample = [
                ("HR001", "Amelia", "Carter", "amelia@example.com", "Human Resources", "HR Manager", "Active", "2023-02-13"),
                ("OP002", "Noah", "Wilson", "noah@example.com", "Operations", "Operations Lead", "Active", "2022-08-01"),
                ("FN003", "Olivia", "Martin", "olivia@example.com", "Finance", "Accountant", "Active", "2024-01-15"),
                ("IT004", "Liam", "Thompson", "liam@example.com", "Technology", "Software Engineer", "Active", "2023-11-06"),
                ("MK005", "Sophia", "Lee", "sophia@example.com", "Marketing", "Marketing Executive", "On Leave", "2024-04-22"),
            ]
            db.executemany("""
                INSERT INTO employees
                (employee_code, first_name, last_name, email, department, job_title, employment_status, joining_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, sample)


@app.route("/")
def dashboard():
    with get_db() as db:
        total = db.execute("SELECT COUNT(*) FROM employees").fetchone()[0]
        active = db.execute("SELECT COUNT(*) FROM employees WHERE employment_status='Active'").fetchone()[0]
        on_leave = db.execute("SELECT COUNT(*) FROM employees WHERE employment_status='On Leave'").fetchone()[0]
        pending = db.execute("SELECT COUNT(*) FROM leaves WHERE status='Pending'").fetchone()[0]
        departments = db.execute("""
            SELECT department, COUNT(*) AS total FROM employees
            GROUP BY department ORDER BY total DESC
        """).fetchall()
        recent = db.execute("""
            SELECT id, employee_code, first_name, last_name, department, job_title, employment_status
            FROM employees ORDER BY id DESC LIMIT 6
        """).fetchall()
        leave_requests = db.execute("""
            SELECT l.*, e.first_name, e.last_name
            FROM leaves l JOIN employees e ON e.id=l.employee_id
            ORDER BY l.applied_at DESC LIMIT 5
        """).fetchall()
    return render_template("dashboard.html", total=total, active=active,
                           on_leave=on_leave, pending=pending,
                           departments=departments, recent=recent,
                           leave_requests=leave_requests)


@app.route("/employees", methods=["GET", "POST"])
def employees():
    if request.method == "POST":
        data = (
            request.form.get("employee_code", "").strip().upper(),
            request.form.get("first_name", "").strip(),
            request.form.get("last_name", "").strip(),
            request.form.get("email", "").strip().lower(),
            request.form.get("department", "").strip(),
            request.form.get("job_title", "").strip(),
            request.form.get("employment_status", "Active"),
            request.form.get("joining_date", "")
        )
        if not all(data):
            flash("Please complete every employee field.", "error")
        else:
            try:
                with get_db() as db:
                    db.execute("""
                        INSERT INTO employees
                        (employee_code, first_name, last_name, email, department, job_title, employment_status, joining_date)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, data)
                flash("Employee added successfully.", "success")
            except sqlite3.IntegrityError:
                flash("Employee code or email already exists.", "error")
        return redirect(url_for("employees"))

    search = request.args.get("q", "").strip()
    with get_db() as db:
        if search:
            pattern = f"%{search}%"
            rows = db.execute("""
                SELECT * FROM employees
                WHERE employee_code LIKE ? OR first_name LIKE ? OR last_name LIKE ?
                   OR email LIKE ? OR department LIKE ?
                ORDER BY first_name
            """, (pattern, pattern, pattern, pattern, pattern)).fetchall()
        else:
            rows = db.execute("SELECT * FROM employees ORDER BY first_name").fetchall()
    return render_template("employees.html", employees=rows, search=search)


@app.post("/employees/<int:employee_id>/delete")
def delete_employee(employee_id):
    with get_db() as db:
        db.execute("DELETE FROM employees WHERE id=?", (employee_id,))
    flash("Employee record deleted.", "success")
    return redirect(url_for("employees"))


@app.route("/attendance", methods=["GET", "POST"])
def attendance():
    today = date.today().isoformat()
    selected_date = request.values.get("attendance_date", today)
    if request.method == "POST":
        employee_id = request.form.get("employee_id", type=int)
        action = request.form.get("action")
        now = datetime.now().strftime("%H:%M")
        with get_db() as db:
            existing = db.execute("""
                SELECT id, check_in, check_out FROM attendance
                WHERE employee_id=? AND attendance_date=?
            """, (employee_id, selected_date)).fetchone()
            if not existing:
                if action == "check_in":
                    db.execute("""
                        INSERT INTO attendance(employee_id, attendance_date, check_in, status)
                        VALUES (?, ?, ?, 'Present')
                    """, (employee_id, selected_date, now))
                    flash("Check-in recorded.", "success")
                else:
                    flash("Record a check-in before checking out.", "error")
            elif action == "check_in":
                flash("Check-in has already been recorded.", "error")
            elif existing["check_out"]:
                flash("Check-out has already been recorded.", "error")
            else:
                db.execute("UPDATE attendance SET check_out=? WHERE id=?", (now, existing["id"]))
                flash("Check-out recorded.", "success")
        return redirect(url_for("attendance", attendance_date=selected_date))

    with get_db() as db:
        staff = db.execute("SELECT * FROM employees WHERE employment_status='Active' ORDER BY first_name").fetchall()
        records = db.execute("""
            SELECT a.*, e.employee_code, e.first_name, e.last_name, e.department
            FROM attendance a JOIN employees e ON e.id=a.employee_id
            WHERE a.attendance_date=? ORDER BY e.first_name
        """, (selected_date,)).fetchall()
    record_map = {r["employee_id"]: r for r in records}
    return render_template("attendance.html", employees=staff, records=records,
                           record_map=record_map, selected_date=selected_date)


@app.route("/leaves", methods=["GET", "POST"])
def leaves():
    if request.method == "POST":
        employee_id = request.form.get("employee_id", type=int)
        leave_type = request.form.get("leave_type", "")
        start = request.form.get("start_date", "")
        end = request.form.get("end_date", "")
        reason = request.form.get("reason", "").strip()
        if not employee_id or not leave_type or not start or not end or end < start:
            flash("Please provide valid leave details. The end date must not be before the start date.", "error")
        else:
            with get_db() as db:
                db.execute("""
                    INSERT INTO leaves(employee_id, leave_type, start_date, end_date, reason, applied_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (employee_id, leave_type, start, end, reason, datetime.now().isoformat(timespec="seconds")))
            flash("Leave request submitted.", "success")
        return redirect(url_for("leaves"))

    with get_db() as db:
        staff = db.execute("SELECT id, employee_code, first_name, last_name FROM employees ORDER BY first_name").fetchall()
        requests = db.execute("""
            SELECT l.*, e.employee_code, e.first_name, e.last_name, e.department
            FROM leaves l JOIN employees e ON e.id=l.employee_id
            ORDER BY l.applied_at DESC
        """).fetchall()
    return render_template("leaves.html", employees=staff, leaves=requests)


@app.post("/leaves/<int:leave_id>/<decision>")
def update_leave(leave_id, decision):
    if decision not in ("approve", "reject"):
        flash("Invalid leave decision.", "error")
        return redirect(url_for("leaves"))
    status = "Approved" if decision == "approve" else "Rejected"
    with get_db() as db:
        db.execute("UPDATE leaves SET status=? WHERE id=? AND status='Pending'", (status, leave_id))
    flash(f"Leave request {status.lower()}.", "success")
    return redirect(url_for("leaves"))


@app.context_processor
def inject_globals():
    return {"current_year": date.today().year}


init_db()

if __name__ == "__main__":
    app.run(debug=True)
