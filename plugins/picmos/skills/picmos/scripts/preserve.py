"""Optional exact-grid compositing, not a generator, segmenter or identity validator.

Caller supplies a real source, a same-grid patch and an explicitly approved binary mask.
Black retains source; white copies patch. Pillow must already exist. No network calls.
"""
from __future__ import annotations
from typing import Any
from PIL import Image, ImageChops


def _compatible(source: Image.Image, candidate: Image.Image, mask: Image.Image) -> list[int]:
    if source.mode not in {'RGB','RGBA'} or candidate.mode!=source.mode:raise ValueError('RGB_REQUIRED: matching RGB/RGBA modes')
    if source.size!=candidate.size or source.size!=mask.size:raise ValueError('GRID_MISMATCH')
    if mask.mode!='L':raise ValueError('MASK_L_REQUIRED')
    hist=mask.histogram()
    if any(hist[1:255]):raise ValueError('BINARY_MASK_REQUIRED')
    if source.info.get('icc_profile')!=candidate.info.get('icc_profile'):raise ValueError('ICC_BINDING_MISMATCH')
    if any('transparency' in im.info for im in (source,candidate)):raise ValueError('TRANSPARENCY_KEY_UNSUPPORTED: convert to RGBA first')
    if any(im.getexif().get(274,1)!=1 for im in (source,candidate,mask)):raise ValueError('ORIENTATION_REQUIRES_EXPLICIT_NORMALIZATION')
    return hist


def verify_protected_pixels(source: Image.Image, candidate: Image.Image, mask: Image.Image) -> dict[str,Any]:
    """Compare every decoded channel, including RGB hidden under alpha=0."""
    hist=_compatible(source,candidate,mask)
    diff=ImageChops.difference(candidate,source)
    outside=Image.composite(Image.new(source.mode,source.size,0),diff,mask)
    maxima=[band.getextrema()[1] for band in outside.split()]
    # Do not use RGBA.getbbox(): alpha-only bounding boxes can overlook RGB changes.
    return {'protected_pixels':'FAIL' if any(maxima) else 'PASS',
            'protected_pixel_count':hist[0],'selected_pixels':hist[255],
            'max_channel_difference_outside':maxima,'mode':source.mode,
            'icc_binding':'SAME_BYTES' if source.info.get('icc_profile') else 'BOTH_ABSENT',
            'icc_validity':'NOT_VALIDATED','validated':'DECODED_CHANNELS_OUTSIDE_BINARY_MASK'}


def composite_exact(source: Image.Image, patch: Image.Image, mask: Image.Image) -> tuple[Image.Image,dict[str,Any]]:
    hist=_compatible(source,patch,mask)
    if hist[255]==0:raise ValueError('EMPTY_EDIT_MASK')
    result=Image.composite(patch,source,mask)
    if source.info.get('icc_profile') is not None:result.info['icc_profile']=source.info['icc_profile']
    receipt=verify_protected_pixels(source,result,mask)
    if receipt['protected_pixels']!='PASS':raise AssertionError('PROTECTED_PIXEL_DRIFT')
    a=source.tobytes();b=result.tobytes();channels=len(source.getbands())
    changed=sum(a[i:i+channels]!=b[i:i+channels] for i in range(0,len(a),channels))
    receipt.update({'changed_pixels':changed,'output_changed':changed>0,'grid':list(source.size),
                    'mask_semantics':'USER_SUPPLIED_NOT_VALIDATED','visual_integration':'NOT_REVIEWED',
                    'identity':'NOT_VALIDATED','file_bytes':'NOT_WRITTEN'})
    return result,receipt

# Local resource limits for this optional helper, not native model limits.
MAX_BYTES=25*1024*1024
MAX_PIXELS=16_000_000


def read_png(path,*,pixel_exact=True):
    """Load a bounded static PNG without implicit mode/profile/orientation conversion.

    Pillow reduces 16-bit colour to 8 bits; only callers that need no exact pixels may accept that.
    """
    from pathlib import Path
    from io import BytesIO
    import hashlib
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError('SOURCE_FILE_REQUIRED_NO_SYMLINK')
    with p.open('rb') as f:data=f.read(MAX_BYTES+1)
    if not data or len(data)>MAX_BYTES:raise ValueError('FILE_SIZE_LIMIT')
    with Image.open(BytesIO(data)) as im:
        if im.format!='PNG':raise ValueError('PNG_REQUIRED')
        if getattr(im,'n_frames',1)!=1:raise ValueError('STATIC_PNG_REQUIRED')
        if im.width*im.height>MAX_PIXELS:raise ValueError('PIXEL_LIMIT')
        if pixel_exact and data[24]==16 and not im.mode.startswith('I'):raise ValueError('16_BIT_COLOUR_UNSUPPORTED')
        if pixel_exact and im.mode=='L' and data[24]<8 and 'transparency' in im.info:raise ValueError('LOW_BIT_GREY_TRANSPARENCY_KEY_UNSUPPORTED')
        im.load();result=im.copy()
        result.info=dict(im.info)
        if im.getexif():result.info['exif']=im.getexif().tobytes()
    return result,hashlib.sha256(data).hexdigest()


def compose_files(source_path,patch_path,mask_path,output_path,*,mask_authorized=False):
    """New-file-only output; binary mask approval is caller declaration, never inferred."""
    from pathlib import Path
    from io import BytesIO
    import hashlib,os
    if mask_authorized is not True:raise ValueError('EXPLICIT_MASK_AUTHORIZATION_REQUIRED')
    out=Path(output_path)
    if out.suffix.lower()!='.png':raise ValueError('OUTPUT_PNG_REQUIRED')
    if out.exists() or out.is_symlink():raise FileExistsError('OUTPUT_ALREADY_EXISTS')
    s,sh=read_png(source_path);p,ph=read_png(patch_path);m,mh=read_png(mask_path)
    result,receipt=composite_exact(s,p,m)
    buffer=BytesIO();params={}
    if s.info.get('icc_profile') is not None:params['icc_profile']=s.info['icc_profile']
    # New artifact, explicitly limited metadata: do not copy stale provenance claims.
    result.save(buffer,format='PNG',**params);data=buffer.getvalue()
    if len(data)>MAX_BYTES:raise ValueError('OUTPUT_SIZE_LIMIT')
    flags=os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0)
    fd=os.open(out,flags,0o600)
    with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    reread,oh=read_png(out)
    if reread.mode!=result.mode or reread.size!=result.size or reread.tobytes()!=result.tobytes():raise RuntimeError('OUTPUT_PIXEL_READBACK_FAILED')
    if reread.info.get('icc_profile')!=result.info.get('icc_profile'):raise RuntimeError('OUTPUT_ICC_READBACK_FAILED')
    receipt.update({'file_bytes':'WRITTEN_AND_READ_BACK','format':'PNG','output_sha256':oh,
                    'source_sha256':sh,'patch_sha256':ph,'mask_sha256':mh,
                    'output_path':str(out),'output_bytes':len(data),
                    'metadata':'ICC_ONLY; other ancillary metadata is not promised preserved',
                    'source_origin':'DECLARED_NOT_ATTESTED'})
    return receipt


def main():
    import argparse,json
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ['source','patch','mask','output']:parser.add_argument(name)
    parser.add_argument('--confirm-mask',action='store_true',help='Use only for a mask actually authorized for this operation')
    a=parser.parse_args()
    try:r=compose_files(a.source,a.patch,a.mask,a.output,mask_authorized=a.confirm_mask)
    except (ValueError,OSError,RuntimeError) as e:parser.exit(2,f'{type(e).__name__}: {e}\n')
    print(json.dumps(r,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
