import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

import check_spelling_email as cse

REAL_WORLD_HTML = (
    '<p>-Spelling words for next week</p>'
    '<p>: bakes, cakes, makes, takes, snakes, bikes, likes, hikes, hopes, ropes.</p>'
    '<p>-The class is off to a great start with our reading program.</p>'
)

TRAILING_SENTENCE_HTML = (
    '<span>-Spelling words for next week</span>'
    '<span>: look, your, the, was, are, for, yelled, smelled, jumped, bumped. '
    'SPELLING TEST WILL BE ON THURSDAY.</span>'
)

NO_SPELLING_HTML = '<p>Dear First Grade Families, no word list this week.</p>'


class StripHtmlTest(unittest.TestCase):
    def test_removes_tags_and_collapses_whitespace(self):
        self.assertEqual(
            cse.strip_html('<p>hello</p>  <span>world</span>'),
            'hello world',
        )

    def test_unescapes_entities(self):
        self.assertEqual(cse.strip_html('<p>rock &amp; roll</p>'), 'rock & roll')


class ExtractWordsTest(unittest.TestCase):
    def test_extracts_comma_separated_words(self):
        text = cse.strip_html(REAL_WORLD_HTML)
        words = cse.extract_words(text)
        self.assertEqual(
            words,
            ['bakes', 'cakes', 'makes', 'takes', 'snakes', 'bikes', 'likes', 'hikes', 'hopes', 'ropes'],
        )

    def test_stops_at_first_period_even_with_trailing_sentence(self):
        text = cse.strip_html(TRAILING_SENTENCE_HTML)
        words = cse.extract_words(text)
        self.assertEqual(
            words,
            ['look', 'your', 'the', 'was', 'are', 'for', 'yelled', 'smelled', 'jumped', 'bumped'],
        )

    def test_returns_none_when_no_spelling_line(self):
        text = cse.strip_html(NO_SPELLING_HTML)
        self.assertIsNone(cse.extract_words(text))


class NextMondayAfterTest(unittest.TestCase):
    def test_friday_rolls_to_the_following_monday(self):
        friday = datetime.date(2026, 12, 4)
        self.assertEqual(cse.next_monday_after(friday), datetime.date(2026, 12, 7))

    def test_saturday_rolls_to_the_following_monday(self):
        saturday = datetime.date(2026, 12, 5)
        self.assertEqual(cse.next_monday_after(saturday), datetime.date(2026, 12, 7))

    def test_monday_rolls_a_full_week_ahead(self):
        monday = datetime.date(2026, 12, 7)
        self.assertEqual(cse.next_monday_after(monday), datetime.date(2026, 12, 14))

    def test_sunday_rolls_to_the_next_day(self):
        sunday = datetime.date(2026, 12, 6)
        self.assertEqual(cse.next_monday_after(sunday), datetime.date(2026, 12, 7))


if __name__ == '__main__':
    unittest.main()
