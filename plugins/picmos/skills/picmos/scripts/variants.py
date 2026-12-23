"""Compare declared concept fingerprints. Not perceptual similarity, originality or quality."""
AXES=('idea','action','viewpoint','composition','medium','causal_detail')

def compare_directions(a,b,*,locked_fields=()):
    if not isinstance(a,dict) or not isinstance(b,dict):raise ValueError('DIRECTION_OBJECTS_REQUIRED')
    for candidate in (a,b):
        if any(not isinstance(candidate.get(k),str) or not candidate[k].strip() for k in AXES):
            return {'relation':'UNKNOWN','reason':'INCOMPLETE_FINGERPRINT','semantic_review':'REQUIRED'}
    changed=[k for k in AXES if a[k].strip().casefold()!=b[k].strip().casefold()]
    conflicts=[k for k in locked_fields if a.get(k)!=b.get(k)]
    cosmetic=[k for k in ('palette','finish','decoration') if a.get(k)!=b.get(k)]
    return {'relation':'LOCK_CONFLICT' if conflicts else ('DECLARED_DIRECTION_CHANGE' if changed else ('COSMETIC_ONLY' if cosmetic else 'SAME_DECLARED_DIRECTION')),
            'changed_axes':changed,'cosmetic_changes':cosmetic,'lock_conflicts':conflicts,
            'semantic_review':'REQUIRED','image_comparison':'NOT_RUN','originality':'NOT_ESTABLISHED'}
