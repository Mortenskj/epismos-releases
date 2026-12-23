"""Package explicitly supplied local outputs. Does not upload or prove download access."""
from pathlib import Path
import argparse,hashlib,json,zipfile,subprocess

def create(video,receipt,output,manifest=None,cover=None):
    video,receipt,output=map(Path,(video,receipt,output))
    if output.exists():raise ValueError('Output exists; choose new destination')
    if output.suffix.lower()!='.zip':raise ValueError('Output must be ZIP')
    r=json.loads(receipt.read_text('utf-8'))
    digest=hashlib.sha256(video.read_bytes()).hexdigest()
    # The clip renderer records `sha256`, the motion lane `output_sha256`.
    if {r[k] for k in ('sha256','output_sha256') if k in r}!={digest}:raise ValueError('Video does not match receipt')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(video),'-f','null','-'],check=True,capture_output=True,timeout=180)
    entries={'video.mp4':video,'render.receipt.json':receipt}
    if manifest:entries['edit-manifest.json']=Path(manifest)
    if cover:entries['cover'+Path(cover).suffix.lower()]=Path(cover)
    for name,path in entries.items():
        if not path.is_file() or path.is_symlink():raise ValueError('Input missing or symlinked')
    output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'x',zipfile.ZIP_DEFLATED) as z:
        for name,path in entries.items():z.write(path,name)
        z.writestr('DELIVERY.json',json.dumps({'status':'PACKAGED_NOT_RECIPIENT_CONFIRMED','video_sha256':digest,'bytes':video.stat().st_size,'public':False,'recipient_download':'NOT_VERIFIED'},indent=2))
    with zipfile.ZipFile(output) as z:
        if z.testzip():raise ValueError('ZIP integrity failed')
    return {'archive':str(output),'sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'recipient_download':'NOT_VERIFIED'}
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('video');a.add_argument('receipt');a.add_argument('output');a.add_argument('--manifest');a.add_argument('--cover');x=a.parse_args()
    print(json.dumps(create(x.video,x.receipt,x.output,x.manifest,x.cover),indent=2))
