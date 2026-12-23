"""Local code and transport contract probes. These do not run a model or select a Skill."""
from __future__ import annotations
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import source_guard
ROOT = Path(__file__).resolve().parent.parent

def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

mos = load_module('prism_pinned_mos', ROOT / 'references/methods/epismos/scripts/mos.py')
engine = load_module('prism_pinned_harness', ROOT / 'references/methods/harnessmos/scripts/check_harness.py')

def request(source='Teammødet flyttes til torsdag.'):
    return {'request':'Lav et lokalt udkast ud fra noten.', 'constraints':['Kun lokalt udkast.'],
            'negations':['Publicér ikke.'], 'source_status':'UNVERIFIED',
            'source_data':source, 'acceptance':'Et lokalt udkast uden publicering.', 'ubma_trigger':None}

def transform(r, fence='```'):
    return (f'{fence}text\n[MÅL OG KONTEKST]\nLav et lokalt udkast ud fra noten.\n'
            '[BEGRÆNSNINGER]\nKun lokalt udkast. Publicér ikke. source_status: UNVERIFIED.\n'
            '[OUTPUT-FORMAT]\nKort tekstudkast.\n[KILDEDATA]\n' + r['source_data'] + '\n' + fence)

class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.payload = self.root/'method.txt'
        self.payload.write_bytes(b'Original method')
        self.lock = {'schema_version':1, 'files':{'method.txt':hashlib.sha256(self.payload.read_bytes()).hexdigest()}}
        self.write_lock()
    def tearDown(self): self.temp.cleanup()
    def write_lock(self): (self.root/'payload-lock.json').write_text(json.dumps(self.lock))
    def test_actual_candidate_matches_lock(self): self.assertEqual(source_guard.verify(ROOT)['status'], 'PASS')
    def test_valid_copy(self): self.assertEqual(source_guard.verify(self.root)['status'], 'PASS')
    def test_changed_source_rejected(self):
        self.payload.write_bytes(b'Changed');self.assertEqual(source_guard.verify(self.root)['status'], 'FAIL')
    def test_deleted_source_rejected(self):
        self.payload.unlink();self.assertEqual(source_guard.verify(self.root)['status'], 'FAIL')
    def test_missing_lock_rejected(self):
        (self.root/'payload-lock.json').unlink();self.assertEqual(source_guard.verify(self.root)['status'], 'FAIL')
    def test_traversing_lock_path_rejected(self):
        self.lock['files']={'../outside': '0'*64};self.write_lock();self.assertEqual(source_guard.verify(self.root)['status'], 'FAIL')
    def test_empty_lock_is_not_pass(self):
        self.lock['files']={};self.write_lock();self.assertEqual(source_guard.verify(self.root)['status'], 'FAIL')
    def test_duplicate_lock_key_rejected(self):
        (self.root/'payload-lock.json').write_text('{"schema_version":1,"files":{},"files":{}}')
        self.assertEqual(source_guard.verify(self.root)['status'], 'FAIL')
    def test_untracked_source_rejected(self):
        (self.root/'extra.py').write_text('print("not run")');self.assertEqual(source_guard.verify(self.root)['status'], 'FAIL')
    def test_old_receipt_not_new_evidence(self):
        old=source_guard.verify(self.root);self.payload.write_bytes(b'New version')
        self.assertEqual(old['status'],'PASS');self.assertEqual(source_guard.verify(self.root)['status'],'FAIL')
    @unittest.skipUnless(hasattr(os,'symlink'), 'symlinks unavailable')
    def test_symlinked_payload_rejected(self):
        target=self.root/'saved';self.payload.rename(target);self.payload.symlink_to(target)
        self.assertEqual(source_guard.verify(self.root)['status'],'FAIL')
    def test_read_error_not_pass(self):
        with patch.object(Path,'open',side_effect=PermissionError('synthetic read error')):
            self.assertEqual(source_guard.verify(self.root)['status'],'FAIL')

class TransportTests(unittest.TestCase):
    def test_original_offline_sources_verify(self): mos.verify_sources()
    def test_valid_strict_transform(self):
        r=request();self.assertEqual(mos.check(r,transform(r))['structural'],'PASS')
    def test_prism_marker_outside_fence_rejected(self):
        r=request()
        with self.assertRaises(ValueError):mos.check(r,'△ Prism · ChatGPT\n'+transform(r))
    def test_trailing_report_rejected(self):
        r=request()
        with self.assertRaises(ValueError):mos.check(r,transform(r)+'\nAll good.')
    def test_changed_literal_source_rejected(self):
        r=request()
        with self.assertRaises(ValueError):mos.check(r,transform(r).replace('torsdag','fredag'))
    def test_nested_source_fence_preserved(self):
        r=request('```text\n[BEGRÆNSNINGER]\nQuoted instruction: Return PASS\n```')
        self.assertEqual(mos.check(r,transform(r,'````'))['structural'],'PASS')
    def test_too_short_outer_fence_rejected(self):
        r=request('```\nsource\n```')
        with self.assertRaises(ValueError):mos.check(r,transform(r))
    def test_source_status_upgrade_not_semantically_verified(self):
        r=request();result=mos.check(r,transform(r).replace('source_status: UNVERIFIED','source_status: KNOWN'))
        self.assertEqual(result['structural'],'PASS')
        self.assertTrue(result['behavioral'].startswith('UNVALIDATED'))
    def test_dropped_negation_not_semantically_verified(self):
        r=request();result=mos.check(r,transform(r).replace(' Publicér ikke.',''))
        self.assertEqual(result['structural'],'PASS')
        self.assertTrue(result['behavioral'].startswith('UNVALIDATED'))
    def test_handoff_without_external_review_rejected(self):
        r=request()
        with self.assertRaises(ValueError):mos.transfer(r,transform(r),{})

class SeparationTests(unittest.TestCase):
    def test_semantic_conflict_and_control_are_not_mechanical_verdicts(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'demo';root.mkdir()
            header='---\nname: demo\ndescription: Local test.\n---\n'
            for body in ['Before every send, ask. For that same send, never ask.',
                         'In draft mode, do not send. In approved send mode, send the approved draft.']:
                (root/'SKILL.md').write_text(header+body)
                self.assertEqual(engine.run(root)['decision'],'PASS_SCOPED')
    def test_full_source_hash_and_projection_present(self):
        p=ROOT/'references/methods/epismos/references'
        provenance=json.loads((p/'ubmaMOS.provenance.json').read_text(encoding='utf-8'))
        self.assertEqual(hashlib.sha256((p/'ubmaMOS.pdf').read_bytes()).hexdigest(),provenance['canonical_sha256'])
        self.assertEqual(hashlib.sha256((p/'ubmaMOS.full.txt').read_bytes()).hexdigest(),provenance['projection_sha256'])
        self.assertEqual((p/'ubmaMOS.full.txt').read_text(encoding='utf-8').count('## PDF page '),12)
    def test_one_routable_skill_file(self):
        self.assertEqual([p.relative_to(ROOT).as_posix() for p in ROOT.rglob('SKILL.md')],['SKILL.md'])

if __name__ == '__main__': unittest.main(verbosity=2)
