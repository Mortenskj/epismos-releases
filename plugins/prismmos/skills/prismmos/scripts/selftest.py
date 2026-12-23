#!/usr/bin/env python3
"""Run trusted bundled suites. Coverage is not native behavior or an authenticity proof."""
from __future__ import annotations
import importlib.metadata
import importlib.util
import json
from pathlib import Path
import platform
import sys
import unittest
sys.dont_write_bytecode=True
from source_guard import verify
ROOT=Path(__file__).resolve().parent.parent
VERSION='0.4.1'
COUNTERS=('tests_run','failures','errors','skips','expected_failures','unexpected_successes')
COMPONENTS=(
 ('harnessmos','references/methods/harnessmos/scripts/selftest.py'),
 ('integration','scripts/test_integration.py'),
 ('presentation_contract','scripts/test_presentation.py'),
 ('prism_alignment','scripts/test_prism_alignment.py'),
 ('receipt_contract','scripts/test_receipt.py'),
)

def component_complete(c):
    """Validate observations before aggregating; success requires real covered tests."""
    if not isinstance(c,dict) or not isinstance(c.get('component'),str):
        raise ValueError('Invalid component identity')
    if any(type(c.get(k)) is not int or c[k]<0 for k in COUNTERS):
        raise ValueError('Invalid component counters')
    if sum(c[k] for k in COUNTERS[1:])>c['tests_run']:
        raise ValueError('Component outcomes exceed tests run')
    complete=c['tests_run']>0 and c['skips']==0 and c['expected_failures']==0
    success=complete and not any(c[k] for k in ('failures','errors','unexpected_successes'))
    if type(c.get('successful')) is not bool or c['successful']!=success:
        raise ValueError('Contradictory component success flag')
    return complete

def summarize(items,expected):
    """Only the expected distinct set can yield a complete receipt."""
    if len(items)!=len(expected) or {c.get('component') for c in items}!=set(expected):
        raise ValueError('Missing, duplicate or unexpected components')
    complete=all([component_complete(c) for c in items])
    totals={k:sum(c[k] for c in items) for k in COUNTERS}
    return {'totals':totals,'test_execution':'COMPLETED' if complete else 'PARTIAL',
            'successful':complete and all(c['successful'] for c in items)}

def run_module(label,path):
    spec=importlib.util.spec_from_file_location('prism_selftest_'+label,path)
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module
    spec.loader.exec_module(module)
    suite=unittest.defaultTestLoader.loadTestsFromModule(module)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    return {'component':label,'tests_run':result.testsRun,'failures':len(result.failures),
        'errors':len(result.errors),'skips':len(result.skipped),
        'expected_failures':len(result.expectedFailures),'unexpected_successes':len(result.unexpectedSuccesses),
        'successful':result.wasSuccessful() and result.testsRun>0 and not result.skipped and not result.expectedFailures}

def main():
    runtime={'python':platform.python_version(),'platform':platform.system()}
    for dep in ('PyYAML','markdown-it-py'):
        try:runtime[dep]=importlib.metadata.version(dep)
        except importlib.metadata.PackageNotFoundError:runtime[dep]='NOT_AVAILABLE'
    source=verify(ROOT)
    output={'schema_version':1,'version':VERSION,'source_integrity':source,'runtime':runtime,
            'test_execution':'NOT_RUN','successful':False,'components':[],
            'native_behavior':'NOT_RUN','semantic_model_review':'NOT_RUN',
            'limit':'Local code/source contracts only. No comparative or native acceptance.'}
    def finish(code):
        output['totals']={k:sum(c[k] for c in output['components']) for k in COUNTERS}
        print(json.dumps(output,ensure_ascii=False,indent=2));return code
    if source['status']!='PASS' or 'NOT_AVAILABLE' in runtime.values():
        output['blocked_reason']='source_integrity_or_missing_dependency';return finish(2)
    try:
        for label,rel in COMPONENTS:
            c=run_module(label,ROOT/rel)
            if c.get('component')!=label:raise ValueError('Component name mismatch')
            component_complete(c)  # Reject malformed data; preserve earlier valid measurements.
            output['components'].append(c)
        output.update(summarize(output['components'],[n for n,_ in COMPONENTS]))
        after=verify(ROOT);output['source_integrity_after']=after
        if after['status']!='PASS':
            output['successful']=False;output['blocked_reason']='source_changed_during_test';return finish(2)
        return finish(0 if output['successful'] else 2 if output['test_execution']=='PARTIAL' else 1)
    except Exception as error:
        output['test_execution']='ERROR'
        output['successful']=False;output['error']=type(error).__name__+': '+str(error)
        return finish(2)
if __name__=='__main__':raise SystemExit(main())
