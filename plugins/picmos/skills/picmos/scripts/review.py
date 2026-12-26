"""Read-only binding and coverage of review declarations; never an image-quality judge."""
from __future__ import annotations
import re
from contracts import assess_checks
from preserve import read_png


def bound_review(candidate_path, review, requirements, *, source_path=None):
    """Validate actual file identity plus caller review declarations, not their truth."""
    if not isinstance(review, dict):
        raise ValueError('REVIEW_OBJECT_REQUIRED')
    allowed={'candidate_sha256','source_sha256','reviewer','checks'}
    if set(review)-allowed:raise ValueError('UNKNOWN_REVIEW_FIELD')
    for name in ('candidate_sha256',):
        if not isinstance(review.get(name),str) or not re.fullmatch('[0-9a-f]{64}', review[name]):raise ValueError('HASH_REQUIRED:'+name)
    if not isinstance(review.get('reviewer'),str) or not review['reviewer'].strip():raise ValueError('REVIEWER_DECLARATION_REQUIRED')
    _, actual=read_png(candidate_path,pixel_exact=False)
    issues=[]
    if actual!=review['candidate_sha256']:issues.append('STALE_CANDIDATE')
    source_hash=None
    if source_path is not None:
        _,source_hash=read_png(source_path,pixel_exact=False)
        if source_hash!=review.get('source_sha256'):issues.append('STALE_OR_UNBOUND_SOURCE')
    elif review.get('source_sha256') is not None:issues.append('SOURCE_FILE_NOT_SUPPLIED')
    coverage=assess_checks(review.get('checks'),requirements)
    return {'file_binding':'FAIL' if issues else 'PASS','binding_issues':issues,
            'declaration_coverage':coverage['status'],'coverage_issues':coverage['issues'],
            'candidate_sha256':actual,'source_sha256':source_hash,
            'usable_record':not issues and coverage['status']=='PASS',
            'validation':'FILE_IDENTITY_AND_DECLARATION_COVERAGE_ONLY',
            'review_truth':'NOT_VALIDATED','reviewer_identity':'DECLARED_NOT_AUTHENTICATED',
            'image_quality':'NOT_INFERRED','owner_acceptance':'NOT_INFERRED'}
