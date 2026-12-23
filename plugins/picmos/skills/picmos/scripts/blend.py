"""Optional support-bounded patch crossfade; not inpainting, segmentation or relighting.

Arithmetic uses premultiplied alpha in decoded encoded channels, not linear-light color.
This is replacement/crossfade, not Porter-Duff source-over. Review visual integration.
"""
from __future__ import annotations
from PIL import Image,ImageChops
from preserve import _compatible,verify_protected_pixels,MAX_PIXELS


def blend_images(source,patch,weights,support):
    """weights: L 0..255; support: binary L. No nonzero weight outside support."""
    hist=_compatible(source,patch,support)
    if source.width*source.height>MAX_PIXELS:raise ValueError('PIXEL_LIMIT')
    if weights.mode!='L' or weights.size!=source.size:raise ValueError('WEIGHT_GRID_OR_MODE')
    if weights.getexif().get(274,1)!=1:raise ValueError('WEIGHT_ORIENTATION')
    if not weights.getbbox():raise ValueError('EMPTY_EDIT_WEIGHT')
    if ImageChops.multiply(weights,ImageChops.invert(support)).getbbox():raise ValueError('WEIGHT_OUTSIDE_AUTHORIZED_SUPPORT')
    s=source.tobytes();p=patch.tobytes();ww=weights.tobytes();channels=len(source.getbands());out=bytearray(s)
    for pixel,w in enumerate(ww):
        if w==0:continue
        offset=pixel*channels
        if s[offset:offset+channels]==p[offset:offset+channels]:continue
        if w==255:
            out[offset:offset+channels]=p[offset:offset+channels];continue
        if channels==3:
            for c in range(3):out[offset+c]=(s[offset+c]*(255-w)+p[offset+c]*w+127)//255
        else:
            sa,pa=s[offset+3],p[offset+3]
            alpha=sa*(255-w)+pa*w
            out[offset+3]=(alpha+127)//255
            for c in range(3):
                premul=s[offset+c]*sa*(255-w)+p[offset+c]*pa*w
                out[offset+c]=(premul+alpha//2)//alpha if alpha else 0
    result=Image.frombytes(source.mode,source.size,bytes(out))
    if source.info.get('icc_profile') is not None:result.info['icc_profile']=source.info['icc_profile']
    receipt=verify_protected_pixels(source,result,support)
    if receipt['protected_pixels']!='PASS':raise AssertionError('PROTECTED_PIXEL_DRIFT')
    changed=sum(s[i:i+channels]!=out[i:i+channels] for i in range(0,len(s),channels))
    receipt.update({'operation':'SUPPORT_BOUNDED_CROSSFADE','changed_pixels':changed,'output_changed':changed>0,
                    'weight_nonzero_pixels':sum(w>0 for w in ww),'support_mask_semantics':'CALLER_MUST_VERIFY',
                    'color_arithmetic':'PREMULTIPLIED_ENCODED_CHANNELS_NOT_LINEAR_LIGHT',
                    'visual_integration':'NOT_REVIEWED','identity':'NOT_VALIDATED','native_generation':'NOT_RUN'})
    return result,receipt


def blend_files(source_path,patch_path,weights_path,support_path,output_path,*,
                masks_authorized=False,expected_source_sha256=None):
    import re
    from preserve import read_png
    from image_io import write_png_new
    if masks_authorized is not True:raise ValueError('MASK_AUTHORIZATION_REQUIRED')
    if expected_source_sha256 is not None and (not isinstance(expected_source_sha256,str) or not re.fullmatch(r'[0-9a-f]{64}',expected_source_sha256)):
        raise ValueError('INVALID_EXPECTED_HASH')
    s,sh=read_png(source_path)
    if expected_source_sha256 is not None and sh!=expected_source_sha256:raise ValueError('STALE_SOURCE_HASH')
    p,ph=read_png(patch_path);w,wh=read_png(weights_path);m,mh=read_png(support_path)
    result,receipt=blend_images(s,p,w,m)
    output=write_png_new(result,output_path)
    return {**receipt,**output,'source_sha256':sh,'patch_sha256':ph,'weights_sha256':wh,
            'support_sha256':mh,'authorization':'CALLER_DECLARED_NOT_AUTHENTICATED',
            'source_hash_binding':'MATCHED' if expected_source_sha256 else 'NOT_REQUESTED'}


def main():
    import argparse,json
    p=argparse.ArgumentParser(description=__doc__)
    for field in ('source','patch','weights','support','output'):p.add_argument(field)
    p.add_argument('--confirm-masks',action='store_true');p.add_argument('--source-sha256')
    a=p.parse_args()
    try:r=blend_files(a.source,a.patch,a.weights,a.support,a.output,masks_authorized=a.confirm_masks,expected_source_sha256=a.source_sha256)
    except (ValueError,OSError,RuntimeError) as exc:p.exit(2,str(exc)+'\n')
    print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
