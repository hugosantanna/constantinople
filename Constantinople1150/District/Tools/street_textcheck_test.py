"""Read-only regression tests. Pass --project PATH_TO_DISTRICT to test another checkout."""
import argparse
from contextlib import redirect_stdout
import csv
from io import StringIO
import json
import sys
import unittest
from unittest.mock import patch

import street_textcheck as check


PROJECT = check.DISTRICT


def dialogue(source):
    """Exercise the small literal grammar without assuming a particular scene's wording."""
    rows = []
    script = source + '\nAsk(EReply::Leave,TEXT("Goodbye."),TEXT("Até logo."));'
    header = 'enum class EReply : uint8 { Leave, Family };'
    check.stories(rows, check.Source(check.STORIES, script), check.Source(check.HEADER, header))
    return rows


class DialogueTests(unittest.TestCase):
    def test_multiline_and_conditionals(self):
        rows = dialogue(r'''
            // Say(TEXT("Ignore me"),TEXT("Ignore me"));
            Say(TEXT("One, two; \"three\"!"), /* translated */ TEXT("Um, dois; \"três\"!"));
            Ask(EReply::Family,Anna ? TEXT("Daughter?") : TEXT("Son?"),
                               Anna ? TEXT("Filha?") : TEXT("Filho?"));
        ''')
        self.assertEqual(rows[0]['line'], 3)
        self.assertEqual(rows[0]['pt_br'], 'Um, dois; "três"!')
        self.assertEqual([(r['en'], r['pt_br']) for r in rows[1:3]],
                         [('Daughter?', 'Filha?'), ('Son?', 'Filho?')])

    def test_unpaired_or_unsupported(self):
        for bad in ('Say(TEXT("One"));', 'Say(TEXT("One"), TEXT(""));',
                    'Say(TEXT("One"),TEXT("One"));', 'Say(TEXT("One"), TEXT("Um\\n"));',
                    'Say(TEXT("One"), lookup(PT));', 'Untracked(TEXT("Other"),TEXT("Outro"));',
                    'Ask(EReply::Unknown,TEXT("Question"),TEXT("Pergunta"));',
                    'Ask(EReply::Family,A?TEXT("a"):TEXT("b"),B?TEXT("c"):TEXT("d"));'):
            with self.subTest(source=bad), self.assertRaises(ValueError):
                dialogue('Say(TEXT("Hello"),TEXT("Olá"));' + bad)

    def test_utf16_budget(self):
        limit = check.LIMITS['say']
        within = 'a' * (limit - 2) + '🕯'
        dialogue(f'Say(TEXT("{within}"),TEXT("Luz"));')
        with self.assertRaisesRegex(ValueError, 'UTF-16'):
            dialogue(f'Say(TEXT("{within}x"),TEXT("Luz"));')
        with self.assertRaisesRegex(ValueError, 'UTF-16'):
            dialogue('Say(TEXT("Hi"),TEXT("Oi"));Ask(EReply::Family,TEXT("Who?"),TEXT("' +
                     'x' * (check.LIMITS['ask'] + 1) + '"));')

    def test_table_parser_ignores_comments_and_quoted_punctuation(self):
        sample = r'''constexpr FLine News[]={
            {TEXT("It says };"), /* close? }; */ TEXT("Diz };")},
        };'''
        source = check.Source(check.QUICK, sample)
        rows = []
        pool, = source.pools()
        check.add(rows, source, 'quick/News/1', 'quick', pool[3][0])
        source.finish()
        self.assertEqual(rows[0]['en'], 'It says };')


class DistrictTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = check.read_sources(PROJECT)

    def test_real_sources(self):
        rows = check.audit(self.files)
        self.assertEqual({r['kind'] for r in rows}, set(check.LIMITS))
        self.assertEqual(len([r for r in rows if r['kind'] == 'well']), 2 * len(check.SQUARE))
        for row in rows:
            self.assertIn('TEXT', self.files[row['file']].splitlines()[row['line'] - 1])

    def test_changed_cast_and_role_assignments(self):
        for module, table, reason in (
            ('wardrobe', 'TAILORS', 'TAILORS'),
            ('routines', 'DUTIES', 'DUTIES'),
            ('square', 'PAIRS', 'seat or pair'),
            ('squarefolk', 'SEATED', 'seat or pair'),
        ):
            with self.subTest(table=table), self.assertRaisesRegex(ValueError, reason):
                reverse = check.table(self.files, module, table)[::-1]
                if table == 'TAILORS':
                    reverse = dict.fromkeys(reverse)
                check.audit({**self.files, f'Tools/{module}.py': f'{table} = {reverse!r}'})
        for file, before, after, reason in (
            (check.QUICK, '&Carver', '&Cook', 'StreetRoles'),
            (check.QUICK, 'TEXT("Kneader")', 'TEXT("Oven hand")', 'Bakery'),
            (check.QUICK, 'TEXT("Potter")', 'TEXT("Weaver")', 'Households'),
            (check.WELL, 'TEXT("Anna")', 'TEXT("Someone else")', 'voice 5'),
        ):
            with self.subTest(file=file):
                changed = self.files[file].replace(before, after, 1)
                self.assertNotEqual(self.files[file], changed)
                with self.assertRaisesRegex(ValueError, reason):
                    check.audit({**self.files, file: changed})

    def test_duplicate_quick_reply_or_missing_language(self):
        text = self.files[check.QUICK]
        literals = [match for match in check.TOKEN.finditer(text) if match['literal'] is not None]
        # First pool starts with a two-field label followed by four pairs.
        for replacement, reason in ((literals[3][0], 'repeated pt_br'), ('TEXT("")', 'blank'),
                                    ('TEXT("' + 'x' * (check.LIMITS['quick'] + 1) + '")', 'exceeds')):
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                token = literals[5]
                changed = text[:token.start()] + replacement + text[token.end():]
                check.audit({**self.files, check.QUICK: changed})

    def test_json_and_tsv_agree(self):
        def export(mode):
            stream = StringIO()
            with redirect_stdout(stream):
                self.assertEqual(check.main(['--project', str(PROJECT), mode]), 0)
            return stream.getvalue()
        report = json.loads(export('--json'))
        transcript = list(csv.DictReader(StringIO(export('--transcript')), delimiter='\t'))
        self.assertTrue(report['ok'])
        self.assertEqual(len(transcript), sum(report['counts'].values()))
        self.assertEqual([{k: str(v) for k, v in row.items()} for row in report['rows']], transcript)

    def test_machine_readable_failure(self):
        stream = StringIO()
        with patch.object(check, 'read_sources', return_value={**self.files, check.STORIES: ''}), \
                redirect_stdout(stream):
            self.assertEqual(check.main(['--json']), 1)
        report = json.loads(stream.getvalue())
        self.assertFalse(report['ok'])
        self.assertIn(check.STORIES, report['error'])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(add_help=False)
    cli.add_argument('--project', type=check.Path, default=PROJECT)
    options, remaining = cli.parse_known_args()
    PROJECT = options.project
    unittest.main(argv=[sys.argv[0], *remaining])
