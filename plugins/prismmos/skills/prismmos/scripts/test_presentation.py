"""Source/format regression tests only. Do not execute a model or prove silent UBMA."""
from pathlib import Path
import json
import re
import unittest
import yaml
from test_integration import ROOT, request, transform, mos

class PresentationContractTests(unittest.TestCase):
    def test_inline_baseline_matches_pinned_source(self):
        skill = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        quick = (ROOT / 'references/methods/epismos/references/ubmamos_quick_reference.md').read_text(encoding='utf-8')
        expected = quick.split('## 2-Line Baseline — Danish\n', 1)[1].split('## Minimal UBMA', 1)[0].strip()
        quoted = re.findall(r'^>(?: (.*))?$', skill, re.M)
        self.assertEqual('\n'.join(quoted).strip(), expected)

    def test_bare_triangle_rejected_by_strict_transform(self):
        r = request()
        self.assertEqual(mos.check(r, transform(r))['structural'], 'PASS')
        with self.assertRaises(ValueError):
            mos.check(r, '△\n' + transform(r))

    def test_triangle_inside_transform_not_a_workaround(self):
        r = request()
        text = transform(r).replace('[MÅL OG KONTEKST]', '△\n[MÅL OG KONTEKST]', 1)
        with self.assertRaises(ValueError):
            mos.check(r, text)

    def test_json_prefix_is_invalid_with_clean_control(self):
        text = '{"value":391}'
        self.assertEqual(json.loads(text), {'value': 391})
        with self.assertRaises(json.JSONDecodeError):
            json.loads('△\n' + text)

    def test_implicit_invocation_not_enabled_by_ambient_audit(self):
        meta = yaml.safe_load((ROOT / 'agents/openai.yaml').read_text(encoding='utf-8'))
        self.assertIs(meta['policy']['allow_implicit_invocation'], False)
        self.assertEqual(meta['policy']['products'], ['CHAT'])

if __name__ == '__main__':
    unittest.main(verbosity=2)
