"""Task-local series declarations; no generation, upload, approval or background work."""
from copy import deepcopy
from contracts import work_order_report,source_registry


def series_order(rows,shared=None,available_sources=()):
    if not isinstance(rows,list) or not rows:raise ValueError('NONEMPTY_ROWS_REQUIRED')
    if shared is None:shared={}
    if not isinstance(shared,dict):raise ValueError('SHARED_OBJECT_REQUIRED')
    available_sources=source_registry(available_sources)
    shared_locks=shared.get('protected',[])
    if not isinstance(shared_locks,list) or any(not isinstance(x,str) or not x.strip() for x in shared_locks):raise ValueError('INVALID_SHARED_LOCKS')
    seen=set();planned=[]
    for row in rows:
        if not isinstance(row,dict):raise ValueError('ROW_OBJECT_REQUIRED')
        rid=row.get('id');action=row.get('action','generate')
        if not isinstance(rid,str) or not rid.strip() or rid in seen:raise ValueError('UNIQUE_ROW_ID_REQUIRED')
        seen.add(rid)
        if action not in ['reuse','crop','generate','replace']:raise ValueError('INVALID_ASSET_ACTION')
        for flag in ('source_approved','replacement_authorized'):
            if flag in row and type(row[flag]) is not bool:raise ValueError('INVALID_BOOLEAN:'+flag)
        if action in ['reuse','crop'] and row.get('source_id') not in available_sources:raise ValueError('ROW_SOURCE_UNRESOLVED')
        if action=='replace' and row.get('source_approved') is True and not (row.get('replacement_authorized') is True and isinstance(row.get('authorization_evidence'),str) and row['authorization_evidence'].strip()):raise ValueError('APPROVED_ASSET_REPLACEMENT_NOT_AUTHORIZED')
        brief=row.get('brief',{})
        if not isinstance(brief,dict):raise ValueError('ROW_BRIEF_OBJECT_REQUIRED')
        if 'protected' in brief and (not isinstance(brief['protected'],list) or any(not isinstance(x,str) or not x.strip() for x in brief['protected'])):raise ValueError('INVALID_ROW_LOCKS')
        order=deepcopy(shared);order.update(deepcopy(brief))
        if action in ('reuse','crop'):
            if 'operation' in brief and brief['operation']!='DELIVER':raise ValueError('REUSE_CROP_MUST_DELIVER')
            order['operation']='DELIVER'
        elif 'operation' not in order:order['operation']='CREATE'
        # A row may add locks, not silently remove shared protected content.
        shared_locks=shared.get('protected',[]);row_locks=order.get('protected',[])
        if isinstance(shared_locks,list) and isinstance(row_locks,list):order['protected']=list(dict.fromkeys(shared_locks+row_locks))
        report=work_order_report(order,available_sources)
        if report['status']!='PASS':raise ValueError(rid+':'+','.join(report['errors']))
        planned.append({'id':rid,'action':action,'source_id':row.get('source_id'),'brief':order,'requested_count':order.get('count',1)})
    return {'rows':planned,'requested_images':sum(r['requested_count'] for r in planned),'execution':'NOT_RUN','approval_authenticity':'CALLER_MUST_VERIFY'}


def series_coverage(plan,outputs):
    """Count unique declared files; does not establish their existence or their subjects."""
    if not isinstance(outputs,dict):raise ValueError('OUTPUT_MAPPING_REQUIRED')
    issues=[];used=set();matched=0
    expected={r['id'] for r in plan['rows']}
    for unknown in outputs.keys()-expected:issues.append(str(unknown)+':UNREQUESTED_ROW')
    for row in plan['rows']:
        paths=outputs.get(row['id'],[])
        if not isinstance(paths,list) or any(not isinstance(p,str) or not p for p in paths):issues.append(row['id']+':INVALID_PATHS');continue
        if len(paths)!=row['requested_count']:issues.append(row['id']+':COUNT_MISMATCH')
        for path in paths:
            if path in used:issues.append(row['id']+':DUPLICATE_FILE_REFERENCE')
            else:used.add(path);matched+=1
    return {'declared_file_coverage':'FAIL' if issues else 'PASS','issues':issues,'unique_declared_files':matched,
            'file_existence':'NOT_CHECKED','motif_and_panel_review':'NOT_RUN','owner_acceptance':'NOT_INFERRED'}


def series_file_coverage(plan,outputs,*,allow_content_reuse=False):
    """Read actual bounded PNGs. Distinct bytes/pixels are not distinct concepts or coherent style."""
    import hashlib,json
    from pathlib import Path
    from preserve import read_png
    if type(allow_content_reuse) is not bool:raise ValueError('REUSE_FLAG_BOOLEAN_REQUIRED')
    if not isinstance(plan,dict) or not isinstance(plan.get('rows'),list) or not plan['rows']:raise ValueError('VALID_PLAN_REQUIRED')
    ids=set()
    for row in plan['rows']:
        if not isinstance(row,dict):raise ValueError('INVALID_PLAN_ROW')
        ident=row.get('id');count=row.get('requested_count')
        if not isinstance(ident,str) or not ident.strip() or ident in ids:raise ValueError('UNIQUE_PLAN_ID_REQUIRED')
        ids.add(ident)
        if type(count) is not int or count<1:raise ValueError('VALID_PLAN_COUNT_REQUIRED')
    coverage=series_coverage(plan,outputs)
    issues=list(coverage['issues'])
    if allow_content_reuse:issues=[x for x in issues if not x.endswith(':DUPLICATE_FILE_REFERENCE')]
    records=[];hash_groups={}
    for row in plan['rows']:
        paths=outputs.get(row['id'],[])
        if not isinstance(paths,list):continue
        for path in paths:
            if not isinstance(path,str) or not path.strip():continue
            try:im,rawhash=read_png(path,pixel_exact=False)
            except (OSError,ValueError) as exc:
                issues.append(row['id']+':FILE_UNREADABLE_OR_UNSUPPORTED');continue
            # Indexed bytes alone omit the colours, and PNG tRNS changes decoded
            # alpha without changing stored channels. Interpret these mappings
            # before comparison; retain native precision for other image modes.
            decoded=im.convert('RGBA') if im.mode=='P' or 'transparency' in im.info else im
            identity=json.dumps({'mode':decoded.mode,'size':im.size,'orientation':im.getexif().get(274,1),
                'icc':hashlib.sha256(im.info.get('icc_profile',b'')).hexdigest()},sort_keys=True).encode()+decoded.tobytes()
            pixelhash=hashlib.sha256(identity).hexdigest()
            record={'row_id':row['id'],'path':str(Path(path).resolve()),'file_sha256':rawhash,'decoded_sha256':pixelhash,
                    'width':im.width,'height':im.height,'format':im.format or 'PNG'}
            records.append(record);hash_groups.setdefault(pixelhash,[]).append({'row_id':row['id'],'path':record['path']})
    duplicates=[g for g in hash_groups.values() if len(g)>1]
    if duplicates and not allow_content_reuse:issues.append('DUPLICATE_DECODED_CONTENT')
    return {'actual_file_coverage':'FAIL' if issues else 'PASS','issues':issues,'files':records,
            'unique_file_paths':len({r['path'] for r in records}),'unique_decoded_images':len(hash_groups),
            'duplicate_content_groups':duplicates,'content_reuse':'CALLER_ALLOWED' if allow_content_reuse else 'NOT_ALLOWED',
            'motif_diversity':'NOT_REVIEWED','series_coherence':'NOT_REVIEWED','native_origin':'NOT_ATTESTED'}
