"""Executed runner/aggregation tests with synthetic suite measurements; no model review."""
import contextlib,importlib.util,io,json
from pathlib import Path
import unittest
from unittest.mock import patch
PATH=Path(__file__).with_name('selftest.py')
spec=importlib.util.spec_from_file_location('standalone_runner_under_test',PATH)
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
def component(label='a',**overrides):
 c={'component':label,'tests_run':1,'failures':0,'errors':0,'skips':0,'expected_failures':0,'unexpected_successes':0,'successful':True}
 c.update(overrides);return c
class ReceiptTests(unittest.TestCase):
 def test_real_nonempty_measurements_complete(self):self.assertTrue(runner.summarize([component()],['a'])['successful'])
 def test_empty_suite_is_partial(self):
  r=runner.summarize([component(tests_run=0,successful=False)],['a']);self.assertEqual(r['test_execution'],'PARTIAL');self.assertFalse(r['successful'])
 def test_skipped_suite_is_partial(self):
  r=runner.summarize([component(skips=1,successful=False)],['a']);self.assertEqual(r['test_execution'],'PARTIAL');self.assertFalse(r['successful'])
 def test_expected_failure_is_not_complete_success(self):
  self.assertFalse(runner.summarize([component(expected_failures=1,successful=False)],['a'])['successful'])
 def test_failure_is_completed_but_unsuccessful(self):
  r=runner.summarize([component(failures=1,successful=False)],['a']);self.assertEqual(r['test_execution'],'COMPLETED');self.assertFalse(r['successful'])
 def test_bool_counter_rejected(self):
  with self.assertRaises(ValueError):runner.component_complete(component(tests_run=True))
 def test_negative_counter_rejected(self):
  with self.assertRaises(ValueError):runner.component_complete(component(errors=-1))
 def test_outcomes_cannot_exceed_run(self):
  with self.assertRaises(ValueError):runner.component_complete(component(errors=2,successful=False))
 def test_falsely_successful_empty_suite_rejected(self):
  with self.assertRaises(ValueError):runner.component_complete(component(tests_run=0))
 def test_duplicate_components_rejected(self):
  with self.assertRaises(ValueError):runner.summarize([component(),component()],['a','b'])
 def test_missing_component_rejected(self):
  with self.assertRaises(ValueError):runner.summarize([component()],['a','b'])
 def test_prior_counters_preserved_on_later_import_failure(self):
  buf=io.StringIO()
  with patch.object(runner,'verify',return_value={'status':'PASS'}),patch.object(runner,'run_module',side_effect=[component('harnessmos'),RuntimeError('synthetic import failure')]),contextlib.redirect_stdout(buf):
   code=runner.main()
  r=json.loads(buf.getvalue());self.assertEqual(code,2);self.assertEqual(r['test_execution'],'ERROR');self.assertEqual(r['totals']['tests_run'],1);self.assertFalse(r['successful'])
 def test_first_bad_receipt_reports_error_not_not_run(self):
  buf=io.StringIO()
  with patch.object(runner,'verify',return_value={'status':'PASS'}),patch.object(runner,'run_module',return_value=component('harnessmos',tests_run=True)),contextlib.redirect_stdout(buf):
   code=runner.main()
  r=json.loads(buf.getvalue());self.assertEqual(code,2);self.assertEqual(r['test_execution'],'ERROR');self.assertEqual(r['totals']['tests_run'],0);self.assertFalse(r['successful'])
 def test_missing_dependencies_are_not_run(self):
  buf=io.StringIO()
  with patch.object(runner,'verify',return_value={'status':'PASS'}),patch.object(runner.importlib.metadata,'version',side_effect=runner.importlib.metadata.PackageNotFoundError('synthetic missing dependency')),patch.object(runner,'run_module') as call,contextlib.redirect_stdout(buf):
   code=runner.main()
  call.assert_not_called();r=json.loads(buf.getvalue());self.assertEqual(code,2);self.assertEqual(r['test_execution'],'NOT_RUN');self.assertFalse(r['successful'])
if __name__=='__main__':unittest.main(verbosity=2)
