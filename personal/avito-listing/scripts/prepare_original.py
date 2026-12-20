"""Original-photo edits, no segmentation or background replacement.
Usage: python -X utf8 prepare_original.py config.json
Config: output_dir, items[{source,name,crop:[left,top,right,bottom] normalized,
rotation:counterclockwise degrees,gamma:1 by default}]. Requires Pillow.
"""
import json,sys,math
from pathlib import Path
from PIL import Image,ImageOps

def safe_rotation(im,degrees):
    quarter=round(degrees/90)*90
    if quarter:
        im=im.rotate(quarter,expand=True)
    fine=degrees-quarter
    if abs(fine)<.001:return im
    w,h=im.size
    a=abs(math.radians(fine));s,c=math.sin(a),math.cos(a)
    # Largest centered rectangle without introduced corner pixels.
    if min(w,h)<=2*s*c*max(w,h):
        half=.5*min(w,h)
        nw,nh=(half/s,half/c) if w>=h else (half/c,half/s)
    else:
        nw=(w*c-h*s)/(c*c-s*s)
        nh=(h*c-w*s)/(c*c-s*s)
    rotated=im.rotate(fine,Image.Resampling.BICUBIC,expand=False)
    return rotated.crop((math.ceil((w-nw)/2),math.ceil((h-nh)/2),math.floor((w+nw)/2),math.floor((h+nh)/2)))

def run(config):
    out=Path(config['output_dir']);out.mkdir(parents=True,exist_ok=True)
    for item in config['items']:
        im=ImageOps.exif_transpose(Image.open(item['source'])).convert('RGB')
        w,h=im.size
        box=[round(v*(w if i%2==0 else h)) for i,v in enumerate(item['crop'])]
        if not (0<=box[0]<box[2]<=w and 0<=box[1]<box[3]<=h):raise ValueError('Crop outside source')
        im=safe_rotation(im.crop(box),item.get('rotation',0))
        gamma=item.get('gamma',1.)
        if gamma!=1.:
            lut=[round(255*(v/255)**gamma) for v in range(256)]
            im=im.point(lut*3)
        im.thumbnail((2200,2200),Image.Resampling.LANCZOS)
        dest=out/item['name']
        im.save(dest)
        print(item['name'],im.size,flush=True)

if __name__=='__main__':
    run(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig')))
