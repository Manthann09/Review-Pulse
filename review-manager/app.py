"""
ReviewPulse - Review & Reputation Manager (Version 1)
Run:  python app.py   then open http://127.0.0.1:5000
"""
import csv
import io
from datetime import date, timedelta
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

import config
from db import query_all, query_one, execute
from analyzer import get_sentiment, get_category
from replies import draft_reply
from alerts import send_negative_alert

app = Flask(__name__)
app.secret_key = config.SECRET_KEY


# ---------- helpers ----------

def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper


def current_user():
    return query_one("SELECT * FROM users WHERE id = %s", (session["user_id"],))


def save_review(user, name, rating, text, review_date, source="Google"):
    """Analyse a review, store it, and alert the owner if it's negative."""
    sentiment, score = get_sentiment(text, rating)
    category = get_category(text)
    execute(
        """INSERT INTO reviews (user_id, reviewer_name, rating, review_text, review_date,
                                source, sentiment, sentiment_score, category)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        (user["id"], name, rating, text, review_date, source, sentiment, score, category),
    )
    if sentiment == "negative":
        send_negative_alert(
            user["alert_email"] or user["email"], user["business_name"],
            {"reviewer_name": name, "rating": rating, "review_text": text, "category": category},
        )
    return sentiment


# ---------- sign up / login ----------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        if query_one("SELECT id FROM users WHERE email = %s", (email,)):
            flash("An account with this email already exists.", "error")
            return redirect(url_for("register"))
        user_id = execute(
            """INSERT INTO users (business_name, business_type, email, password_hash, alert_email)
               VALUES (%s, %s, %s, %s, %s)""",
            (request.form["business_name"].strip(), request.form["business_type"], email,
             generate_password_hash(request.form["password"]), email),
        )
        session["user_id"] = user_id
        return redirect(url_for("dashboard"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = query_one("SELECT * FROM users WHERE email = %s",
                         (request.form["email"].strip().lower(),))
        if user and check_password_hash(user["password_hash"], request.form["password"]):
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))
        flash("Wrong email or password.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------- dashboard ----------

@app.route("/")
@login_required
def dashboard():
    user = current_user()
    uid = user["id"]
    stats = query_one(
        """SELECT COUNT(*) AS total,
                  ROUND(AVG(rating), 1) AS avg_rating,
                  SUM(sentiment = 'positive') AS positive,
                  SUM(sentiment = 'neutral')  AS neutral,
                  SUM(sentiment = 'negative') AS negative,
                  SUM(status = 'new' AND sentiment = 'negative') AS urgent,
                  SUM(status = 'replied') AS replied
           FROM reviews WHERE user_id = %s""", (uid,))
    for key in ("positive", "neutral", "negative", "urgent", "replied"):
        stats[key] = int(stats[key] or 0)
    stats["reply_rate"] = round(100 * stats["replied"] / stats["total"]) if stats["total"] else 0

    stars = query_all(
        "SELECT rating, COUNT(*) AS n FROM reviews WHERE user_id = %s GROUP BY rating", (uid,))
    star_counts = {s: 0 for s in range(5, 0, -1)}
    for row in stars:
        star_counts[row["rating"]] = row["n"]

    urgent = query_all(
        """SELECT * FROM reviews WHERE user_id = %s AND sentiment = 'negative' AND status = 'new'
           ORDER BY review_date DESC LIMIT 5""", (uid,))
    return render_template("dashboard.html", user=user, stats=stats,
                           star_counts=star_counts, urgent=urgent)


# ---------- reviews ----------

@app.route("/reviews")
@login_required
def reviews():
    user = current_user()
    sentiment = request.args.get("sentiment", "")
    status = request.args.get("status", "")
    sql = "SELECT * FROM reviews WHERE user_id = %s"
    params = [user["id"]]
    if sentiment:
        sql += " AND sentiment = %s"
        params.append(sentiment)
    if status:
        sql += " AND status = %s"
        params.append(status)
    sql += " ORDER BY review_date DESC, id DESC"
    rows = query_all(sql, tuple(params))
    return render_template("reviews.html", user=user, reviews=rows,
                           sentiment=sentiment, status=status)


@app.route("/reviews/add", methods=["GET", "POST"])
@login_required
def add_review():
    user = current_user()
    if request.method == "POST":
        result = save_review(
            user, request.form["reviewer_name"].strip(), int(request.form["rating"]),
            request.form["review_text"].strip(), request.form["review_date"],
            request.form.get("source", "Google"),
        )
        flash(f"Review saved. Detected as {result}.", "success")
        return redirect(url_for("reviews"))
    return render_template("add_review.html", user=user, today=date.today().isoformat())


@app.route("/reviews/import", methods=["POST"])
@login_required
def import_reviews():
    """Upload a CSV with columns: reviewer_name, rating, review_text, review_date"""
    user = current_user()
    file = request.files.get("csv_file")
    if not file or not file.filename.endswith(".csv"):
        flash("Please choose a .csv file.", "error")
        return redirect(url_for("add_review"))

    reader = csv.DictReader(io.StringIO(file.read().decode("utf-8-sig")))
    added, skipped = 0, 0
    for row in reader:
        try:
            save_review(user, row["reviewer_name"].strip(), int(row["rating"]),
                        row["review_text"].strip(), row["review_date"].strip(),
                        row.get("source") or "Google")
            added += 1
        except (KeyError, ValueError):
            skipped += 1
    flash(f"Imported {added} reviews." + (f" Skipped {skipped} bad rows." if skipped else ""),
          "success")
    return redirect(url_for("reviews"))


@app.route("/reviews/<int:review_id>/reply", methods=["GET", "POST"])
@login_required
def reply(review_id):
    user = current_user()
    review = query_one("SELECT * FROM reviews WHERE id = %s AND user_id = %s",
                       (review_id, user["id"]))
    if not review:
        flash("Review not found.", "error")
        return redirect(url_for("reviews"))

    if request.method == "POST":
        execute("UPDATE reviews SET reply_text = %s, status = 'replied' WHERE id = %s",
                (request.form["reply_text"].strip(), review_id))
        flash("Reply saved. Now paste it on Google Maps.", "success")
        return redirect(url_for("reviews"))

    draft = review["reply_text"] or draft_reply(
        review["reviewer_name"], review["sentiment"], review["category"], user["business_name"])
    return render_template("reply.html", user=user, review=review, draft=draft)


@app.route("/reviews/<int:review_id>/delete", methods=["POST"])
@login_required
def delete_review(review_id):
    execute("DELETE FROM reviews WHERE id = %s AND user_id = %s",
            (review_id, session["user_id"]))
    flash("Review deleted.", "success")
    return redirect(url_for("reviews"))


# ---------- weekly report ----------

@app.route("/report")
@login_required
def report():
    user = current_user()
    uid = user["id"]
    days = int(request.args.get("days", 7))
    start = date.today() - timedelta(days=days)

    summary = query_one(
        """SELECT COUNT(*) AS total, ROUND(AVG(rating), 1) AS avg_rating,
                  SUM(sentiment = 'negative') AS negative
           FROM reviews WHERE user_id = %s AND review_date >= %s""", (uid, start))
    summary["negative"] = int(summary["negative"] or 0)

    previous = query_one(
        """SELECT ROUND(AVG(rating), 1) AS avg_rating FROM reviews
           WHERE user_id = %s AND review_date >= %s AND review_date < %s""",
        (uid, start - timedelta(days=days), start))

    complaints = query_all(
        """SELECT category, COUNT(*) AS n FROM reviews
           WHERE user_id = %s AND review_date >= %s AND sentiment = 'negative'
           GROUP BY category ORDER BY n DESC""", (uid, start))
    praise = query_all(
        """SELECT category, COUNT(*) AS n FROM reviews
           WHERE user_id = %s AND review_date >= %s AND sentiment = 'positive'
           GROUP BY category ORDER BY n DESC""", (uid, start))
    worst = query_all(
        """SELECT * FROM reviews WHERE user_id = %s AND review_date >= %s
           AND sentiment = 'negative' ORDER BY sentiment_score ASC LIMIT 3""", (uid, start))

    return render_template("report.html", user=user, days=days, start=start,
                           summary=summary, previous=previous, complaints=complaints,
                           praise=praise, worst=worst)


# ---------- settings ----------

@app.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    user = current_user()
    if request.method == "POST":
        execute("UPDATE users SET business_name = %s, business_type = %s, alert_email = %s WHERE id = %s",
                (request.form["business_name"].strip(), request.form["business_type"],
                 request.form["alert_email"].strip(), user["id"]))
        flash("Settings saved.", "success")
        return redirect(url_for("settings"))
    return render_template("settings.html", user=user)


if __name__ == "__main__":
    app.run(debug=True)
