"""Generate CPU reference examples of the two temporal compositions.
Uses Pillow, not TouchDesigner. No footage or external IO required.
"""
from PIL import Image, ImageDraw, ImageFilter
from math import sin,cos
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
C=json.loads((ROOT/'echoform.json').read_text())
W,H=960,540
def subject(t):
    img=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(img)
    cx=200+t*56
    y=410
    phase=t*6.5
    a=55*sin(phase)
    stride=62*cos(phase)
    hip=(cx,y-110); shoulder=(cx+8,y-205); head=(cx+13,y-260+4*cos(phase*2))
    color=(145,231,243,255)
    d.line((hip,shoulder),fill=color,width=35)
    for s in (-1,1):
        knee=(cx+s*a*.46,y-45-15*max(0,s*cos(phase)))
        foot=(cx+s*a,y-18*max(0,s*cos(phase)))
        d.line((hip,knee,foot),fill=color,width=20,joint='curve')
        d.line((shoulder,(cx+s*stride*.7,y-145)),fill=color,width=16)
    x,yy=head
    d.ellipse((x-30,yy-30,x+30,yy+30),fill=(255,217,147,255))
    return img
def shifted(im,dx):
    out=Image.new('RGBA',im.size)
    out.paste(im,(dx,0))
    return out
def render(sculpt):
    out=Image.new('RGBA',(W,H),(2,3,8,255))
    for age in range(8,-1,-1):
        # Reference assumes 60Hz and preview defaults; exaggerate travel for illustration.
        t=6.5-age*C['stride']/60*3
        im=subject(t)
        if age:
            a=im.getchannel('A')
            tint=Image.new('RGBA',im.size,(int(255-23*age),int(165-5*age),int(90+18*age),255))
            tint.putalpha(a)
            im=Image.blend(im,tint,.30+age*.06)
            if sculpt: im=shifted(im,-round(age*C['sculpture_spacing']*W))
            sigma=(C['sculpture_blur_px'] if sculpt else C['trail_blur_px'])*age/8/3
            im=im.filter(ImageFilter.GaussianBlur(sigma))
            decay=C['sculpture_opacity']**(age/2) if sculpt else C['trail_decay']**age
            im.putalpha(im.getchannel('A').point(lambda x:round(x*decay)))
        out=Image.alpha_composite(out,im)
    return out.convert('RGB')
for sculpt,name in [(False,'reference_trail.png'),(True,'reference_sculpture.png')]:
    actual=render(sculpt)
    assert actual.getbbox() is not None
    actual.save(ROOT/name)
assert (ROOT/'reference_trail.png').read_bytes() != (ROOT/'reference_sculpture.png').read_bytes()
print('CPU illustrative previews rendered, distinct PNGs.')
