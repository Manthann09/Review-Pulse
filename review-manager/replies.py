"""
Reply drafts built from templates (no AI needed for version 1).
The owner can edit the draft before saving it.
Later (Phase 3 of the roadmap) you can swap this for an AI-generated reply.
"""
import random

OPENERS = {
    "positive": [
        "Thank you so much, {name}!",
        "Hi {name}, thank you for the lovely review!",
        "{name}, we're thrilled to hear this!",
    ],
    "neutral": [
        "Hi {name}, thank you for your feedback.",
        "Thanks for taking the time to review us, {name}.",
    ],
    "negative": [
        "Hi {name}, we're really sorry about your experience.",
        "{name}, thank you for telling us, and we apologise.",
    ],
}

# What to say for each category, depending on the mood of the review
MIDDLE = {
    "positive": {
        "Food & Taste": "We're glad you enjoyed the food; our kitchen team will be happy to hear it.",
        "Staff & Service": "Our team works hard to look after every guest, and your words mean a lot to them.",
        "Doctor & Treatment": "We're glad the consultation helped, and we wish you good health.",
        "General": "It means a lot to our whole team.",
    },
    "neutral": {
        "General": "We'd love to know what would make your next visit a 5-star one.",
    },
    "negative": {
        "Food & Taste": "This is not the standard we aim for, and I've shared your feedback with our kitchen team.",
        "Wait Time": "Long waits are frustrating, and we're working on reducing them during busy hours.",
        "Staff & Service": "This is not how we want anyone to be treated. I'm personally looking into it with the team.",
        "Cleanliness": "Hygiene is our top priority, and we've raised this with our housekeeping staff right away.",
        "Price": "We'd like to understand the billing concern better and make it right.",
        "Doctor & Treatment": "Your health matters to us, and we'd like to understand what went wrong.",
        "Ambience": "We're taking your comments on board to make the space more comfortable.",
        "General": "We take every piece of feedback seriously.",
    },
}

CLOSERS = {
    "positive": "We look forward to seeing you again soon! - Team {business}",
    "neutral": "Hope to see you again. - Team {business}",
    "negative": "Please contact us directly so we can make this right. - Team {business}",
}


def draft_reply(name, sentiment, category, business):
    first_name = (name or "there").split()[0]
    opener = random.choice(OPENERS[sentiment]).format(name=first_name)
    options = MIDDLE[sentiment]
    middle = options.get(category, options["General"])
    closer = CLOSERS[sentiment].format(business=business)
    return f"{opener} {middle} {closer}"
