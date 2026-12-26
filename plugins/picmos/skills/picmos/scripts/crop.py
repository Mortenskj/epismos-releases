"""Integer-grid crop planning. No generator, saliency model, segmentation or writes by default."""
from __future__ import annotations
import math


def _pair(value, code):
    if not isinstance(value,(list,tuple)) or len(value)!=2 or any(type(x) is not int or x<1 for x in value):
        raise ValueError(code)
    return tuple(value)


def plan_crop(size, ratio, keep_boxes=None, *, focal_point=None):
    """Largest integer crop with exact ratio, retaining all caller-validated half-open boxes.

    Focal point is a preference, not a hard lock. Input boxes are geometric declarations,
    not validated detections. No rescaling, retouching, outpainting or inference occurs.
    """
    width,height=_pair(size,'INVALID_SIZE')
    rw,rh=_pair(ratio,'INVALID_RATIO')
    gcd=math.gcd(rw,rh);rw//=gcd;rh//=gcd
    if keep_boxes is None:keep_boxes=[]
    if not isinstance(keep_boxes,list):raise ValueError('KEEP_BOXES_LIST_REQUIRED')
    for box in keep_boxes:
        if not isinstance(box,(list,tuple)) or len(box)!=4 or any(type(x) is not int for x in box):raise ValueError('INVALID_KEEP_BOX')
        l,t,r,b=box
        if not (0<=l<r<=width and 0<=t<b<=height):raise ValueError('KEEP_BOX_OUT_OF_BOUNDS')
    if focal_point is None:focal_point=(width/2,height/2)
    if not isinstance(focal_point,(list,tuple)) or len(focal_point)!=2 or any(type(x) not in (int,float) or not math.isfinite(x) for x in focal_point):raise ValueError('INVALID_FOCAL_POINT')
    fx,fy=focal_point
    if not (0<=fx<=width and 0<=fy<=height):raise ValueError('FOCAL_POINT_OUT_OF_BOUNDS')
    k=min(width//rw,height//rh);cw=k*rw;ch=k*rh
    base={'validation':'DECLARED_GEOMETRY_ONLY','source_size':[width,height],'ratio':[rw,rh],
          'semantic_boxes':'CALLER_MUST_VERIFY','aesthetic_framing':'NOT_REVIEWED','generation':'NOT_RUN'}
    if k<1:return {**base,'status':'BLOCKED','reason':'NO_INTEGER_RATIO_CROP','crop_box':None}
    xlo=max([0]+[b[2]-cw for b in keep_boxes]);xhi=min([width-cw]+[b[0] for b in keep_boxes])
    ylo=max([0]+[b[3]-ch for b in keep_boxes]);yhi=min([height-ch]+[b[1] for b in keep_boxes])
    if xlo>xhi or ylo>yhi:return {**base,'status':'BLOCKED','reason':'PROTECTED_REGION_CANNOT_FIT','crop_box':None}
    x=min(xhi,max(xlo,math.floor(fx-cw/2)));y=min(yhi,max(ylo,math.floor(fy-ch/2)))
    return {**base,'status':'FEASIBLE','crop_box':[x,y,x+cw,y+ch],'crop_size':[cw,ch],
            'source_area_retained':cw*ch/(width*height),'focal_point_retained':x<=fx<=x+cw and y<=fy<=y+ch,
            'upscaled':False,'pixels_created':False}


def crop_file(source_path,output_path,ratio,keep_boxes=None,*,focal_point=None,
              crop_authorized=False,expected_source_sha256=None):
    """Crop actual PNG bytes into a new file. A feasible plan is not authorization."""
    import re
    from preserve import read_png
    from image_io import write_png_new
    if crop_authorized is not True:raise ValueError('CROP_AUTHORIZATION_REQUIRED')
    if expected_source_sha256 is not None and (not isinstance(expected_source_sha256,str) or not re.fullmatch(r'[0-9a-f]{64}',expected_source_sha256)):
        raise ValueError('INVALID_EXPECTED_HASH')
    source,sh=read_png(source_path)
    if expected_source_sha256 is not None and sh!=expected_source_sha256:raise ValueError('STALE_SOURCE_HASH')
    if source.mode not in ('RGB','RGBA','L'):raise ValueError('UNSUPPORTED_SOURCE_MODE')
    if source.getexif().get(274,1)!=1:raise ValueError('ORIENTATION_REQUIRES_EXPLICIT_NORMALIZATION')
    plan=plan_crop(source.size,ratio,keep_boxes,focal_point=focal_point)
    if plan['status']!='FEASIBLE':raise ValueError(plan['reason'])
    result=source.crop(plan['crop_box'])
    # Preserve profile and transparency key, but don't copy stale EXIF/provenance into a derivative.
    result.info={k:v for k,v in source.info.items() if k in ('icc_profile','transparency')}
    receipt=write_png_new(result,output_path)
    return {**plan,**receipt,'source_sha256':sh,'operation':'DETERMINISTIC_CROP',
            'source_hash_binding':'MATCHED' if expected_source_sha256 else 'NOT_REQUESTED',
            'pixel_detail':'SOURCE_PIXELS_ONLY_NO_RESAMPLING','native_generation':'NOT_RUN'}



def plan_slots(size, slots, keep_boxes=None):
    """Prepare independent crop candidates for known slots; never place or generate assets."""
    if not isinstance(slots,list) or not slots:raise ValueError('SLOTS_REQUIRED')
    if keep_boxes is None:keep_boxes=[]
    if not isinstance(keep_boxes,list):raise ValueError('KEEP_BOXES_LIST_REQUIRED')
    seen=set();rows=[]
    for slot in slots:
        if not isinstance(slot,dict) or set(slot)-{'id','ratio','target_pixels','keep_boxes','focal_point'}:raise ValueError('INVALID_SLOT')
        ident=slot.get('id')
        if not isinstance(ident,str) or not ident.strip() or ident in seen:raise ValueError('UNIQUE_SLOT_ID_REQUIRED')
        seen.add(ident)
        extra=slot.get('keep_boxes',[])
        if not isinstance(extra,list):raise ValueError('KEEP_BOXES_LIST_REQUIRED')
        ratio=_pair(slot.get('ratio'),'INVALID_RATIO')
        target=slot.get('target_pixels')
        if target is not None:
            target=_pair(target,'INVALID_TARGET_PIXELS')
            if target[0]*ratio[1]!=target[1]*ratio[0]:raise ValueError('SLOT_RATIO_DIMENSION_CONFLICT')
        plan=plan_crop(size,ratio,keep_boxes+extra,focal_point=slot.get('focal_point'))
        resolution='NOT_SPECIFIED';requires_upscale=False;resample=False
        if target is not None:
            if plan['status']!='FEASIBLE':resolution='BLOCKED_BY_CROP'
            else:
                cw,ch=plan['crop_size'];requires_upscale=target[0]>cw or target[1]>ch
                resample=tuple(target)!=(cw,ch)
                resolution='INSUFFICIENT_SOURCE_PIXELS' if requires_upscale else ('EXACT' if not resample else 'DOWNSAMPLE_REQUIRED')
        rows.append({'id':ident,'plan':plan,'target_pixels':list(target) if target else None,
                     'resolution_status':resolution,'requires_upscale':requires_upscale,
                     'resampling_required':resample,'placement':'NOT_RUN','copy_safe_content':'NOT_REVIEWED'})
    return {'slots':rows,'execution':'NOT_RUN','approval':'NOT_INFERRED'}

def main():
    import argparse,json
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source');p.add_argument('output');p.add_argument('--ratio',nargs=2,type=int,required=True)
    p.add_argument('--keep-box',action='append',nargs=4,type=int,default=[])
    p.add_argument('--focal',nargs=2,type=float);p.add_argument('--source-sha256')
    p.add_argument('--confirm-crop',action='store_true')
    a=p.parse_args()
    try:r=crop_file(a.source,a.output,a.ratio,a.keep_box,focal_point=a.focal,crop_authorized=a.confirm_crop,expected_source_sha256=a.source_sha256)
    except (ValueError,OSError,RuntimeError) as exc:p.exit(2,str(exc)+'\n')
    print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
