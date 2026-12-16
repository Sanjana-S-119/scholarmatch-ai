"""ScholarMatch AI - Flask backend (SQLite database, session login)."""
import io
import json
import os
import re
import secrets
import sqlite3
import time
import urllib.request
import uuid
import zipfile
from datetime import date, datetime, timedelta
from functools import wraps

from flask import (Flask, abort, flash, g, jsonify, redirect, render_template,
                   request, send_file, send_from_directory, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

import seed_data
from i18n import LANGS, tr

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
UPLOAD_DIR = os.path.join(INSTANCE_DIR, "uploads")
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(INSTANCE_DIR, "scholarmatch.db"))
os.makedirs(UPLOAD_DIR, exist_ok=True)


def load_secret_key():
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    path = os.path.join(INSTANCE_DIR, "secret.key")
    if not os.path.exists(path):
        with open(path, "w") as f:
            f.write(secrets.token_hex(32))
    with open(path) as f:
        return f.read().strip()


app = Flask(__name__)
app.config.update(
    SECRET_KEY=load_secret_key(),
    MAX_CONTENT_LENGTH=6 * 1024 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),
)

ALLOWED_EXT = {"pdf": b"%PDF", "png": b"\x89PNG", "jpg": b"\xff\xd8", "jpeg": b"\xff\xd8"}
LEVELS = {"school": "School (Class 9-12)", "diploma": "Diploma", "ug": "Undergraduate (UG)", "pg": "Postgraduate (PG)"}
STREAMS = {"engineering": "Engineering / Technology", "arts_science": "Arts & Science", "medical": "Medical / Health",
           "management": "Management / Commerce", "law": "Law", "other": "Other"}
CATEGORIES = ["General", "OBC", "SC", "ST", "EWS", "Minority"]
STATES = ["Andhra Pradesh", "Bihar", "Delhi", "Gujarat", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra",
          "Odisha", "Punjab", "Rajasthan", "Tamil Nadu", "Telangana", "Uttar Pradesh", "West Bengal", "Other"]
STATUS_LABELS = {"saved": "Saved", "in_progress": "Application in progress", "applied": "Applied"}


