"""Behaviour checks for the innoMOS scripts. Run: python3 tests/test_innomos.py"""
import hashlib, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

SKILL = Path(os.environ.get('INNOMOS_SKILL') or Path(__file__).resolve().parents[1]/'plugins/innomos/skills/innomos')
FEEDBACK = 'Measure the size next.'


class Loop(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.run_dir = Path(tmp.name)
        self.state = self.run_dir/'state.json'
        self.put('brief.json', {'problem': 'P', 'effect': 'E', 'requirements': {'r': 'R'}})

    def put(self, name, data, encoding='utf8'):
        path = self.run_dir/name
        path.write_text(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False), encoding=encoding)
        return path

    def call(self, op, *args, env=None):
        done = subprocess.run([sys.executable, str(SKILL/'scripts/loop_control.py'), op, str(self.state), *map(str, args)],
                              capture_output=True, env={**os.environ, **(env or {})})
        self.assertNotIn(b'Traceback', done.stderr, done.stderr.decode('utf8', 'replace'))
        return done.returncode, json.loads(done.stdout.decode('utf8'))

    def ok(self, *args):
        code, out = self.call(*args)
        self.assertEqual(code, 0, out)
        return out

    def refused(self, *args):
        code, out = self.call(*args)
        self.assertEqual((code, out['status']), (1, 'ERROR'), out)
        return out['reason']

    def init(self, rounds=1):
        return self.ok('init', self.run_dir/'brief.json', '--rounds', rounds)

    def artifact(self, slot, dream='A goose runs the lift.', **extra):
        first = slot['parent_id'] is None
        return self.put(slot['id']+'.card.json', {
            'id': slot['id'], 'parent_id': slot['parent_id'], 'feedback_used': None if first else FEEDBACK,
            'feedback_digest': slot['previous_feedback_digest'], 'decision': 'EXPLORE', 'mechanism_delta': 'd',
            'design': {'dream': dream} if slot['arm'] == 'D' else {'note': 'n'}, 'card': {'mechanism': 'm'}, **extra})

    def receipt(self, slot, **extra):
        return self.put(slot['id']+'.receipt.json', {
            'id': slot['id'], 'status': 'EXECUTED', 'requirements': {'r': {'status': 'UNKNOWN', 'evidence': None, 'detail': 'x'}},
            'prior_art': {'status': 'UNKNOWN', 'sources': [], 'difference': 'none read'}, 'feedback': FEEDBACK,
            'usage': {'tool_calls': None, 'tokens': None, 'wall_seconds': None}, **extra})

    def test_dream_must_be_frozen_before_the_card(self):
        self.assertEqual(self.init()['next']['phase'], 'DREAM')
        slot = self.ok('next')
        self.assertIn('dream', self.refused('freeze', self.artifact(slot)))
        self.ok('dream', self.put('d.txt', 'A goose runs the lift.\n'))
        self.assertEqual(self.ok('next')['phase'], 'GENERATE')
        self.ok('freeze', self.artifact(slot))
        self.assertEqual(self.ok('next')['phase'], 'RECORD')

    def test_dream_cannot_be_polished_after_freezing(self):
        self.init()
        slot = self.ok('next')
        dream = self.put('d.txt', 'A goose runs the lift.')
        self.ok('dream', dream)
        self.assertIn('dream', self.refused('freeze', self.artifact(slot, dream='A counterweight runs the lift.')))
        self.assertIn('already', self.refused('dream', self.put('d2.txt', 'Another scene')))
        dream.write_text('A counterweight runs the lift.', encoding='utf8')
        self.assertIn('changed', self.refused('next'))

    def test_dream_too_long_for_its_card_is_refused_before_it_locks(self):
        self.init()
        self.assertIn('word', self.refused('dream', self.put('long.txt', 'ord '*601)))
        self.ok('dream', self.put('d.txt', 'A goose runs the lift.'))

    def test_windows_line_endings_are_the_same_dream(self):
        self.init()
        slot = self.ok('next')
        (self.run_dir/'d.txt').write_bytes(b'\xef\xbb\xbfLine one\r\nLine two\r\n')
        self.ok('dream', self.run_dir/'d.txt')
        self.ok('freeze', self.artifact(slot, dream='Line one\r\nLine two\r\n'))

    def test_dream_swapped_inside_the_ledger_is_refused(self):
        self.init()
        slot = self.ok('next')
        self.ok('dream', self.put('d.txt', 'A goose runs the lift.'))
        self.ok('freeze', self.artifact(slot))
        frozen = json.loads(self.state.read_text('utf8'))
        self.state.write_text(json.dumps({**frozen, 'dream': None}), encoding='utf8')
        self.refused('record', self.receipt(slot))
        self.assertEqual(json.loads(self.state.read_text('utf8'))['rows'], [])
        self.state.write_text(json.dumps(frozen), encoding='utf8')
        self.ok('record', self.receipt(slot))
        state = json.loads(self.state.read_text('utf8'))
        polished = self.put('polished.txt', 'A counterweight runs the lift.')
        state['rows'][0]['dream'] = {'path': polished.name, 'sha256': hashlib.sha256(polished.read_bytes()).hexdigest()}
        self.state.write_text(json.dumps(state), encoding='utf8')
        self.refused('status')

    def test_dream_is_kept_with_the_closed_slot(self):
        self.init()
        slot = self.ok('next')
        dream = self.put('d.txt', 'A goose runs the lift.')
        self.ok('dream', dream)
        self.ok('freeze', self.artifact(slot))
        self.ok('record', self.receipt(slot))
        dream.write_text('changed', encoding='utf8')
        self.assertIn('changed', self.refused('status'))

    def test_empty_dream_and_wrong_arm_are_refused(self):
        self.init()
        self.refused('dream', self.put('d.txt', ' \n'))
        self.ok('dream', self.put('d.txt', 'A goose runs the lift.'))
        slot = self.ok('next')
        self.ok('freeze', self.artifact(slot))
        self.refused('dream', self.put('e.txt', 'late scene'))
        self.ok('record', self.receipt(slot))
        self.assertEqual(self.ok('next')['arm'], 'X')
        self.refused('dream', self.put('e.txt', 'not my arm'))

    def test_two_full_rounds_complete(self):
        self.init(rounds=2)
        for _ in range(6):
            slot = self.ok('next')
            if slot['arm'] == 'D':
                self.ok('dream', self.put(slot['id']+'.txt', 'A goose runs the lift.'))
            self.ok('freeze', self.artifact(slot))
            self.ok('record', self.receipt(slot))
        out = self.ok('status')
        self.assertEqual((out['status'], out['completed_rounds'], out['next']), ('COMPLETE', 2, None))

    def test_dream_then_not_run_is_blocked_not_lost(self):
        self.init()
        self.ok('dream', self.put('d.txt', 'A goose runs the lift.'))
        out = self.ok('record', self.put('n.json', {'id': 'R001-D', 'status': 'NOT_RUN', 'reason': 'no tool'}))
        self.assertEqual(out['status'], 'BLOCKED')
        self.assertTrue(json.loads(self.state.read_text('utf8'))['rows'][0]['dream'])
        self.assertIn('blocks', self.refused('dream', self.put('e.txt', 'again')))

    def test_version_2_ledger_resumes_by_its_old_rules(self):
        self.init()
        state = json.loads(self.state.read_text('utf8'))
        state['version'] = '2'
        state.pop('dream', None)
        self.state.write_text(json.dumps(state), encoding='utf8')
        slot = self.ok('next')
        self.assertEqual(slot['phase'], 'GENERATE')
        self.ok('freeze', self.artifact(slot))
        self.assertEqual(self.ok('record', self.receipt(slot))['feedback_integrity'], 'EXACT_REFERENCE')

    def test_json_that_is_not_an_object_gives_a_reason(self):
        self.init()
        self.call('dream', self.put('d.txt', 'A goose runs the lift.')) if 'dream' in self.help() else None
        self.refused('freeze', self.put('bad.json', []))
        self.refused('record', self.put('bad.json', []))

    def help(self):
        return subprocess.run([sys.executable, str(SKILL/'scripts/loop_control.py'), '-h'], capture_output=True, text=True).stdout

    def test_files_saved_by_windows_powershell_are_read(self):
        self.put('brief.json', {'problem': 'Blåbær', 'effect': 'E', 'requirements': {'r': 'R'}}, 'utf-8-sig')
        self.init()

    def test_error_survives_a_narrow_console(self):
        code, out = self.call('init', self.run_dir/'→.json', env={'PYTHONIOENCODING': 'cp1252', 'PYTHONUTF8': '0'})
        self.assertEqual((code, out['status']), (1, 'ERROR'))


class Draw(unittest.TestCase):
    def draw(self, *args):
        return subprocess.run([sys.executable, str(SKILL/'scripts/uheld.py'), *args], capture_output=True, encoding='utf8')

    def test_same_thing_in_two_spellings_is_one_thing(self):
        self.assertEqual(self.draw('--fra', 'Regn, regn, REGN, savn').returncode, 2)
        self.assertEqual(self.draw('--fra', 'Regn, regn, savn, lim').returncode, 0)

    def test_five_different_things(self):
        things = self.draw('--antal', '5').stdout.splitlines()[0].split(' + ')
        self.assertEqual(len(set(things)), 5)


if __name__ == '__main__':
    unittest.main()
