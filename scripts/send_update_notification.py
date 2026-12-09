"""Sends a notification email once check_spelling_email.py has found and
committed a new weekly word list. Reads the week/word list from the
WEEK and WORDS environment variables (set as workflow step outputs).
"""
import os
import smtplib
from email.mime.text import MIMEText

SITE_URL = 'https://eperea02.github.io/spelling/'


def build_message(address, week, words):
    body = (
        "This week's spelling words were just updated from Kim Robinson's email.\n\n"
        "Week of {0}:\n{1}\n\n"
        "Practice them here: {2}\n"
    ).format(week, words, SITE_URL)

    msg = MIMEText(body)
    msg['Subject'] = 'Spelling words updated: week of {0}'.format(week)
    msg['From'] = address
    msg['To'] = address
    return msg


def main():
    address = os.environ['GMAIL_ADDRESS']
    app_password = os.environ['GMAIL_APP_PASSWORD']
    week = os.environ['WEEK']
    words = os.environ['WORDS']

    msg = build_message(address, week, words)
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(address, app_password)
        server.sendmail(address, [address], msg.as_string())


if __name__ == '__main__':
    main()