# --------------------------------------------------------------------------- DB
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    with open(os.path.join(BASE_DIR, "schema.sql")) as f:
        db.executescript(f.read())
    if db.execute("SELECT COUNT(*) FROM scholarships").fetchone()[0] == 0:
        today = date.today()
        for s in seed_data.SCHOLARSHIPS:
            row = list(s)
            row[11] = (today + timedelta(days=row[11])).isoformat()
            portal = row[13]
            db.execute(
                """INSERT INTO scholarships (name, provider, kind, levels, streams, min_percentage, max_income,
                   categories, gender, states, amount, deadline, apply_url, portal, description, documents)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", row)
    db.commit()
    db.close()


def one(sql, args=()):
    return get_db().execute(sql, args).fetchone()


def many(sql, args=()):
    return get_db().execute(sql, args).fetchall()


def run(sql, args=()):
    db = get_db()
    cur = db.execute(sql, args)
    db.commit()
    return cur


# ---------------------------------------------------------------------- Helpers
def current_user():
    uid = session.get("uid")
    if not uid:
        return None
    if "user" not in g:
        g.user = one("SELECT * FROM users WHERE id = ?", (uid,))
        if g.user is None:
            session.clear()
    return g.user


def login_required(view):
    @wraps(view)
    def wrapped(*a, **kw):
        if not current_user():
            flash("Please log in to continue.", "info")
            return redirect(url_for("login", next=request.path))
        return view(*a, **kw)
    return wrapped


def safe_next(target):
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return url_for("dashboard")


def get_profile(uid):
    return one("SELECT * FROM profiles WHERE user_id = ?", (uid,))


REQUIRED_PROFILE = ["education_level", "stream", "percentage", "family_income", "category", "gender", "state"]


def profile_complete(p):
    return bool(p) and all(p[k] not in (None, "") for k in REQUIRED_PROFILE)


def profile_percent(p):
    if not p:
        return 0
    return int(100 * sum(1 for k in REQUIRED_PROFILE if p[k] not in (None, "")) / len(REQUIRED_PROFILE))


def money(v):
    s = str(int(v))
    if len(s) <= 3:
        return "Rs. " + s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return "Rs. " + ",".join(parts + [tail])


def days_left(deadline):
    return (date.fromisoformat(deadline) - date.today()).days


def evaluate(s, p):
    """Compare a scholarship's rules with a profile (dict-like). Returns plain-language checks."""
    checks = []

    def add(label, ok, text):
        checks.append({"label": label, "ok": ok, "text": text})

    levels = s["levels"].split(",")
    ok = p["education_level"] in levels
    names = ", ".join(LEVELS[l].split(" (")[0] for l in levels)
    add("Education level", ok, f"For {names} students. You are in {LEVELS.get(p['education_level'], '-').split(' (')[0]}.")

    if s["streams"] != "ALL":
        allowed = s["streams"].split(",")
        ok = p["stream"] in allowed
        add("Course stream", ok, "Open to " + ", ".join(STREAMS[a].split(" /")[0] for a in allowed) + " courses.")
    if s["min_percentage"]:
        ok = float(p["percentage"]) >= s["min_percentage"]
        add("Marks", ok, f"Needs at least {s['min_percentage']:g}%. You have {float(p['percentage']):g}%.")
    if s["max_income"]:
        ok = int(p["family_income"]) <= s["max_income"]
        add("Family income", ok, f"Family income must be up to {money(s['max_income'])} a year. Yours is {money(p['family_income'])}.")
    if s["categories"] != "ALL":
        allowed = s["categories"].split(",")
        ok = p["category"] in allowed
        add("Category", ok, "Only for " + " / ".join(allowed) + f" students. You selected {p['category']}.")
    if s["gender"] != "any":
        ok = p["gender"] == s["gender"]
        add("Gender", ok, f"Only for {s['gender']} students.")
    if s["states"] != "ALL":
        allowed = s["states"].split(",")
        ok = p["state"] in allowed
        add("State", ok, "Only for students of " + ", ".join(allowed) + f". Your state: {p['state']}.")

    passed = sum(1 for c in checks if c["ok"])
    return {"eligible": passed == len(checks), "score": int(100 * passed / len(checks)), "checks": checks,
            "failed": [c for c in checks if not c["ok"]]}


def active_scholarships():
    today = date.today().isoformat()
    return many("SELECT * FROM scholarships WHERE deadline >= ? ORDER BY deadline", (today,))


def user_documents(uid):
    return {d["doc_type"]: d for d in many("SELECT * FROM documents WHERE user_id = ?", (uid,))}


def notifications_for(user):
    notes = []
    if not user:
        return notes
    p = get_profile(user["id"])
    if not profile_complete(p):
        notes.append({"icon": "📝", "text": "Complete your profile to get personalised scholarship matches.",
                      "link": url_for("profile")})
    for a in many("""SELECT s.id, s.name, s.deadline, a.status FROM applications a
                     JOIN scholarships s ON s.id = a.scholarship_id
                     WHERE a.user_id = ? AND a.status != 'applied'""", (user["id"],)):
        d = days_left(a["deadline"])
        if 0 <= d <= 14:
            when = "today" if d == 0 else f"in {d} day{'s' if d != 1 else ''}"
            notes.append({"icon": "⏰", "text": f"{a['name']} closes {when}.", "link": url_for("scholarship", sid=a["id"])})
    return notes


# ------------------------------------------------------------ Security plumbing
@app.before_request
def csrf_protect():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    if request.method == "POST":
        token = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token", "")
        if not secrets.compare_digest(token, session["csrf"]):
            abort(400, "Invalid or missing security token. Please refresh the page and try again.")


@app.after_request
def security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "same-origin"
    return resp


@app.context_processor
def inject_globals():
    user = current_user()
    lang = session.get("lang", user["language"] if user else "en")
    notes = notifications_for(user) if user else []
    return {"user": user, "lang": lang, "LANGS": LANGS, "t": lambda k: tr(k, lang),
            "csrf_token": lambda: session.get("csrf", ""), "money": money, "days_left": days_left,
            "notes": notes, "LEVELS": LEVELS, "STREAMS": STREAMS, "STATUS_LABELS": STATUS_LABELS}


@app.errorhandler(400)
@app.errorhandler(404)
@app.errorhandler(413)
def handle_errors(e):
    msg = {413: "That file is too large (maximum 5 MB)."}.get(getattr(e, "code", 0), getattr(e, "description", "Something went wrong."))
    if request.path.startswith("/api/"):
        return jsonify({"error": msg}), getattr(e, "code", 400)
    return render_template("error.html", code=getattr(e, "code", 400), message=msg), getattr(e, "code", 400)


# ------------------------------------------------------------------ Public pages
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/lang/<code>")
def set_language(code):
    if code in LANGS:
        session["lang"] = code
        if current_user():
            run("UPDATE users SET language = ? WHERE id = ?", (code, session["uid"]))
    return redirect(request.referrer or url_for("index"))


# ------------------------------------------------------------------------- Auth
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_attempts = {}


def too_many_attempts(key):
    now = time.time()
    _attempts[key] = [t for t in _attempts.get(key, []) if now - t < 300]
    return len(_attempts[key]) >= 5


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user():
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        pw = request.form.get("password", "")
        pw2 = request.form.get("confirm", "")
        errors = []
        if len(name) < 2:
            errors.append("Please enter your name.")
        if not EMAIL_RE.match(email):
            errors.append("Please enter a valid email address.")
        if len(pw) < 8 or not re.search(r"[A-Za-z]", pw) or not re.search(r"\d", pw):
            errors.append("Password must be at least 8 characters and include a letter and a number.")
        if pw != pw2:
            errors.append("Passwords do not match.")
        if not errors and one("SELECT id FROM users WHERE email = ?", (email,)):
            errors.append("An account with this email already exists. Try logging in.")
        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("register.html", form=request.form), 400
        cur = run("INSERT INTO users (name, email, password_hash, language) VALUES (?,?,?,?)",
                  (name, email, generate_password_hash(pw), session.get("lang", "en")))
        csrf = session.get("csrf")
        session.clear()
        session["csrf"], session["uid"], session.permanent = csrf, cur.lastrowid, True
        flash("Account created! Now complete your profile so we can match scholarships for you.", "success")
        return redirect(url_for("profile"))
    return render_template("register.html", form={})


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user():
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        key = f"{request.remote_addr}|{email}"
        if too_many_attempts(key):
            flash("Too many failed attempts. Please wait 5 minutes and try again.", "error")
            return render_template("login.html", form=request.form), 429
        u = one("SELECT * FROM users WHERE email = ?", (email,))
        if u and check_password_hash(u["password_hash"], request.form.get("password", "")):
            _attempts.pop(key, None)
            csrf, lang = session.get("csrf"), u["language"]
            session.clear()
            session.update(csrf=csrf, uid=u["id"], lang=lang)
            session.permanent = True
            return redirect(safe_next(request.args.get("next")))
        _attempts.setdefault(key, []).append(time.time())
        flash("Incorrect email or password.", "error")
        return render_template("login.html", form=request.form), 401
    return render_template("login.html", form={})


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


# ----------------------------------------------------------------------- Profile
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    uid = session["uid"]
    if request.method == "POST":
        f = request.form
        errors = []
        try:
            pct = float(f.get("percentage", ""))
            if not 0 <= pct <= 100:
                raise ValueError
        except ValueError:
            errors.append("Marks / percentage must be a number between 0 and 100.")
            pct = None
        try:
            income = int(f.get("family_income", ""))
            if income < 0:
                raise ValueError
        except ValueError:
            errors.append("Annual family income must be a whole number (in rupees).")
            income = None
        if f.get("education_level") not in LEVELS:
            errors.append("Please choose your education level.")
        if f.get("stream") not in STREAMS:
            errors.append("Please choose your course stream.")
        if f.get("category") not in CATEGORIES:
            errors.append("Please choose your category.")
        if f.get("gender") not in ("female", "male", "other"):
            errors.append("Please choose your gender.")
        if f.get("state") not in STATES:
            errors.append("Please choose your state.")
        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("profile.html", p=f, STATES=STATES, CATEGORIES=CATEGORIES), 400
        vals = (f.get("phone", "").strip()[:20], f.get("dob", ""), f["gender"], f["state"], f["category"],
                f["education_level"], f["stream"], f.get("course", "").strip()[:80], f.get("institution", "").strip()[:120],
                f.get("year_of_study", "")[:20], pct, income)
        run("""INSERT INTO profiles (user_id, phone, dob, gender, state, category, education_level, stream, course,
               institution, year_of_study, percentage, family_income) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(user_id) DO UPDATE SET phone=excluded.phone, dob=excluded.dob, gender=excluded.gender,
               state=excluded.state, category=excluded.category, education_level=excluded.education_level,
               stream=excluded.stream, course=excluded.course, institution=excluded.institution,
               year_of_study=excluded.year_of_study, percentage=excluded.percentage,
               family_income=excluded.family_income""", (uid,) + vals)
        name = f.get("name", "").strip()
        if len(name) >= 2:
            run("UPDATE users SET name = ? WHERE id = ?", (name[:80], uid))
        flash("Profile saved. Your matches are updated!", "success")
        return redirect(url_for("dashboard"))
    return render_template("profile.html", p=dict(get_profile(uid) or {}), STATES=STATES, CATEGORIES=CATEGORIES)


# -------------------------------------------------------------------- Dashboard
@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    p = get_profile(user["id"])
    complete = profile_complete(p)
    matches = []
    if complete:
        for s in active_scholarships():
            ev = evaluate(s, p)
            if ev["eligible"]:
                matches.append({"s": s, "ev": ev})
    saved = many("""SELECT s.*, a.status FROM applications a JOIN scholarships s ON s.id = a.scholarship_id
                    WHERE a.user_id = ? ORDER BY s.deadline""", (user["id"],))
    docs = user_documents(user["id"])
    upcoming = sorted(matches, key=lambda m: m["s"]["deadline"])[:4]
    return render_template("dashboard.html", p=p, complete=complete, percent=profile_percent(p), matches=matches,
                           top=matches[:3], upcoming=upcoming, saved=saved, doc_count=len(docs),
                           doc_total=len(seed_data.DOC_TYPES))


# ------------------------------------------------------------------ Scholarships
def guest_profile(args):
    try:
        prof = {"education_level": args["education_level"], "stream": args["stream"],
                "percentage": float(args["percentage"]), "family_income": int(args["family_income"]),
                "category": args["category"], "gender": args["gender"], "state": args["state"]}
    except (KeyError, ValueError):
        return None
    if prof["education_level"] not in LEVELS or prof["stream"] not in STREAMS:
        return None
    return prof


@app.route("/scholarships")
def scholarships():
    user = current_user()
    q = request.args.get("q", "").strip().lower()
    kind = request.args.get("kind", "")
    only = request.args.get("only") == "eligible"
    quick = guest_profile(request.args) if request.args.get("check") else None
    prof = quick
    if prof is None and user:
        p = get_profile(user["id"])
        prof = dict(p) if profile_complete(p) else None
    rows = []
    for s in active_scholarships():
        if q and q not in (s["name"] + s["provider"] + s["description"]).lower():
            continue
        if kind and s["kind"] != kind:
            continue
        ev = evaluate(s, prof) if prof else None
        if only and (not ev or not ev["eligible"]):
            continue
        rows.append({"s": s, "ev": ev})
    if prof:
        rows.sort(key=lambda r: (-(r["ev"]["score"]), r["s"]["deadline"]))
    tracked = {}
    if user:
        tracked = {a["scholarship_id"]: a["status"] for a in many("SELECT * FROM applications WHERE user_id = ?", (user["id"],))}
    return render_template("scholarships.html", rows=rows, q=request.args.get("q", ""), kind=kind, only=only,
                           has_profile=prof is not None, quick=bool(quick), tracked=tracked, args=request.args,
                           STATES=STATES, CATEGORIES=CATEGORIES)


def profile_for_view(user):
    if user:
        p = get_profile(user["id"])
        if profile_complete(p):
            return dict(p)
    return guest_profile(request.args) if request.args.get("check") else None


@app.route("/scholarship/<int:sid>")
def scholarship(sid):
    s = one("SELECT * FROM scholarships WHERE id = ?", (sid,)) or abort(404, "Scholarship not found.")
    user = current_user()
    prof = profile_for_view(user)
    ev = evaluate(s, prof) if prof else None
    status = None
    if user:
        a = one("SELECT status FROM applications WHERE user_id = ? AND scholarship_id = ?", (user["id"], sid))
        status = a["status"] if a else None
    return render_template("scholarship.html", s=s, ev=ev, status=status, docs_needed=s["documents"].split(","),
                           steps=seed_data.steps_for(s["portal"]), open_chat=True)


@app.route("/scholarship/<int:sid>/track", methods=["POST"])
@login_required
def track(sid):
    one("SELECT id FROM scholarships WHERE id = ?", (sid,)) or abort(404)
    status = request.form.get("status", "")
    if status == "remove":
        run("DELETE FROM applications WHERE user_id = ? AND scholarship_id = ?", (session["uid"], sid))
        flash("Removed from your list.", "info")
    elif status in STATUS_LABELS:
        run("""INSERT INTO applications (user_id, scholarship_id, status) VALUES (?,?,?)
               ON CONFLICT(user_id, scholarship_id) DO UPDATE SET status=excluded.status, updated_at=CURRENT_TIMESTAMP""",
            (session["uid"], sid, status))
        flash(f"Marked as: {STATUS_LABELS[status]}.", "success")
    return redirect(request.referrer or url_for("applications"))


@app.route("/applications")
@login_required
def applications():
    rows = many("""SELECT s.*, a.status FROM applications a JOIN scholarships s ON s.id = a.scholarship_id
                   WHERE a.user_id = ? ORDER BY s.deadline""", (session["uid"],))
    return render_template("applications.html", rows=rows)


# -------------------------------------------------------------------- Apply kit
@app.route("/apply/<int:sid>")
def apply_kit(sid):
    s = one("SELECT * FROM scholarships WHERE id = ?", (sid,)) or abort(404, "Scholarship not found.")
    user = current_user()
    needed = s["documents"].split(",")
    docs = user_documents(user["id"]) if user else {}
    return render_template("apply.html", s=s, needed=needed, docs=docs, steps=seed_data.steps_for(s["portal"]),
                           have=sum(1 for n in needed if n in docs), open_chat=True)


@app.route("/apply/<int:sid>/go", methods=["POST"])
def apply_go(sid):
    s = one("SELECT * FROM scholarships WHERE id = ?", (sid,)) or abort(404)
    if current_user():
        run("""INSERT INTO applications (user_id, scholarship_id, status) VALUES (?,?,'in_progress')
               ON CONFLICT(user_id, scholarship_id) DO UPDATE SET status =
               CASE WHEN status = 'applied' THEN 'applied' ELSE 'in_progress' END, updated_at=CURRENT_TIMESTAMP""",
            (session["uid"], sid))
    return redirect(s["apply_url"])


@app.route("/apply/<int:sid>/documents.zip")
@login_required
def apply_zip(sid):
    s = one("SELECT * FROM scholarships WHERE id = ?", (sid,)) or abort(404)
    docs = user_documents(session["uid"])
    buf = io.BytesIO()
    count = 0
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for i, need in enumerate(s["documents"].split(","), 1):
            d = docs.get(need)
            if d:
                ext = d["stored_name"].rsplit(".", 1)[-1]
                clean = re.sub(r"[^A-Za-z0-9]+", "_", need).strip("_")
                z.write(os.path.join(UPLOAD_DIR, str(session["uid"]), d["stored_name"]), f"{i:02d}_{clean}.{ext}")
                count += 1
    if not count:
        flash("Upload documents to your vault first, then download the kit.", "info")
        return redirect(url_for("apply_kit", sid=sid))
    buf.seek(0)
    return send_file(buf, mimetype="application/zip", as_attachment=True, download_name="scholarship_documents.zip")


# ------------------------------------------------------------------------ Vault
@app.route("/vault")
@login_required
def vault():
    return render_template("vault.html", docs=user_documents(session["uid"]), DOC_TYPES=seed_data.DOC_TYPES)


@app.route("/vault/upload", methods=["POST"])
@login_required
def vault_upload():
    doc_type = request.form.get("doc_type", "")
    file = request.files.get("file")
    back = safe_next(request.form.get("next")) if request.form.get("next") else url_for("vault")
    if doc_type not in seed_data.DOC_TYPES or not file or not file.filename:
        flash("Choose a document type and a file.", "error")
        return redirect(back)
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    head = file.stream.read(8)
    file.stream.seek(0)
    if ext not in ALLOWED_EXT or not head.startswith(ALLOWED_EXT[ext]):
        flash("Only genuine PDF, JPG or PNG files are allowed.", "error")
        return redirect(back)
    data = file.stream.read()
    if len(data) > 5 * 1024 * 1024:
        flash("File is too large (maximum 5 MB).", "error")
        return redirect(back)
    folder = os.path.join(UPLOAD_DIR, str(session["uid"]))
    os.makedirs(folder, exist_ok=True)
    stored = f"{uuid.uuid4().hex}.{ext}"
    with open(os.path.join(folder, stored), "wb") as fh:
        fh.write(data)
    old = one("SELECT * FROM documents WHERE user_id = ? AND doc_type = ?", (session["uid"], doc_type))
    if old:
        try:
            os.remove(os.path.join(folder, old["stored_name"]))
        except OSError:
            pass
        run("DELETE FROM documents WHERE id = ?", (old["id"],))
    original = re.sub(r"[^\w.\- ]", "_", os.path.basename(file.filename))[:120]
    run("INSERT INTO documents (user_id, doc_type, original_name, stored_name, size) VALUES (?,?,?,?,?)",
        (session["uid"], doc_type, original, stored, len(data)))
    flash(f"{doc_type} saved to your vault.", "success")
    return redirect(back)


@app.route("/vault/<int:did>/download")
@login_required
def vault_download(did):
    d = one("SELECT * FROM documents WHERE id = ? AND user_id = ?", (did, session["uid"])) or abort(404, "Document not found.")
    return send_from_directory(os.path.join(UPLOAD_DIR, str(session["uid"])), d["stored_name"],
                               as_attachment=True, download_name=d["original_name"])


@app.route("/vault/<int:did>/delete", methods=["POST"])
@login_required
def vault_delete(did):
    d = one("SELECT * FROM documents WHERE id = ? AND user_id = ?", (did, session["uid"])) or abort(404)
    try:
        os.remove(os.path.join(UPLOAD_DIR, str(session["uid"]), d["stored_name"]))
    except OSError:
        pass
    run("DELETE FROM documents WHERE id = ?", (did,))
    flash(f"{d['doc_type']} deleted from your vault.", "info")
    return redirect(url_for("vault"))


# ---------------------------------------------------------------------- Chatbot
KW = {
    "docs": ["document", "docs", "checklist", "certificate", "ஆவண", "दस्तावेज"],
    "elig": ["eligib", "eligible", "qualify", "match", "தகுதி", "पात्र"],
    "deadline": ["deadline", "last date", "closing", "due", "கடைசி", "अंतिम"],
    "apply": ["apply", "application", "how to", "steps", "விண்ணப்ப", "आवेदन"],
    "vault": ["vault", "upload", "safe", "secure"],
    "hi": ["hello", "hi", "hey", "vanakkam", "வணக்கம்", "नमस्ते"],
}


def has(msg, key):
    return any(k in msg for k in KW[key])


def find_scholarship(msg):
    best, score = None, 0
    for s in many("SELECT * FROM scholarships"):
        words = [w for w in re.findall(r"[a-z]{4,}", s["name"].lower()) if w not in ("scholarship", "scheme", "students", "college")]
        hit = sum(1 for w in words if w in msg)
        if hit > score:
            best, score = s, hit
    return best if score else None


def llm_reply(message, history, user, prof):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        return None
    lang = {"en": "English", "ta": "Tamil", "hi": "Hindi"}.get(session.get("lang", "en"), "English")
    catalog = "\n".join(f"- {s['name']} ({s['provider']}): {s['amount']}; deadline {s['deadline']}; docs: {s['documents']}"
                        for s in active_scholarships())
    system = (f"You are the ScholarMatch AI assistant helping Indian students with scholarships. Reply in {lang}, "
              "briefly and in simple words. Only use the scholarship catalogue below; if unsure, say so and tell the "
              "student to verify on the official portal. Never invent deadlines or amounts.\n"
              f"Student profile: {json.dumps(dict(prof)) if prof else 'not completed'}\nCatalogue:\n{catalog}")
    body = json.dumps({"model": os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5"), "max_tokens": 500,
                       "system": system, "messages": history + [{"role": "user", "content": message}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, headers={
        "content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.load(r)
        return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text") or None
    except Exception:
        return None


def rule_reply(msg, user, prof):
    s = find_scholarship(msg)
    if s:
        d = days_left(s["deadline"])
        out = (f"**{s['name']}** by {s['provider']}.\nBenefit: {s['amount']}.\nLast date: {s['deadline']} ({d} days left).\n")
        if prof:
            ev = evaluate(s, prof)
            out += "You look eligible for this one. ✅\n" if ev["eligible"] else \
                "You may not be eligible yet: " + "; ".join(c["text"] for c in ev["failed"]) + "\n"
        if has(msg, "docs"):
            out += "Documents needed: " + ", ".join(s["documents"].split(",")) + "."
        else:
            out += f"Ask me about its documents, or open it here: /scholarship/{s['id']}"
        return out
    if has(msg, "deadline"):
        rows = active_scholarships()[:4]
        return "Closing soonest:\n" + "\n".join(f"• {r['name']} – {r['deadline']} ({days_left(r['deadline'])} days)" for r in rows)
    if has(msg, "elig"):
        if not prof:
            return "Complete your profile (education, marks, income, category) and I will match scholarships for you. You can also use the quick eligibility check on the Scholarships page without logging in."
        m = [s for s in active_scholarships() if evaluate(s, prof)["eligible"]]
        if not m:
            return "I could not find a full match right now. Open Scholarships to see which rule is stopping each one."
        return f"You match {len(m)} scholarship(s):\n" + "\n".join(f"• {s['name']} ({s['amount']})" for s in m[:5])
    if has(msg, "docs"):
        return ("Most scholarships ask for: Aadhaar Card, Income Certificate, Community Certificate (if applicable), latest "
                "Marksheet, Bank Passbook, Passport-size Photo and College ID / Bonafide. Tell me a scholarship name for its exact checklist.")
    if has(msg, "vault"):
        return "Your Document Vault keeps each document in a private folder only you can open. Upload once, then download a ready kit for any scholarship from its Apply page."
    if has(msg, "apply"):
        return ("Steps: 1) check eligibility, 2) collect the document checklist, 3) open the official portal from the Apply page, "
                "4) fill in details and upload, 5) submit and save the acknowledgement number. Applying also works without the vault.")
    if has(msg, "hi"):
        return "Hello! 👋 I can help with eligibility, document checklists, deadlines and how to apply. What would you like to know?"
    return ("I can help with eligibility, documents, deadlines and application steps. Try: “Which scholarships am I eligible for?”, "
            "“What documents for Kotak Kanya?” or “Which deadlines are close?”")


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()[:500]
    if not message:
        return jsonify({"error": "Please type a question."}), 400
    user = current_user()
    p = get_profile(user["id"]) if user else None
    prof = dict(p) if profile_complete(p) else None
    history = [h for h in (data.get("history") or [])[-6:]
               if isinstance(h, dict) and h.get("role") in ("user", "assistant") and isinstance(h.get("content"), str)]
    reply = llm_reply(message, history, user, prof) or rule_reply(message.lower(), user, prof)
    return jsonify({"reply": reply})


init_db()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=int(os.environ.get("PORT", 5000)))
