"""Read-only exact-grid diagnostics. Counts/bounds are not semantic quality or identity."""
from PIL import Image,ImageChops
from preserve import read_png


def compare_files(source_path,candidate_path,support_path=None):
    s,sh=read_png(source_path);c,ch=read_png(candidate_path)
    base={'source_sha256':sh,'candidate_sha256':ch,'file_bytes_equal':sh==ch,
          'requested_edit_success':'NOT_REVIEWED','identity':'NOT_VALIDATED','visual_quality':'NOT_REVIEWED'}
    reasons=[]
    if s.mode not in ('RGB','RGBA') or c.mode!=s.mode:reasons.append('MODE_MISMATCH_OR_UNSUPPORTED')
    # RGB samples alone omit opacity supplied by a PNG transparency key.
    if s.mode == c.mode == 'RGB' and s.info.get('transparency') != c.info.get('transparency'):
        reasons.append('TRANSPARENCY_BINDING_MISMATCH')
    if s.size!=c.size:reasons.append('GRID_MISMATCH')
    if any(im.getexif().get(274,1)!=1 for im in (s,c)):reasons.append('ORIENTATION_NOT_NORMALIZED')
    if s.info.get('icc_profile')!=c.info.get('icc_profile'):reasons.append('ICC_BINDING_MISMATCH')
    if reasons:return {**base,'comparison':'INCOMPARABLE','reasons':reasons,'outside_support':'NOT_CHECKED'}
    diff=ImageChops.difference(s,c)
    magnitude=Image.new('L',s.size)
    for band in diff.split():magnitude=ImageChops.lighter(magnitude,band)
    changed=magnitude.point(lambda p:255 if p else 0)
    count=changed.histogram()[255]
    result={**base,'comparison':'MEASURED','reasons':[],'changed_pixels':count,
            'changed_bbox':list(changed.getbbox()) if count else None,
            'change_kind':'DECODED_PIXELS_CHANGED' if count else 'NO_DECODED_PIXEL_CHANGE',
            'max_channel_difference':[b.getextrema()[1] for b in diff.split()],
            'outside_support':'NOT_SPECIFIED','color_interpretation':'SAME_ICC_BYTES_NOT_VALIDATED'}
    if support_path is not None:
        m,mh=read_png(support_path)
        if m.mode!='L' or m.size!=s.size:raise ValueError('SUPPORT_GRID_OR_MODE')
        if m.getexif().get(274,1)!=1:raise ValueError('SUPPORT_ORIENTATION')
        hist=m.histogram()
        if any(hist[1:255]):raise ValueError('BINARY_SUPPORT_REQUIRED')
        outside=ImageChops.multiply(changed,ImageChops.invert(m));outside_count=outside.histogram()[255]
        result.update({'support_sha256':mh,'protected_pixels':hist[0],'outside_changed_pixels':outside_count,
                       'inside_changed_pixels':count-outside_count,
                       'outside_changed_bbox':list(outside.getbbox()) if outside_count else None,
                       'outside_support':'NO_PROTECTED_PIXELS' if hist[0]==0 else ('FAIL' if outside_count else 'PASS'),
                       'support_semantics':'CALLER_MUST_VERIFY'})
    return result


def main():
    import argparse,json
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('candidate');p.add_argument('--support')
    a=p.parse_args()
    try:r=compare_files(a.source,a.candidate,a.support)
    except (ValueError,OSError) as exc:p.exit(2,str(exc)+'\n')
    print(json.dumps(r,ensure_ascii=False,indent=2))
    raise SystemExit(1 if r['comparison']=='INCOMPARABLE' or r['outside_support']=='FAIL' else 0)
if __name__=='__main__':main()
