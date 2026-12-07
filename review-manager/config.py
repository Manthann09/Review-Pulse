# Change these to match your own MySQL setup.
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_mysql_password",
    "database": "review_manager",
}

# Any random string. Used by Flask to keep users logged in.
SECRET_KEY = "change-this-to-something-random"

# Email alerts for negative reviews (optional).
# For Gmail: turn on 2-step verification, then create an "App Password"
# and paste it below. Leave SMTP_USER empty to skip emails
# (alerts will just be printed in the terminal).
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = ""
SMTP_PASSWORD = ""
