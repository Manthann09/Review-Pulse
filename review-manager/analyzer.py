"""
Review analysis: sentiment + complaint category.

Sentiment uses VADER, a simple rule-based library (no machine learning
training needed). We combine it with the star rating, because a 1-star
review is negative even if the words sound polite.
"""
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_vader = SentimentIntensityAnalyzer()

# Keyword lists for each category. Add your own words over time!
CATEGORIES = {
    "Food & Taste": ["food", "taste", "tasty", "bland", "cold", "stale", "spicy",
                     "salty", "delicious", "dish", "biryani", "pizza", "quantity", "portion"],
    "Wait Time":    ["wait", "waiting", "late", "slow", "delay", "hour", "queue",
                     "minutes", "appointment", "took forever"],
    "Staff & Service": ["staff", "rude", "service", "waiter", "behaviour", "behavior",
                        "polite", "friendly", "receptionist", "manager", "attitude", "nurse"],
    "Cleanliness":  ["dirty", "clean", "hygiene", "unhygienic", "smell", "washroom",
                     "toilet", "cockroach", "dust"],
    "Price":        ["price", "expensive", "costly", "overpriced", "bill", "charge",
                     "charged", "money", "fees", "cheap", "worth"],
    "Doctor & Treatment": ["doctor", "treatment", "diagnosis", "medicine", "prescription",
                           "consultation", "checkup", "dr."],
    "Ambience":     ["ambience", "ambiance", "music", "noisy", "seating", "parking",
                     "crowded", "decor", "ac "],
}


def get_sentiment(text, rating):
    """Return (label, score). label is positive / neutral / negative."""
    score = _vader.polarity_scores(text or "")["compound"]   # -1 .. +1
    rating = int(rating)

    if rating <= 2:
        label = "negative"
    elif rating == 3:
        # 3 stars: let the words decide
        label = "negative" if score <= -0.3 else "neutral"
    else:
        # 4-5 stars: happy customer, unless the words are clearly unhappy
        label = "neutral" if score <= -0.4 else "positive"
    return label, round(score, 3)


def get_category(text):
    """Pick the category whose keywords appear most often in the review."""
    text = (text or "").lower()
    best, best_hits = "General", 0
    for category, words in CATEGORIES.items():
        hits = sum(text.count(w) for w in words)
        if hits > best_hits:
            best, best_hits = category, hits
    return best
