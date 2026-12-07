# ReviewPulse: Review & Reputation Manager

A web app that helps restaurants and clinics track their customer reviews, spot unhappy customers early, reply quickly, and see what customers complain about every week.

**Built with:** Python (Flask), MySQL, HTML/CSS. No frameworks or advanced tools.

---

## What version 1 does

| Feature | How it works |
|---|---|
| Sign up / login | Each business gets its own account. Passwords are hashed. |
| Add reviews | Paste one review, or import many from a CSV file. |
| Sentiment detection | Every review is marked positive / neutral / negative using the star rating plus VADER (a simple word-based library). |
| Complaint category | Keywords sort each review into Food, Wait Time, Staff, Cleanliness, Price, Doctor, Ambience. |
| Negative-review alerts | An email is sent to the owner when a bad review comes in (or printed in the terminal if email isn't set up). |
| Reply drafts | A ready-made, polite reply based on the mood and category. The owner edits and copies it. |
| Dashboard | Average rating, reply rate, star breakdown, and negative reviews still waiting for a reply. |
| Weekly report | Top complaints, top praise, rating change versus last period, most serious reviews. Printable as PDF. |

---

## Setup (about 10 minutes)

**1. Install Python packages**
```
pip install -r requirements.txt
```

**2. Create the database**
Open a terminal in this folder and run:
```
mysql -u root -p < schema.sql
```
(Or open `schema.sql` in MySQL Workbench and run it.)

**3. Edit `config.py`**
Put your MySQL password in `DB_CONFIG`, and change `SECRET_KEY` to any random text.

**4. Run the app**
```
python app.py
```
Open http://127.0.0.1:5000, create an account, go to **Add reviews**, and import `sample_reviews.csv` to see everything working.

**Optional: email alerts with Gmail.** Turn on 2-step verification in your Google account, create an *App Password*, and put your Gmail and that app password in `config.py`.

---

## Project structure

```
review-manager/
├── app.py            # All web pages and routes (Flask)
├── db.py             # MySQL helper functions
├── analyzer.py       # Sentiment + category detection
├── replies.py        # Reply draft templates
├── alerts.py         # Email alerts for negative reviews
├── config.py         # Your settings (DB password, email)
├── schema.sql        # Database tables
├── sample_reviews.csv
├── templates/        # HTML pages (Jinja templates)
└── static/style.css  # All styling
```

---

## Full roadmap

### Phase 1: Core app ✅ (this code)
Manual/CSV review entry, sentiment, categories, reply drafts, alerts, dashboard, report.
**Your job now:** run it, read every file, and change things so you understand it all. Add your own keywords in `analyzer.py` and your own reply templates in `replies.py`.

### Phase 2: Make it feel like a real product (2–3 weeks)
- **Automatic weekly email report.** Write `weekly_report.py` that builds the report and emails it, then run it every Monday with Windows Task Scheduler or Linux `cron`. No new tech needed.
- **Charts.** Add Chart.js (one `<script>` line) for a rating-over-time line chart.
- **Search** reviews by keyword, and **export** to Excel/CSV.
- **Multiple branches.** Add a `branches` table so a restaurant chain can compare its outlets.
- **Forgot password** via email.
- **Hindi/Hinglish keywords.** Reviews in India often say "khana thanda tha"; add those words to your category lists.

### Phase 3: Automatic review fetching (the big upgrade)
- **Google Places API** (easiest): gives the 5 most recent reviews for any business, with just an API key. Good for demos and the dashboard.
- **Google Business Profile API** (full access): gets all reviews and lets you **post replies directly to Google**. It needs the business owner to log in with Google (OAuth) and Google must approve your project, so do this once you have real users.
- Run the fetch every hour with a scheduler so new reviews appear on their own.

### Phase 4: Smarter AI (optional)
- Replace template replies with AI replies (Gemini or OpenAI API: just one HTTP request with the review text). Keep templates as a backup.
- AI summaries: "This week, 4 people said the AC wasn't working."
- Detect fake/spam reviews (many reviews from new accounts on the same day).

### Phase 5: Turn it into a startup
- **WhatsApp alerts** instead of email (Twilio or WhatsApp Business API). Indian owners check WhatsApp, not email.
- **Get more good reviews:** a QR code on each table/reception that takes happy customers straight to the Google review page. This is often what owners will pay for most.
- **Competitor tracking:** compare your rating with 3 nearby competitors.
- **Payments:** Razorpay subscriptions (₹499 / ₹999 / ₹1499 plans).
- **Deploy online:** PythonAnywhere or Render (both have free tiers and support Flask + MySQL).

---

## How to get your first customers

1. Pick 10 restaurants/clinics near your college with **many reviews and few replies** on Google Maps.
2. Import their public reviews into ReviewPulse and print the weekly report.
3. Walk in and show the owner: "Here's what your customers complained about this month." That printout is your sales pitch.
4. Offer one free month, then charge. Even 3 paying businesses is a strong story for interviews and incubators.

---

## Resume bullet ideas

- Built **ReviewPulse**, a review management web app (Flask, MySQL) that detects negative reviews, drafts replies, and generates weekly complaint reports for local businesses.
- Implemented sentiment analysis (VADER + rating rules) and keyword-based complaint categorisation across 7 business categories.
- Piloted with *N* local restaurants/clinics; helped reduce reply time from *X* days to *Y* hours. *(fill in real numbers once you have users)*
