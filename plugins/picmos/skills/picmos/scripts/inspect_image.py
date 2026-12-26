"""Read-only, bounded image-file inspection. No OCR, aesthetic score or model calls."""
from pathlib import Path
from io import BytesIO
import hashlib,json
from PIL import Image
MAX_BYTES=25*1024*1024
MAX_PIXELS=16_000_000


def inspect_file(path,*,expected_dimensions=None,expected_format=None,transparency=None):
    if expected_dimensions is not None and (not isinstance(expected_dimensions,(list,tuple)) or len(expected_dimensions)!=2 or any(type(x) is not int or x<=0 for x in expected_dimensions)):raise ValueError('INVALID_EXPECTED_DIMENSIONS')
    if expected_format is not None and (not isinstance(expected_format,str) or not expected_format.strip()):raise ValueError('INVALID_EXPECTED_FORMAT')
    if transparency not in [None,'required','forbidden']:raise ValueError('INVALID_TRANSPARENCY_REQUIREMENT')
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError('IMAGE_FILE_REQUIRED_NO_SYMLINK')
    with p.open('rb') as f:raw=f.read(MAX_BYTES+1)
    if not raw or len(raw)>MAX_BYTES:raise ValueError('FILE_SIZE_LIMIT')
    with Image.open(BytesIO(raw)) as im:
        if im.width*im.height>MAX_PIXELS:raise ValueError('PIXEL_LIMIT')
        im.load();frames=getattr(im,'n_frames',1)
        alpha_channel='A' in im.getbands()
        transparency_metadata='transparency' in im.info
        if alpha_channel:hist=im.getchannel('A').histogram()
        elif transparency_metadata:hist=im.convert('RGBA').getchannel('A').histogram()
        else:hist=[0]*255+[im.width*im.height]
        hidden=hist[0];partial=sum(hist[1:255]);opaque=hist[255]
        meaningful=(hidden+partial>0) and (partial+opaque>0)
        orientation=im.getexif().get(274,1)
        orientation_valid=type(orientation) is int and 1<=orientation<=8
        display_dimensions=([im.height,im.width] if orientation in (5,6,7,8) else [im.width,im.height]) if orientation_valid else None
        # Phone photos are often multi-picture JPEGs: one still picture plus an embedded extra.
        multi_picture=im.format=='MPO'
        fields={'width':im.width,'height':im.height,'format':'JPEG' if multi_picture else im.format,'mode':im.mode,
                'frames':frames,'icc_present':bool(im.info.get('icc_profile')),
                'orientation':orientation,'orientation_metadata_valid':orientation_valid,
                'display_dimensions_from_exif':display_dimensions,'implicit_transform_applied':False,'alpha_channel_present':alpha_channel,
                'transparency_metadata_present':transparency_metadata,
                'fully_transparent_pixels':hidden,'partial_alpha_pixels':partial,
                'opaque_pixels':opaque,'meaningful_transparency':meaningful,
                'fully_transparent_image':hidden==im.width*im.height}
    checks={'orientation_metadata':'PASS' if fields['orientation_metadata_valid'] else 'FAIL'}
    if expected_dimensions is not None:checks['dimensions']='PASS' if [fields['width'],fields['height']]==list(expected_dimensions)==display_dimensions else 'FAIL'
    if expected_format is not None:checks['format']='PASS' if fields['format']=={'JPG':'JPEG','TIF':'TIFF'}.get(expected_format.upper(),expected_format.upper()) else 'FAIL'
    if transparency=='required':checks['transparency']='PASS' if meaningful else 'FAIL'
    if transparency=='forbidden':checks['transparency']='PASS' if hidden+partial==0 else 'FAIL'
    checks['static_image']='PASS' if frames==1 or multi_picture else 'FAIL'
    return {'status':'FAIL' if 'FAIL' in checks.values() else 'PASS','checks':checks,'measured':fields,
            'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'path':str(p),
            'validation':'MEASURED_FILE_PROPERTIES_ONLY','visual_quality':'NOT_REVIEWED',
            'identity_text_and_panels':'NOT_REVIEWED','icc_validity':'NOT_VALIDATED'}


def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('image');p.add_argument('--dimensions',nargs=2,type=int);p.add_argument('--format');p.add_argument('--transparency',choices=['required','forbidden'])
    a=p.parse_args()
    try:r=inspect_file(a.image,expected_dimensions=a.dimensions,expected_format=a.format,transparency=a.transparency)
    except (ValueError,OSError) as e:p.exit(2,f'{type(e).__name__}: {e}\n')
    print(json.dumps(r,ensure_ascii=False,indent=2));raise SystemExit(0 if r['status']=='PASS' else 1)
if __name__=='__main__':main()
