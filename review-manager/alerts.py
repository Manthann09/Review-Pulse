"""Send an email when a negative review comes in."""
import smtplib
from email.mime.text import MIMEText
import config


def send_negative_alert(to_email, business, review):
    subject = f"[ReviewPulse] New {review['rating']}-star review for {business}"
    body = (
        f"A new negative review just came in.\n\n"
        f"Customer: {review['reviewer_name']}\n"
        f"Rating:   {review['rating']} / 5\n"
        f"Category: {review['category']}\n\n"
        f"\"{review['review_text']}\"\n\n"
        f"Replying within 24 hours makes a big difference. "
        f"Log in to ReviewPulse to send a reply."
    )

    if not config.SMTP_USER or not to_email:
        # No email configured: just show it in the terminal
        print("\n=== NEGATIVE REVIEW ALERT (email not configured) ===")
        print(subject)
        print(body)
        print("====================================================\n")
        return False

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = config.SMTP_USER
    msg["To"] = to_email
    try:
        with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
            server.starttls()
            server.login(config.SMTP_USER, config.SMTP_PASSWORD)
            server.send_message(msg)
        return True
    except Exception as e:
        print("Could not send alert email:", e)
        return False
