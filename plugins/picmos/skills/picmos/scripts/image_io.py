"""Bounded new-file PNG output for optional helpers; never overwrite or attest provenance."""
from pathlib import Path
from io import BytesIO
import hashlib,os
from preserve import read_png,MAX_BYTES,MAX_PIXELS


def write_png_new(image,output_path):
    if image.mode not in ('RGB','RGBA','L'):raise ValueError('UNSUPPORTED_OUTPUT_MODE')
    if image.width*image.height>MAX_PIXELS:raise ValueError('PIXEL_LIMIT')
    out=Path(output_path)
    if out.suffix.lower()!='.png':raise ValueError('OUTPUT_PNG_REQUIRED')
    if out.exists() or out.is_symlink():raise FileExistsError('OUTPUT_ALREADY_EXISTS')
    buf=BytesIO();params={}
    if image.info.get('icc_profile') is not None:params['icc_profile']=image.info['icc_profile']
    image.save(buf,format='PNG',**params);raw=buf.getvalue()
    if len(raw)>MAX_BYTES:raise ValueError('OUTPUT_SIZE_LIMIT')
    fd=os.open(out,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0),0o600)
    with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    observed,digest=read_png(out)
    if observed.size!=image.size or observed.mode!=image.mode or observed.tobytes()!=image.tobytes():raise RuntimeError('OUTPUT_PIXEL_READBACK_FAILED')
    if observed.info.get('icc_profile')!=image.info.get('icc_profile'):raise RuntimeError('OUTPUT_ICC_READBACK_FAILED')
    if observed.info.get('transparency')!=image.info.get('transparency'):raise RuntimeError('OUTPUT_TRANSPARENCY_READBACK_FAILED')
    return {'output_path':str(out),'output_sha256':digest,'output_bytes':len(raw),
            'file_readback':'PASS','metadata':'ICC_ONLY; other ancillary metadata is not promised preserved',
            'provenance':'NOT_ATTESTED'}
