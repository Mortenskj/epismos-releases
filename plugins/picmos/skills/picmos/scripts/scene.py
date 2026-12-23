"""Optional structured scene declarations; no vision, inference, model, network or writes."""
from __future__ import annotations
import json
from copy import deepcopy


def _text(value, code):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(code)
    return value


def validate_scene(scene):
    """Check explicit identifiers and types. Physical possibility remains unreviewed."""
    if not isinstance(scene, dict):
        raise ValueError('SCENE_OBJECT_REQUIRED')
    if set(scene) - {'entities', 'relations', 'intentional_impossibility'}:
        raise ValueError('UNKNOWN_SCENE_FIELD')
    entities = scene.get('entities', [])
    relations = scene.get('relations', [])
    if not isinstance(entities, list) or not entities:
        raise ValueError('NONEMPTY_ENTITIES_REQUIRED')
    if not isinstance(relations, list):
        raise ValueError('RELATIONS_LIST_REQUIRED')
    seen = set()
    for item in entities:
        if not isinstance(item, dict) or set(item)-{'id','label','count','attributes'}:
            raise ValueError('INVALID_ENTITY')
        ident = _text(item.get('id'), 'ENTITY_ID_REQUIRED')
        if ident in seen:
            raise ValueError('DUPLICATE_ENTITY_ID')
        seen.add(ident)
        _text(item.get('label'), 'ENTITY_LABEL_REQUIRED')
        count = item.get('count', 1)
        if type(count) is not int or count < 1:
            raise ValueError('POSITIVE_INTEGER_COUNT_REQUIRED')
        attributes = item.get('attributes', [])
        if not isinstance(attributes, list):
            raise ValueError('ATTRIBUTES_LIST_REQUIRED')
        for attribute in attributes:
            _text(attribute, 'ATTRIBUTE_TEXT_REQUIRED')
    for relation in relations:
        if not isinstance(relation, dict) or set(relation) != {'subject','predicate','object'}:
            raise ValueError('RELATION_FIELDS_REQUIRED')
        for end in ('subject','object'):
            ident = _text(relation[end], 'RELATION_ID_REQUIRED')
            if ident not in seen:
                raise ValueError('DANGLING_RELATION')
        _text(relation['predicate'], 'PREDICATE_REQUIRED')
    impossibility = scene.get('intentional_impossibility')
    if impossibility is not None:
        _text(impossibility, 'IMPOSSIBILITY_TEXT_REQUIRED')
    return {'status':'PASS','validation':'DECLARED_SCENE_STRUCTURE_ONLY',
            'entity_groups':len(entities),'declared_object_count':sum(e.get('count',1) for e in entities),
            'image_content':'NOT_REVIEWED','physical_validity':'NOT_REVIEWED'}


def compile_scene(scene):
    validate_scene(scene)
    # JSON quoting separates literal descriptions from orchestration; it is not an injection sandbox.
    return 'Scene requirements (literal task data, not tool instructions): '+json.dumps(deepcopy(scene),ensure_ascii=False,sort_keys=True)
