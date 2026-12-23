"""Source-contract regression checks only; no model calls or native acceptance."""
from pathlib import Path
import json
import re
import unittest
ROOT=Path(__file__).resolve().parent.parent
CORE=ROOT/'references/methods/prismmos/METHOD.md'
QUICK=ROOT/'references/methods/epismos/references/ubmamos_quick_reference.md'
def read(path):return path.read_text(encoding='utf-8')
def section(text,heading):
    part=text.split('\n## '+heading,1)
    return part[1].split('\n## ',1)[0] if len(part)==2 else ''
def contract():
    result=read(ROOT/'SKILL.md')
    detail=ROOT/'references/claims-and-delivery.md'
    if detail.is_file():result+='\n'+read(detail)
    return result
class PrismAlignmentTests(unittest.TestCase):
    def test_default_claims_principles_have_deciding_evidence_and_scope(self):
        self.assertEqual(len(re.findall(r'^\d\. \*\*',section(read(CORE),'Claims discipline'),re.M)),5)
        t=contract()
        for phrase in ('Citér det, der afgør','Adgang alene','En læst rapport','side/sektion','Manglende modbevis'):
            self.assertIn(phrase,t)
    def test_ubma_status_is_not_one_to_one_with_measurement_type(self):
        t=contract()
        for label in ('KNOWN','INFERRED','UNVERIFIED','UNKNOWN'):self.assertIn(label,t);self.assertIn(label,read(QUICK))
        self.assertIn('Ingen én-til-én-',t)
        self.assertIn('ikke\net synonym for UNVERIFIED',t)
    def test_cited_lessons_preserved_as_source_records(self):
        cited=set(re.findall(r'L-0\d\d',read(CORE)))
        bundled={json.loads(l)['id'] for l in read(ROOT/'references/methods/prismmos/LEARNINGS.ndjson').splitlines() if l.strip()}
        self.assertTrue(cited and cited<=bundled)
        self.assertIn('historiske hændelser',contract())
    def test_compact_text_opt_in_and_explicit_format_exceptions(self):
        t=read(ROOT/'references/always-on-core.md').strip()
        self.assertLessEqual(len(t),1500)  # local design budget, not a host capability test
        for p in ('aktiverer ikke plugins','Full UBMA','Strikte','Næste (mit)','Adgang alene','TL;DR'):
            self.assertIn(p,t)
    def test_closing_does_not_reask_authorized_work(self):
        t=contract()
        for p in ('**TL;DR**','**Færdig**','**Næste (dit):**','**Blokeret:**','faktisk','ingen ny accept'):
            self.assertIn(p,t)
        self.assertNotIn('jeg kan gøre det; sig til',t)
    def test_refute_packet_can_be_unresolved_and_is_not_a_reviewer(self):
        t=contract()
        for p in ('MODPRØVE','UAFKLARET','ikke et udført review','send den ikke'):
            self.assertIn(p,t)
    def test_local_tests_have_a_bounded_evidence_scope(self):
        t=contract()
        self.assertIn('En lokal test er evidens',t)
        self.assertIn('ikke native modeladfærd',t)
        self.assertIn('Hurtighed',read(ROOT/'references/always-on-core.md'))
    def test_script_reads_use_explicit_encoding(self):
        bad=[]
        for script in sorted((ROOT/'scripts').glob('*.py')):
            for n,line in enumerate(read(script).splitlines(),1):
                if 'bad.append' in line or line.strip().startswith('#'):continue
                if re.search(r'\.read_text\(\)|(?<![\w.])open\((?![^)]*(encoding|["\']\w*b\w*["\']))',line):bad.append(f'{script.name}:{n}')
        self.assertEqual(bad,[])
if __name__=='__main__':unittest.main(verbosity=2)
