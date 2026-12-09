"""Checks Kim Robinson's weekly FACTS email for a new spelling word list
and, if one is found that hasn't been imported yet, overwrites
data/words.json with it.

Run daily by the weekly-spelling-check workflow (set GMAIL_ADDRESS and
GMAIL_APP_PASSWORD to run it by hand). Writes `updated`, `week`, and
`words` to $GITHUB_OUTPUT when running in CI.
"""
import datetime
import email
import email.utils
import html
import imaplib
import json
import os
import re

SENDER = 'email@factsmgt.com'
LOOKBACK_DAYS = 10
STATE_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'spelling_email_state.json')
WORDS_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'words.json')

# Kim's weekly update buries the list in a sentence like "Spelling words
# for next week: bakes, cakes, makes..." — sometimes followed immediately
# by more sentences in the same paragraph, so stop at the first period.
SPELLING_RE = re.compile(
    r'spelling words for (?:next|this|the) week\s*:?\s*([^.]+)\.',
    re.IGNORECASE,
)


def strip_html(raw):
    text = re.sub(r'<[^>]+>', ' ', raw)
    text = html.unescape(text)
    return re.sub(r'\s+', ' ', text).strip()


def extract_body_text(msg):
    if msg.is_multipart():
        html_part = None
        text_part = None
        for part in msg.walk():
            if part.get_content_disposition() == 'attachment':
                continue
            ctype = part.get_content_type()
            if ctype == 'text/html' and html_part is None:
                html_part = part
            elif ctype == 'text/plain' and text_part is None:
                text_part = part
        part = html_part or text_part
    else:
        part = msg

    if part is None:
        return ''
    payload = part.get_payload(decode=True) or b''
    charset = part.get_content_charset() or 'utf-8'
    raw = payload.decode(charset, errors='replace')
    return strip_html(raw) if part.get_content_type() == 'text/html' else raw


def extract_words(body_text):
    match = SPELLING_RE.search(body_text)
    if not match:
        return None
    return [w.strip().lower() for w in match.group(1).split(',') if w.strip()]


def next_monday_after(d):
    """The Monday that starts the week after date `d` falls in."""
    days_ahead = (7 - d.weekday()) % 7 or 7
    return d + datetime.timedelta(days=days_ahead)


def load_state():
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH) as f:
            return json.load(f)
    return {'processedMessageIds': []}


def save_state(state):
    with open(STATE_PATH, 'w') as f:
        json.dump(state, f, indent=2)
        f.write('\n')


def write_output(name, value):
    output_path = os.environ.get('GITHUB_OUTPUT')
    if not output_path:
        return
    with open(output_path, 'a') as f:
        f.write('{0}={1}\n'.format(name, value))


def find_new_word_list(conn, processed):
    since = (datetime.date.today() - datetime.timedelta(days=LOOKBACK_DAYS)).strftime('%d-%b-%Y')
    status, data = conn.search(None, '(FROM "{0}" SINCE "{1}")'.format(SENDER, since))
    if status != 'OK':
        return None

    uids = data[0].split()
    for uid in reversed(uids):  # newest first
        status, msg_data = conn.fetch(uid, '(RFC822)')
        if status != 'OK' or not msg_data or not msg_data[0]:
            continue
        msg = email.message_from_bytes(msg_data[0][1])
        message_id = msg.get('Message-ID') or uid.decode()
        if message_id in processed:
            continue
        words = extract_words(extract_body_text(msg))
        if words:
            return message_id, msg, words
    return None


def main():
    address = os.environ['GMAIL_ADDRESS']
    app_password = os.environ['GMAIL_APP_PASSWORD']

    state = load_state()
    processed = set(state.get('processedMessageIds', []))

    conn = imaplib.IMAP4_SSL('imap.gmail.com')
    conn.login(address, app_password)
    conn.select('INBOX')
    found = find_new_word_list(conn, processed)
    conn.logout()

    if not found:
        print('No new spelling email found.')
        write_output('updated', 'false')
        return

    message_id, msg, words = found
    email_date = email.utils.parsedate_to_datetime(msg.get('Date')).date()
    week = next_monday_after(email_date).isoformat()

    with open(WORDS_PATH, 'w') as f:
        json.dump({'week': week, 'words': words, 'sentences': {}}, f, indent=2)
        f.write('\n')

    state.setdefault('processedMessageIds', []).append(message_id)
    save_state(state)

    print('Updated word list for week {0}: {1}'.format(week, ', '.join(words)))
    write_output('updated', 'true')
    write_output('week', week)
    write_output('words', ', '.join(words))


if __name__ == '__main__':
    main()
