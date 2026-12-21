#!/usr/bin/env python3
"""Read-only intended/observed plugin comparison. No network or target execution.

This compares supplied bytes and source-reader captures. It does not authenticate
captures, attest a Creator write, or test model behavior. Keep input build
validation separate. Python >=3.10; standard library plus the bundled packager.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any
import package_skill as package

MAX_CAPTURE = 64 * 1024 * 1024
MANIFESTS = {'plugin.json', '.codex-plugin/plugin.json'}
META = {'name', 'version', 'description', 'author', 'homepage', 'repository', 'license', 'keywords'}
ABSENT = object()


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(',', ':'), allow_nan=False).encode('utf-8')


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def summary(value: Any) -> dict:
    # Do not leak new email addresses, credentials, source contents or prompt text.
    if value is ABSENT:
        return {'present': False}
    return {'present': True, 'type': type(value).__name__, 'sha256': digest(canonical(value))}


def differences(before: Any, after: Any, path: str = '') -> list[dict]:
    if type(before) is type(after) and isinstance(before, dict):
        found = []
        for key in sorted(before.keys() | after.keys()):
            part = key.replace('~', '~0').replace('/', '~1')
            found += differences(before.get(key, ABSENT), after.get(key, ABSENT), path + '/' + part)
        return found
    if before is ABSENT and after is ABSENT:
        return []
    if before is not ABSENT and after is not ABSENT and type(before) is type(after) and canonical(before) == canonical(after):
        return []
    return [{'path': path or '/', 'before': summary(before), 'after': summary(after)}]


def view(data: dict[str, bytes], require_skills: bool = True) -> dict:
    root = package.json_mapping(data['plugin.json'], 'plugin.json') if 'plugin.json' in data else None
    overlay = package.json_mapping(data['.codex-plugin/plugin.json'], 'overlay') if '.codex-plugin/plugin.json' in data else None
    require(root is not None or overlay is not None, 'manifest_missing')
    if root is not None:
        require(root.get('$schema') == package.PORTABLE_SCHEMA, 'unrecognized_portable_schema')
        extensions = root.get('extensions', {})
        require(isinstance(extensions, dict), 'extensions_not_object')
        inline = extensions.get('com.openai', ABSENT)
        require(inline is ABSENT or isinstance(inline, dict), 'com.openai_not_object')
        selected = inline if inline is not ABSENT else (overlay or {})
        origin = 'inline' if inline is not ABSENT else 'overlay'
        other = {k: v for k, v in extensions.items() if k != 'com.openai'}
        identity = {k: v for k, v in root.items() if k not in {'$schema', 'extensions'}}
    else:
        selected = overlay
        identity = {k: v for k, v in overlay.items() if k in META}
        other = overlay.get('extensions', {})
        origin = 'compatibility'
    if origin != 'inline':
        require(selected.get('skills', './skills/') in ('./skills', './skills/'), 'custom_legacy_skill_discovery_not_supported')
        selected = {k: v for k, v in selected.items() if k not in META | {'$schema', 'skills', 'mcpServers', 'extensions'}}
    require(isinstance(selected.get('interface', {}), dict), 'interface_not_object')
    names = sorted(p.split('/')[1] for p in data if p.startswith('skills/') and p.count('/') == 2 and p.endswith('/SKILL.md'))
    if require_skills:
        require(bool(names), 'conversion_requires_actual_skills')
    return {'root': root, 'overlay': overlay, 'origin': origin, 'skills': names,
            'effective': {'identity': identity, 'openai': selected, 'other_extensions': other}}


def collect(capture: dict) -> tuple[dict, dict[str, bytes], dict[str, int], list[str]]:
    """A raw default-offset response, or {batches:[{offset,response},...]}."""
    require(isinstance(capture, dict), 'capture_not_object')
    batches = capture.get('batches', [{'offset': 0, 'response': capture}])
    require(isinstance(batches, list) and 0 < len(batches) <= 100, 'invalid_batch_count')
    metadata = None
    inventory: dict[str, int] = {}
    content: dict[str, bytes] = {}
    pages: dict[int, tuple[list[dict], Any]] = {}
    incomplete = []
    for batch in batches:
        require(isinstance(batch, dict), 'batch_not_object')
        offset = batch.get('offset')
        require(type(offset) is int and offset >= 0, 'batch_offset_required')
        response = batch.get('response')
        require(isinstance(response, dict), 'response_not_object')
        require(not response.get('error'), 'tool_error_in_capture')
        source = response.get('result', response)
        require(isinstance(source, dict), 'source_not_object')
        plugin = source.get('plugin')
        require(isinstance(plugin, dict), 'plugin_metadata_missing')
        require(all(isinstance(plugin.get(k), str) and plugin[k].strip() for k in ('plugin_id', 'current_release_id', 'name', 'version')), 'plugin_identity_incomplete')
        if metadata is None:
            metadata = plugin
        require(canonical(plugin) == canonical(metadata), 'mixed_plugin_or_release_snapshot')
        listing = source.get('files')
        require(isinstance(listing, list) and len(listing) <= package.MAX_FILES, 'invalid_inventory')
        batch_names = []
        for row in listing:
            require(isinstance(row, dict) and isinstance(row.get('path'), str), 'invalid_file_entry')
            name, size = row['path'], row.get('size_bytes')
            package.safe_path(name)
            require(type(size) is int and 0 <= size <= package.MAX_FILE, 'invalid_file_size')
            require(name not in batch_names, 'duplicate_file_in_page')
            batch_names.append(name)
            require(name not in inventory or inventory[name] == size, 'conflicting_inventory_size')
            inventory[name] = size
        nxt = source.get('next_offset', 'UNKNOWN')
        require(nxt is None or nxt == 'UNKNOWN' or (type(nxt) is int and nxt > offset), 'invalid_next_offset')
        page = (listing, nxt)
        require(offset not in pages or canonical(pages[offset]) == canonical(page), 'inconsistent_page_inventory')
        pages[offset] = page
        texts = source.get('contents', {})
        require(isinstance(texts, dict), 'contents_not_object')
        for name, text in texts.items():
            require(isinstance(name, str) and isinstance(text, str), 'contents_must_be_utf8_text')
            package.safe_path(name)
            raw = text.encode('utf-8')
            require(len(raw) <= package.MAX_FILE, 'content_too_large')
            require(name not in content or content[name] == raw, 'conflicting_content_between_reads')
            content[name] = raw
    package.check_names(list(inventory))
    require(len(inventory) <= package.MAX_FILES and sum(inventory.values()) <= package.MAX_TOTAL, 'inventory_over_local_limit')
    for name, raw in content.items():
        require(name in inventory and len(raw) == inventory[name], 'content_inventory_mismatch')
    offset, visited = 0, set()
    while True:
        if offset not in pages:
            incomplete.append('inventory_page_missing'); break
        visited.add(offset)
        nxt = pages[offset][1]
        if nxt is None:
            break
        if nxt == 'UNKNOWN':
            incomplete.append('pagination_completion_unknown'); break
        if nxt in visited:
            raise ValueError('pagination_cycle')
        offset = nxt
    if set(pages) - visited:
        incomplete.append('unlinked_inventory_pages')
    return metadata, content, inventory, incomplete


def overlay_diff(expected: dict, observed: dict, root: dict | None) -> tuple[list, list]:
    raw = differences(expected, observed)
    recognized, material = [], []
    for item in raw:
        if item['path'] == '/interface/capabilities' and root is not None:
            a = expected.get('interface', {}).get('capabilities', ABSENT)
            b = observed.get('interface', {}).get('capabilities', ABSENT)
            inline = root.get('extensions', {}).get('com.openai')
            # A single documented observation, only in the ignored legacy overlay.
            if isinstance(inline, dict) and ((a is ABSENT and b == []) or (b is ABSENT and a == [])):
                recognized.append({**item, 'rule': 'ignored_overlay_empty_capabilities',
                                   'scope': 'Recorded representation difference, not blanket host conformance.'})
                continue
        material.append(item)
    return material, recognized


def compare(expected_data: dict[str, bytes], capture: dict, plugin_id: str, release_id: str,
            expected_skills: list[str], observed_data: dict[str, bytes] | None = None,
            archive_release_id: str | None = None, expected_context: dict | None = None) -> dict:
    require(isinstance(plugin_id, str) and bool(plugin_id.strip()) and
            isinstance(release_id, str) and bool(release_id.strip()), 'expected_identity_and_release_required')
    require(isinstance(expected_skills, list) and expected_skills and
            all(isinstance(n, str) and n for n in expected_skills) and
            len(set(expected_skills)) == len(expected_skills), 'explicit_expected_skills_required')
    package.check_names(list(expected_data))
    expected = view(expected_data)
    require(expected['skills'] == sorted(expected_skills), 'intended_skill_set_mismatch')
    metadata, contents, inventory, incomplete = collect(capture)
    inventory_complete = not incomplete
    problems: list[dict] = []
    norms: list[dict] = []
    def issue(layer, path, kind):
        problems.append({'layer': layer, 'path': path, 'kind': kind})
    for key, value in [('plugin_id', plugin_id), ('current_release_id', release_id),
                       ('name', expected['effective']['identity'].get('name')),
                       ('version', expected['effective']['identity'].get('version'))]:
        if metadata.get(key) != value:
            issue('identity', key, 'identity_or_release_mismatch')
    context_checks = {}
    if expected_context is not None:
        require(isinstance(expected_context, dict) and bool(expected_context) and
                not (set(expected_context) - {'scope', 'discoverability', 'workspace_id'}), 'invalid_expected_context')
        for key, value in expected_context.items():
            require(value is None or (isinstance(value, str) and bool(value)), 'invalid_context_value')
            if key not in metadata:
                context_checks[key] = 'UNVERIFIED'
                incomplete.append('account_context_not_observed:' + key)
            elif type(metadata[key]) is not type(value) or metadata[key] != value:
                context_checks[key] = 'FAIL'
                issue('identity', key, 'account_context_changed')
            else:
                context_checks[key] = 'PASS'
    actual_names = sorted(p.split('/')[1] for p in inventory if p.startswith('skills/') and p.count('/') == 2 and p.endswith('/SKILL.md'))
    if set(actual_names) - set(expected_skills):
        issue('content', 'skills/', 'unexpected_observed_skill')
    if set(expected_skills) - set(actual_names):
        if inventory_complete:
            issue('content', 'skills/', 'expected_skill_missing')
        else:
            incomplete.append('skill_inventory_incomplete')
    if observed_data is not None:
        require(archive_release_id == release_id, 'archive_release_binding_required')
        package.check_names(list(observed_data))
        require({p: len(b) for p, b in observed_data.items()} == inventory, 'archive_inventory_mismatch')
        require(all(observed_data.get(p) == b for p, b in contents.items()), 'archive_text_readback_mismatch')
        contents = observed_data
    missing = sorted(set(expected_data) - set(inventory))
    extra = sorted(set(inventory) - set(expected_data))
    for path in missing:
        if inventory_complete:
            issue('content', path, 'file_missing')
        else:
            incomplete.append('expected_file_not_observed')
    for path in extra:
        if path != '.codex-plugin/plugin.json' or expected['root'] is None:
            issue('content', path, 'unexpected_file')
    unread = sorted(set(inventory) - set(contents))
    if unread:
        incomplete.append('file_bytes_not_read')
    file_checks = []
    for path in sorted(set(expected_data) & set(contents)):
        if path in MANIFESTS:
            continue
        match = expected_data[path] == contents[path]
        file_checks.append({'path': path, 'status': 'PASS' if match else 'FAIL',
                            'expected_sha256': digest(expected_data[path]), 'observed_sha256': digest(contents[path])})
        if not match:
            issue('content', path, 'bytes_changed')
    needed_manifests = set(inventory) & MANIFESTS
    manifest_inventory_uncertain = bool((set(expected_data) & MANIFESTS) - set(inventory)) and not inventory_complete
    manifest_bytes_unread = not needed_manifests.issubset(contents)
    manifest_uncertain = manifest_inventory_uncertain or manifest_bytes_unread
    if manifest_inventory_uncertain:
        incomplete.append('manifest_inventory_incomplete')
    if manifest_bytes_unread:
        incomplete.append('manifest_content_not_read')
    selected_root_unread = 'plugin.json' in inventory and 'plugin.json' not in contents
    selected_root_unknown = manifest_inventory_uncertain and 'plugin.json' not in contents
    if not needed_manifests or selected_root_unread or selected_root_unknown or not (set(contents) & MANIFESTS):
        observed = None
    else:
        # Inspect known effective root now; an unread fallback must not hide drift.
        # Empty placeholders are only for discovery, never for parsing manifests.
        observed = view({p: contents.get(p, b'') for p in inventory
                         if p not in MANIFESTS or p in contents}, require_skills=False)
        for d in differences(expected['effective'], observed['effective']):
            problems.append({'layer': 'metadata', 'kind': 'effective_configuration_changed', **d})
        expected_overlay = expected['overlay']
        observed_overlay = observed['overlay']
        if observed_overlay is not None:
            if expected_overlay is None:
                require(expected['root'] is not None, 'unexpected_overlay_context')
                expected_overlay = {k: v for k, v in expected['root'].items() if k in META}
                inline = expected['root'].get('extensions', {}).get('com.openai', {})
                expected_overlay.update(inline)
                expected_overlay['skills'] = './skills/'
                norms.append({'path': '.codex-plugin/plugin.json', 'rule': 'host_added_compatibility_file'})
            material, allowed = overlay_diff(expected_overlay, observed_overlay, observed['root'])
            norms.extend({'file': '.codex-plugin/plugin.json', **x} for x in allowed)
            problems.extend({'layer': 'metadata', 'kind': 'legacy_configuration_changed', 'file': '.codex-plugin/plugin.json', **x} for x in material)
    metadata_bad = any(x['layer'] == 'metadata' for x in problems)
    content_bad = any(x['layer'] == 'content' for x in problems)
    identity_bad = any(x['layer'] == 'identity' for x in problems)
    status = 'FAIL' if problems else 'UNVERIFIED' if incomplete else 'PASS'
    fingerprint = digest(canonical({p: digest(b) for p, b in sorted(expected_data.items())}))
    return {'status': status, 'scope': 'LOCAL_INTENDED_OBSERVED_COMPARISON_NOT_HOST_ATTESTATION',
            'expected_snapshot_sha256': fingerprint, 'capture_sha256': digest(canonical(capture)),
            'expected_plugin_id': plugin_id, 'expected_release_id': release_id,
            'identity_status': 'FAIL' if identity_bad else 'PASS',
            'content_status': 'FAIL' if content_bad else 'UNVERIFIED' if unread or missing or incomplete else 'PASS',
            'metadata_status': 'FAIL' if metadata_bad else 'UNVERIFIED' if observed is None or manifest_uncertain else 'PASS',
            'inventory_complete': inventory_complete, 'context_checks': context_checks,
            'context_status': 'NOT_RUN' if expected_context is None else 'FAIL' if 'FAIL' in context_checks.values() else 'UNVERIFIED' if 'UNVERIFIED' in context_checks.values() else 'PASS',
            'expected_skills': sorted(expected_skills), 'observed_skills': actual_names,
            'file_checks': file_checks, 'unread_files': unread, 'incomplete': sorted(set(incomplete)),
            'differences': problems, 'normalizations': norms,
            'scope_and_audience_observed': {k: metadata[k] for k in ('scope', 'discoverability') if k in metadata},
            'writes_performed': False, 'capture_authenticity': 'NOT_ATTESTED',
            'creator_acceptance': 'NOT_ATTESTED_BY_THIS_SCRIPT', 'native_behavior': 'NOT_RUN'}


def read_capture(path: Path) -> dict:
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= MAX_CAPTURE, 'regular_bounded_capture_required')
    return package.json_mapping(path.read_bytes(), 'readback_capture')


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('expected', type=Path, help='Exact intended full plugin ZIP or directory, never just an update delta')
    p.add_argument('capture', type=Path, help='get_plugin_files result or batches with actual request offsets')
    p.add_argument('--plugin-id', required=True)
    p.add_argument('--release-id', required=True)
    p.add_argument('--expect', action='append', required=True, help='Expected Skill; repeat for bundles')
    p.add_argument('--observed-archive', type=Path, help='Optional complete read-back ZIP or directory')
    p.add_argument('--archive-release-id', help='Release returned with that actual archive; not a guessed binding')
    p.add_argument('--expected-context', type=Path, help='Optional pre-write scope/discoverability/workspace_id JSON to preserve; not authorization')
    a = p.parse_args()
    try:
        expected, _ = package.plugin_data(a.expected)
        observed = package.plugin_data(a.observed_archive)[0] if a.observed_archive else None
        out = compare(expected, read_capture(a.capture), a.plugin_id, a.release_id, a.expect, observed, a.archive_release_id, read_capture(a.expected_context) if a.expected_context else None)
    except (ValueError, OSError, TypeError, KeyError, UnicodeError, package.Invalid, package.Blocked) as e:
        out = {'status': 'FAIL', 'scope': 'LOCAL_CAPTURE_VALIDATION', 'error': str(e),
               'writes_performed': False, 'creator_acceptance': 'NOT_ATTESTED_BY_THIS_SCRIPT', 'native_behavior': 'NOT_RUN'}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return {'PASS': 0, 'FAIL': 1, 'UNVERIFIED': 3}[out['status']]


if __name__ == '__main__':
    raise SystemExit(main())
