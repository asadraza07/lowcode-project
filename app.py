"""MITS School Daily Diary - Week 3: homework only (no login, no uploads yet)."""
import hmac
import os
import secrets
from datetime import date

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

import db

app = Flask(__name__)
# Never hard-code the secret key: read it from the environment.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
# Reject request bodies over 16 KB (a homework entry is far smaller).
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
db.init_app(app)

STATUSES = ("draft", "published")
LIMITS = {"class_name": 50, "subject": 100, "title": 200, "details": 2000}


def parse_date(value):
    """Return a date for a real YYYY-MM-DD string, otherwise None."""
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def tidy_class_name(value):
    """Trim and collapse repeated spaces so '3rd  Class B ' becomes '3rd Class B'."""
    return " ".join((value or "").split())


def validate_homework(form):
    """Return (clean_data, errors) for a submitted homework form."""
    data = {key: (form.get(key) or "").strip() for key in
            ("class_name", "subject", "title", "details", "date_set", "due_date")}
    data["class_name"] = tidy_class_name(data["class_name"])
    errors = {}

    for field, label in (("class_name", "Class"), ("subject", "Subject"), ("title", "Title")):
        if not data[field]:
            errors[field] = f"{label} is required."
    for field, limit in LIMITS.items():
        if len(data[field]) > limit:
            errors[field] = f"Must be {limit} characters or fewer."

    if not data["date_set"]:
        data["date_set"] = date.today().isoformat()
    date_set = parse_date(data["date_set"])
    if date_set is None:
        errors["date_set"] = "Enter a real date (YYYY-MM-DD)."
    else:
        # Always store the standard YYYY-MM-DD form (fromisoformat also accepts 20261123).
        data["date_set"] = date_set.isoformat()

    due = None
    if data["due_date"]:
        due = parse_date(data["due_date"])
        if due is None:
            errors["due_date"] = "Enter a real date (YYYY-MM-DD)."
        elif date_set and due < date_set:
            errors["due_date"] = "Due date cannot be before the date set."
        else:
            data["due_date"] = due.isoformat()

    data["details"] = data["details"] or None
    data["due_date"] = data["due_date"] or None
    return data, errors


@app.route("/")
def index():
    rows = db.get_db().execute(
        "SELECT * FROM homework ORDER BY date_set DESC, id DESC"
    ).fetchall()
    return render_template("index.html", homework=rows)


@app.route("/homework/new")
def new_homework():
    return render_template("homework_form.html", form={"date_set": date.today().isoformat()}, errors={})


@app.route("/homework", methods=["POST"])
def create_homework():
    data, errors = validate_homework(request.form)
    if errors:
        return render_template("homework_form.html", form=data, errors=errors), 400
    conn = db.get_db()
    conn.execute(
        "INSERT INTO homework (class_name, subject, title, details, date_set, due_date) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (data["class_name"], data["subject"], data["title"],
         data["details"], data["date_set"], data["due_date"]),
    )
    conn.commit()
    return redirect(url_for("index"))


@app.route("/homework/<int:homework_id>")
def show_homework(homework_id):
    row = db.get_db().execute(
        "SELECT * FROM homework WHERE id = ?", (homework_id,)
    ).fetchone()
    if row is None:
        abort(404)
    return render_template("homework_detail.html", hw=row, statuses=STATUSES)


@app.route("/homework/<int:homework_id>/status", methods=["POST"])
def change_status(homework_id):
    status = request.form.get("status", "")
    if status not in STATUSES:
        abort(400)
    conn = db.get_db()
    cur = conn.execute(
        "UPDATE homework SET status = ? WHERE id = ?", (status, homework_id)
    )
    if cur.rowcount == 0:
        abort(404)
    conn.commit()
    return redirect(url_for("show_homework", homework_id=homework_id))


@app.route("/diary")
def diary():
    class_name = tidy_class_name(request.args.get("class_name"))
    parsed_day = parse_date(request.args.get("date") or date.today().isoformat())
    if parsed_day is None:
        abort(400)
    day = parsed_day.isoformat()
    rows = []
    if class_name:
        rows = db.get_db().execute(
            "SELECT * FROM homework WHERE status = 'published' "
            "AND class_name = ? COLLATE NOCASE AND date_set = ? ORDER BY subject",
            (class_name, day),
        ).fetchall()
    return render_template("diary.html", homework=rows, class_name=class_name, day=day)


HOOK_FIELDS = ("class_name", "subject", "title", "details", "date_set", "due_date")


def hook_error(status, message, fields=None):
    body = {"error": message}
    if fields:
        body["fields"] = fields
    return jsonify(body), status


@app.route("/hooks/homework", methods=["POST"])
def homework_hook():
    """Webhook for automations (e.g. Make): create a homework entry from JSON.

    Requires the header X-Hook-Token to match the HOOK_TOKEN environment variable.
    """
    expected = os.environ.get("HOOK_TOKEN")
    if not expected:
        return hook_error(503, "Webhook is disabled: HOOK_TOKEN is not set on the server.")
    supplied = request.headers.get("X-Hook-Token", "")
    if not hmac.compare_digest(supplied.encode(), expected.encode()):
        return hook_error(401, "Missing or wrong X-Hook-Token header.")

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return hook_error(400, "Body must be a JSON object.")
    wrong_type = [k for k in HOOK_FIELDS if payload.get(k) is not None and not isinstance(payload[k], str)]
    if wrong_type:
        return hook_error(400, "These fields must be text.", {k: "Must be text." for k in wrong_type})
    publish = payload.get("publish", False)
    if not isinstance(publish, bool):
        return hook_error(400, "publish must be true or false.")

    data, errors = validate_homework(payload)
    if errors:
        return hook_error(400, "Validation failed.", errors)

    status = "published" if publish else "draft"
    conn = db.get_db()
    cur = conn.execute(
        "INSERT INTO homework (class_name, subject, title, details, date_set, due_date, status) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (data["class_name"], data["subject"], data["title"],
         data["details"], data["date_set"], data["due_date"], status),
    )
    conn.commit()
    homework_id = cur.lastrowid
    reference = f"HW-{data['date_set'].replace('-', '')}-{homework_id:04d}"
    return jsonify({
        "id": homework_id,
        "reference": reference,
        "status": status,
        "class_name": data["class_name"],
        "date_set": data["date_set"],
        "diary_url": url_for("diary", class_name=data["class_name"], date=data["date_set"], _external=True),
    }), 201


@app.errorhandler(413)
def too_large(error):
    if request.path.startswith("/hooks/"):
        return hook_error(413, "Request body is too large (16 KB maximum).")
    return error


@app.route("/about")
def about():
    return "In this project I set up Git and an SSH key, created a GitHub repository called lowcode-project, and built a minimal Flask app with two routes, / and /about. I ran it in a virtual environment, installed Flask 3.0.3 from a pinned requirements.txt, and checked it in the browser. I also wrote a README and a .gitignore so the venv folder is not uploaded. I made mistakes along the way, including a typo in requirements.txt and a broken indent in app.py, and I fixed them by reading the error messages. The main thing I learned is that AI-generated code must be checked. A specific prompt gives better results than a vague one, and the README needed corrections to match my real commands. I also noticed that Flask is pinned but its dependencies are not, so pip freeze would make the setup more reproducible. Everything is committed and pushed to GitHub."


if __name__ == "__main__":
    # The development server; debug mode stays off.
    app.run(port=5000)
