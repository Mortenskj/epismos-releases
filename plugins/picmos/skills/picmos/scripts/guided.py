"""picMOS 0.3 native-UI-agnostic brief contract.

A deterministic helper for fields/answer validation only. It does NOT render
ChatGPT UI, invoke a model, call an MCP server or perform image generation.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

SCHEMA = Path(__file__).resolve().parents[1] / 'assets' / 'guided' / 'modules.json'
RECIPES = Path(__file__).resolve().parents[1] / 'references' / 'recipes.json'
PHASES = ('create', 'edit', 'review', 'prompt_only', 'deliver')
STATES = ('answered', 'unknown', 'delegated', 'omitted', 'unanswered', 'cancelled')


class BriefError(ValueError):
    pass


def read_schema(path: Path = SCHEMA) -> dict:
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    if data.get('schemaVersion') != 1 or data.get('policy', {}).get('mcp_required') is not False:
        raise BriefError('Unsupported or MCP-required schema')
    modules = data.get('modules')
    if not isinstance(modules, list) or len(modules) < 2:
        raise BriefError('No modules')
    seen_modules, seen_fields = set(), set()
    for module in modules:
        if module.get('id') in seen_modules:
            raise BriefError('Duplicate module')
        seen_modules.add(module['id'])
        for item in module.get('fields', []):
            key = item.get('id')
            if not isinstance(key, str) or key in seen_fields:
                raise BriefError('Duplicate/invalid field')
            seen_fields.add(key)
            opts = item.get('options')
            if opts is not None:
                values = [o['value'] for o in opts]
                if len(set(values)) != len(values):
                    raise BriefError('Duplicate option')
            if item.get('depends_on'):
                if not all(parent in seen_fields or any(parent == f['id'] for m in modules for f in m['fields'])
                           for parent in item['depends_on']):
                    raise BriefError('Unknown dependency')
    return data


def active_fields(schema: dict, phase: str) -> list[dict]:
    if phase not in PHASES:
        raise BriefError('Invalid phase')
    return [dict(field, module=mod['id']) for mod in schema['modules']
            if phase in mod['modes'] for field in mod['fields']
            if phase in field.get('modes', mod['modes'])]


def _dep_passes(field: dict, known: dict) -> bool:
    return all(known.get(key) == value for key, value in field.get('depends_on', {}).items())


def _validated_value(field: dict, value) -> tuple[str, object]:
    """Apply the same value contract to known user input and submitted answers."""
    key = field['id']
    if field['type'] in ('short_text', 'long_text'):
        if not isinstance(value, str) or not value.strip() or len(value) > 6000:
            raise BriefError(f'Invalid text: {key}')
    elif field['type'] == 'single':
        choices = {o['value'] for o in field['options']}
        if not isinstance(value, str) or value not in choices:
            raise BriefError(f'Invalid option: {key}')
        if value == 'delegate':
            return 'delegated', None
    elif field['type'] in ('slider', 'integer'):
        if type(value) is not int or value < field['min'] or value > field['max'] or (value-field['min'])%field['step']:
            raise BriefError(f'Invalid number: {key}')
    else:
        raise BriefError('Unknown field type')
    return 'answered', value


def plan(context: dict, schema: dict | None = None) -> dict:
    """Return a declarative local-first plan, never a rendered form.

    Context-known values must originate in actual user input; this helper cannot
    authenticate them. The caller must not pass inferred defaults as 'known'.
    """
    schema = schema or read_schema()
    phase = context.get('phase')
    if phase not in PHASES and phase != 'undecided':
        raise BriefError('Missing phase')
    revision = context.get('revision', 1)
    if type(revision) is not int or revision < 1:
        raise BriefError('Invalid revision')
    if context.get('cancelled'):
        return {'status': 'cancelled', 'phase': phase, 'revision': revision, 'fields': []}
    if context.get('guided_requested') is not True:
        return {'status': 'direct', 'phase': phase, 'revision': revision, 'fields': [],
                'reason': 'guided_not_requested'}
    if phase == 'undecided':
        chooser = {'id':'phase','label':'Hvad vil du gøre?', 'type':'single',
                   'required':True,'options': [
                     {'value':'create','label':'Skab billede'},
                     {'value':'edit','label':'Redigér billede'},
                     {'value':'review','label':'Gennemgå billede'},
                     {'value':'prompt_only','label':'Kun prompt'},
                     {'value':'deliver','label':'Forbered levering'}]}
        return {'status':'choose_phase','phase':phase,'revision':revision,
                'fields':[chooser], 'groups':[[chooser]],
                'host_ui_status':'NOT_VERIFIED',
                'same_panel_fresh_model_adaptation':'UNVERIFIED'}
    known = context.get('known', {})
    if not isinstance(known, dict):
        raise BriefError('Invalid known input')
    fields = [f for f in active_fields(schema, phase)
              if not f.get('activate_only_if') or context.get(f['activate_only_if']) is True]
    visible = []
    for field in fields:
        if field['id'] in known and known[field['id']] is not None:
            continue
        if not _dep_passes(field, known) and field.get('depends_on'):
            continue
        visible.append(field)
    groups = [visible[i:i+4] for i in range(0, len(visible), 4)]
    return {'status': 'guided', 'phase': phase, 'revision': revision,
            'fields': visible, 'groups': groups, 'known': known,
            'host_ui_status': 'NOT_VERIFIED',
            'same_panel_fresh_model_adaptation': 'UNVERIFIED'}


def normalize_submission(context: dict, payload: dict, schema: dict | None = None) -> dict:
    """Revalidate one final submit; no UI, persistent store or side effect."""
    schema = schema or read_schema()
    if not isinstance(context, dict):
        raise BriefError('Context object required')
    phase = context.get('phase')
    if phase not in PHASES and phase != 'undecided':
        raise BriefError('Missing phase')
    if context.get('guided_requested') is not True:
        raise BriefError('Direct path cannot accept a synthetic guided submission')
    revision = context.get('revision', 1)
    if type(revision) is not int or revision < 1:
        raise BriefError('Invalid revision')
    if not isinstance(payload, dict) or type(payload.get('revision')) is not int or payload['revision'] != revision:
        raise BriefError('Stale/missing revision')
    if context.get('cancelled') is True or payload.get('cancelled') is True:
        return {'status': 'cancelled', 'phase': phase, 'revision': revision,
                'answers': {}, 'action': 'none'}
    if phase == 'undecided':
        phase = payload.get('phase')
        if phase not in PHASES:
            raise BriefError('Final phase not selected')
        expected = {'create':'generate_native','edit':'edit_native',
                    'review':'review_only','prompt_only':'deliver_prompt',
                    'deliver':'deliver_only'}[phase]
        if payload.get('final_action') != expected:
            raise BriefError('Unapproved action for open guided brief')
        context = dict(context, phase=phase, requested_output={
            'create':'image','edit':'image','review':'review',
            'prompt_only':'prompt','deliver':'deliver'}[phase])
    if payload.get('phase') != phase:
        raise BriefError('Phase mismatch')
    answers = payload.get('answers')
    if not isinstance(answers, dict):
        raise BriefError('Missing answers map')
    fields = [f for f in active_fields(schema, phase)
              if not f.get('activate_only_if') or context.get(f['activate_only_if']) is True]
    by_id = {f['id']: f for f in fields}
    if set(answers) - set(by_id):
        raise BriefError('Unknown/foreign field in submit')
    known = context.get('known', {})
    if not isinstance(known, dict):
        raise BriefError('Invalid known')
    if set(known) - set(by_id):
        raise BriefError('Unknown/foreign context field')
    result, states = {}, {}
    for key, value in known.items():
        state, value = _validated_value(by_id[key], value)
        if state == 'answered':
            result[key] = value
            states[key] = 'user_context'
        else:
            states[key] = state
    locked = set(context.get('locked_fields', []))
    unlocked = set(context.get('unlocked_fields', []))
    if not locked.issubset(by_id) or not unlocked.issubset(by_id):
        raise BriefError('Unknown lock field')
    pending = {}
    for key, ans in answers.items():
        field = by_id[key]
        if key in locked and key not in unlocked:
            raise BriefError(f'Field is locked: {key}')
        if not isinstance(ans, dict) or ans.get('state') not in STATES:
            raise BriefError(f'Invalid answer state: {key}')
        state = ans['state']
        if state == 'cancelled':
            raise BriefError('Use explicit top-level cancel flag')
        if state == 'unanswered':
            continue
        if state == 'omitted':
            if ans.get('origin') != 'submitted':
                raise BriefError(f'Explicit omission needs submitted origin: {key}')
            if field.get('required') and _dep_passes(field, result):
                raise BriefError(f'Required field cannot be omitted: {key}')
            pending[key] = (state, None)
            continue
        if ans.get('origin') != 'submitted':
            raise BriefError(f'Unsubmitted/default input: {key}')
        if state == 'answered':
            if ans.get('interacted') is not True and ans.get('explicit_confirmed') is not True:
                raise BriefError(f'No explicit interaction/confirmation: {key}')
            state, value = _validated_value(field, ans.get('value'))
            pending[key] = (state, value)
        elif state in ('unknown', 'delegated'):
            if ans.get('value') is not None:
                raise BriefError(f'Unknown/delegated must have null value: {key}')
            pending[key] = (state, None)
    # A user-supplied free-text change to the whole task must trigger fresh
    # model assessment, not auto-execution using an outdated phase.  The model
    # (not this helper) must identify that semantic change; this envelope
    # validates that its claimed evidence is actually submitted user text.
    override = payload.get('intent_override')
    if override is not None:
        if not isinstance(override, dict) or set(override) != {'source_field', 'evidence_text', 'new_task'}:
            raise BriefError('Malformed intent override')
        source = override['source_field']
        if source != 'extra' or source not in pending or pending[source][0] != 'answered':
            raise BriefError('Intent override has no submitted source')
        actual = pending[source][1]
        if override['evidence_text'] != actual or not isinstance(override['new_task'], str) or not override['new_task'].strip():
            raise BriefError('Intent override does not match submitted text')
        return {'status':'requires_fresh_model_assessment','phase':phase,
                'revision':revision,'action':'none','actual_user_text':actual,
                'hinted_new_task':override['new_task']}
    # Dependency visibility must be evaluated against final selections, not stale defaults.
    future = dict(result)
    for key, (state, value) in pending.items():
        if state == 'answered':
            future[key] = value
        elif state in ('omitted', 'unknown', 'delegated'):
            future.pop(key, None)
    # Remove existing dependent values when a user changes their parent choice.
    for key, field in by_id.items():
        if key in result and field.get('depends_on') and not _dep_passes(field, future):
            if key in locked and key not in unlocked:
                raise BriefError(f'New choice contradicts locked dependent field: {key}')
            result.pop(key, None)
            states.pop(key, None)
    for key, (state, value) in pending.items():
        field = by_id[key]
        if field.get('depends_on') and not _dep_passes(field, future):
            raise BriefError(f'Inactive conditional field: {key}')
        if state == 'answered':
            result[key] = value
        elif state == 'omitted':
            result.pop(key, None)
        elif state in ('unknown', 'delegated'):
            result.pop(key, None)
        states[key] = state
    # Recheck required visible fields after combining actual known + confirmed submit.
    for key, field in by_id.items():
        if field.get('required') and _dep_passes(field, result):
            if key not in result:
                if states.get(key) == 'delegated' and key == 'subject' and phase in ('create', 'prompt_only'):
                    continue  # An explicit user delegation; model chooses a new subject.
                raise BriefError(f'Missing required field: {key}')
    if phase in ('edit', 'review', 'deliver') and context.get('source_verified') is not True:
        action = 'request_source'
    else:
        request = context.get('requested_output')
        intended = {'create':'image','edit':'image','review':'review',
                    'prompt_only':'prompt','deliver':'deliver'}[phase]
        if request != intended:
            raise BriefError('Operation not authorized by the actual request')
        action = {'create':'generate_native','edit':'edit_native','review':'review_only',
                  'prompt_only':'deliver_prompt','deliver':'deliver_only'}[phase]
    if phase == 'edit' and context.get('protected_existing_text') and result.get('text_policy') == 'none':
        raise BriefError('Text policy conflicts with protected existing text')
    return {'status':'committed','phase':phase,'revision':revision,
            'answers':result,'answer_states':states,'action':action,
            'source_verified':context.get('source_verified') is True}


def select_recipe(preset_id: int, path: Path = RECIPES) -> dict:
    """Return one *source card*, not a consent, UI preview or prompt override."""
    if type(preset_id) is not int or not (1 <= preset_id <= 50):
        raise BriefError('Preset must be a numbered ID 1–50')
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    recipes = data.get('recipes', [])
    if len(recipes) != 50 or len({r.get('id') for r in recipes}) != 50:
        raise BriefError('Preset catalogue incomplete')
    match = next((r for r in recipes if r.get('id') == preset_id), None)
    if match is None:
        raise BriefError('Unknown preset')
    return {k: match[k] for k in ('id','source_title','source_page','family','purpose',
                                  'distinctive_lever','craft_checks','defaults','source_status')}


def main(argv=None):
    parser = argparse.ArgumentParser(description='Offline brief-contract probe (no UI/model/MCP)')
    parser.add_argument('command', choices=['plan', 'validate', 'schema'])
    parser.add_argument('--input', help='JSON file with {context,payload}; no private data needed')
    args = parser.parse_args(argv)
    data = json.loads(Path(args.input).read_text()) if args.input else {}
    if args.command == 'plan': out = plan(data['context'])
    elif args.command == 'validate': out = normalize_submission(data['context'], data['payload'])
    else: out = read_schema()
    print(json.dumps(out, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
