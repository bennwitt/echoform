"""ECHOFORM: bootstrap in TouchDesigner 2025.3+ Textport. No network access.
This script creates a fresh COMP and embeds its shaders. It never overwrites an existing node.
"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
CFG = json.loads((BASE / 'echoform.json').read_text(encoding='utf-8'))

MATTE = '''
uniform vec4 uKey; // 0 straight alpha, 1 premult, 2 bright key, 3 full, 4 dark key
uniform vec4 uTint; // RGB tint and blend strength
layout(location=0) out vec4 fragColor;
void main(){
#if TD_NUM_2D_INPUTS >= 1
  vec4 c=texture(sTD2DInputs[0],vUV.st);
  float a=clamp(c.a,0.,1.);
  vec3 rgb=c.rgb;
  int mode=int(uKey.x+0.5);
  if(mode==2){
    float l=max(c.r,max(c.g,c.b));
    a=smoothstep(uKey.y,uKey.y+max(.001,uKey.z),l);
  } else if(mode==3){a=1.;} else if(mode==4){
    float l=max(c.r,max(c.g,c.b));
    a=1.-smoothstep(uKey.y,uKey.y+max(.001,uKey.z),l);
  }
  if(mode==1) rgb=mix(rgb,a*uTint.rgb,clamp(uTint.a,0.,1.));
  else rgb=mix(rgb,uTint.rgb,clamp(uTint.a,0.,1.))*a;
  fragColor=TDOutputSwizzle(vec4(rgb,a));
#else
  fragColor=TDOutputSwizzle(vec4(0.));
#endif
}'''

def render_shader(sculpture, scene=False):
    # Nine cache inputs + the original movie. Explicit sampler indices avoid
    # driver-dependent nonuniform sampler indexing. Every historical sample
    # is tapered in its OWN source coordinates before spatial displacement.
    lines = []
    for age in range(8, 0, -1):
        if sculpture:
            offset, blur, decay = 'uLook.z', 'uLook.w', f'{age}./2.'
        else:
            offset, blur, decay = 'uLook.w', 'uLook.z', f'{age}.'
        mix = '*clamp(uScene.x,0.,1.)' if scene else ''
        lines.append(
            f'  if ({age}. <= uLook.x) {{ r=over(look(sTD2DInputs[{age}], '
            f'uv+axis*({age}.*{offset}), max(0.,{blur})*{age}./8., '
            f'{age}., pow(clamp(uLook.y,.01,1.),{decay}){mix}, '
            f'palette({age}.,anchor,bgLuma)),r); }}'
        )
    body = '''
uniform vec4 uLook;
uniform vec4 uAxis;
uniform vec4 uPalette; // mode, hue, spread, saturation
uniform vec4 uFinish; // contrast, color mix, source-edge feather px, tail taper
layout(location=0) out vec4 fragColor;
vec4 insideSample(sampler2D tex, vec2 uv){
  if(any(lessThan(uv,vec2(0.)))||any(greaterThan(uv,vec2(1.)))) return vec4(0.);
  return texture(tex,uv);
}
vec4 historySample(sampler2D tex,vec2 uv){
  vec4 c=insideSample(tex,uv);
  // The camera cannot supply offscreen pixels. Fade known boundary
  // samples smoothly instead of displacing a hard rectangular crop inward.
  vec2 edge=min(uv,1.-uv)*vec2(textureSize(tex,0));
  float d=min(edge.x,edge.y);
  float fade=uFinish.z>0.?smoothstep(0.,uFinish.z,d):1.;
  return c*fade;
}
vec4 over(vec4 f,vec4 b){return f+b*(1.-clamp(f.a,0.,1.));}
float luma(vec3 rgb){return dot(rgb,vec3(.2126,.7152,.0722));}
vec3 rgb2hsv(vec3 rgb){
  float hi=max(rgb.r,max(rgb.g,rgb.b)), lo=min(rgb.r,min(rgb.g,rgb.b));
  float delta=hi-lo, h=0.;
  if(delta>1e-5){
    if(hi==rgb.r) h=(rgb.g-rgb.b)/delta;
    else if(hi==rgb.g) h=2.+(rgb.b-rgb.r)/delta;
    else h=4.+(rgb.r-rgb.g)/delta;
  }
  return vec3(fract(h/6.),hi>1e-5?delta/hi:0.,hi);
}
vec3 hsv2rgb(vec3 hsv){
  vec3 p=abs(fract(hsv.xxx+vec3(0.,2./3.,1./3.))*6.-3.);
  return hsv.z*mix(vec3(1.),clamp(p-1.,0.,1.),hsv.y);
}
vec3 palette(float age,float anchor,float bgLuma){
  float t=(age-1.)/max(1.,uLook.x-1.);
  int mode=int(uPalette.x+.5);
  float hue=anchor+t*uPalette.z;
  if(mode==2) hue=anchor+.5*mod(age-1.,2.);
  if(mode==3) hue=anchor;
  // Contrast adapts palette value to the underlying scene's luminance;
  // isolated output uses its fixed near-black canvas as the background.
  float v=mix(.94,mix(1.,.35,smoothstep(.20,.82,bgLuma)),clamp(uFinish.x,0.,1.));
  if(mode==3) v*=mix(1.,.67,t);
  return hsv2rgb(vec3(fract(hue),clamp(uPalette.w,0.,1.),clamp(v,0.,1.)));
}
vec4 look(sampler2D tex,vec2 uv,float px,float age,float opacity,vec3 tint){
  vec2 off=px/vec2(textureSize(tex,0));
  vec4 c=historySample(tex,uv)*.4;
  c+=historySample(tex,uv+vec2(off.x,0.))*.15;
  c+=historySample(tex,uv-vec2(off.x,0.))*.15;
  c+=historySample(tex,uv+vec2(0.,off.y))*.15;
  c+=historySample(tex,uv-vec2(0.,off.y))*.15;
  c.rgb=mix(c.rgb,c.a*tint,clamp(uFinish.y,0.,1.));
  float tail=1.-clamp(uFinish.w,0.,1.)*smoothstep(.60,1.,age/max(1.,uLook.x));
  return c*opacity*tail;
}
void main(){
  vec2 uv=vUV.st;
  vec2 axis=(uAxis.x>0.5)?vec2(0.,1.):vec2(1.,0.);
  vec4 r=vec4(.009,.011,.020,1.);
#if TD_NUM_2D_INPUTS >= 10
  vec4 source=insideSample(sTD2DInputs[9],uv);
  // Four broad samples of the current image approximate a scene palette.
  // Neutral scenes fall back to the chosen hue rather than unstable hue noise.
  vec3 dominant=.25*(insideSample(sTD2DInputs[9],vec2(.18,.18)).rgb+
                    insideSample(sTD2DInputs[9],vec2(.82,.18)).rgb+
                    insideSample(sTD2DInputs[9],vec2(.18,.82)).rgb+
                    insideSample(sTD2DInputs[9],vec2(.82,.82)).rgb);
  vec3 hsv=rgb2hsv(dominant);
  float anchor=fract(uPalette.y+(uPalette.x<.5 && hsv.y>.15?hsv.x+.5:0.));
  float bgLuma=luma(r.rgb);
'''
    if scene:
        body=body.replace('uniform vec4 uAxis;', 'uniform vec4 uAxis;\nuniform vec4 uScene; // echo mix, background brightness')
        body+='  r=vec4(source.rgb*clamp(uScene.y,0.,1.),1.); bgLuma=luma(r.rgb);\n'
    body+='\n'.join(lines)+'\n'
    if scene:
        body+='  float foreground=insideSample(sTD2DInputs[0],uv).a;\n  r.rgb=mix(r.rgb,source.rgb,clamp(foreground,0.,1.));\n'
    else:
        body+='  r=over(insideSample(sTD2DInputs[0],uv),r);\n'
    return body+'''#endif
  fragColor=TDOutputSwizzle(vec4(clamp(r.rgb,0.,1.),1.));
}'''

def setpar(node, name, value=None, expr=None):
    par = getattr(node.par, name, None)
    if par is None:
        raise RuntimeError(f'Missing documented parameter {node.path}.{name}; see VERIFY in README')
    if expr is not None:
        par.expr = expr
    else:
        par.val = value

def connect(src,dst):
    src.outputConnectors[0].connect(dst)

def make(comp, kind, name,x,y):
    n=comp.create(kind,name)
    n.nodeX=x; n.nodeY=y
    return n

def floatpar(page,name,label,value,lo,hi):
    p=page.appendFloat(name,label=label)[0]
    p.default=value; p.val=value; p.min=lo; p.max=hi
    p.normMin=lo; p.normMax=hi; p.clampMin=True; p.clampMax=True
    return p

def intpar(page,name,label,value,lo,hi):
    p=page.appendInt(name,label=label)[0]
    p.default=value; p.val=value; p.min=lo; p.max=hi
    p.normMin=lo; p.normMax=hi; p.clampMin=True; p.clampMax=True
    return p

def togglepar(page,name,label,value):
    p=page.appendToggle(name,label=label)[0]
    p.default=value; p.val=value
    return p

def shader(comp, kind, name, code, x, y, uniform_name, vals, extra=None, scene_uniform=None, more=()):
    t=make(comp,kind,name,x,y)
    d=make(comp,textDAT,name+'_pixel',x,y-100)
    d.text=code
    setpar(t,'pixeldat',d.name)
    uniforms=[(uniform_name,vals)]+([extra] if extra is not None else [])+([scene_uniform] if scene_uniform is not None else [])+list(more)
    t.seq.vec.numBlocks=len(uniforms)
    for i,(uniform,values) in enumerate(uniforms):
        setpar(t,f'vec{i}name',uniform)
        for ch,val in zip('xyzw',values):
            if isinstance(val,str):
                setpar(t,f'vec{i}value{ch}',expr=val)
            else:
                setpar(t,f'vec{i}value{ch}',value=val)
    setpar(t,'inputextenduv','zero')
    return t

def build():
    target=op('/project1') or op('/')
    root=target.create(baseCOMP,'ECHOFORM')
    root.nodeX=0; root.nodeY=0
    # New component: never delete existing projects. Run from a fresh project if desired.
    try:
        c=CFG
        p=root.appendCustomPage('Echoform')
        filepar=p.appendFile('Movie',label='Video File (blank = sample)')[0]
        filepar.val=''
        intpar(p,'Matte','Matte (0 alpha, 1 premult, 2 bright, 3 full, 4 dark)',c['matte_mode'],0,4)
        floatpar(p,'Key','Luma threshold',c['key'],0.,1.)
        floatpar(p,'Feather','Luma softness',c['feather'],.005,.5)
        floatpar(p,'Tint','Silhouette tint strength',c['tint_strength'],0.,1.)
        floatpar(p,'Tintred','Tint red',c['tint_rgb'][0],0.,1.)
        floatpar(p,'Tintgreen','Tint green',c['tint_rgb'][1],0.,1.)
        floatpar(p,'Tintblue','Tint blue',c['tint_rgb'][2],0.,1.)
        intpar(p,'Axis','Temporal axis (0 horizontal, 1 vertical)',c['axis'],0,1)
        intpar(p,'Layers','History echoes (max 8)',c['layers'],1,8)
        intpar(p,'Stride','Sampling interval (cache frames)',c['stride'],1,12)
        togglepar(p,'Freeze','Freeze History',False)
        togglepar(p,'Play','Play Movie',True)
        p2=root.appendCustomPage('Trail')
        floatpar(p2,'Fade','Decay per echo',c['trail_decay'],.05,1.)
        floatpar(p2,'Blur','Oldest echo diffusion (px)',c['trail_blur_px'],0.,30.)
        floatpar(p2,'Drift','Echo offset (fraction width, left +)',c['trail_offset'], -.08,.08)
        p3=root.appendCustomPage('Sculpture')
        floatpar(p3,'Opacity','Historical exposure',c['sculpture_opacity'],.05,1.)
        floatpar(p3,'Spacing','Time spacing (fraction width, left +)',c['sculpture_spacing'],-.1,.1)
        floatpar(p3,'Softness','Oldest silhouette softening (px)',c['sculpture_blur_px'],0.,15.)

        p4=root.appendCustomPage('Scene')
        floatpar(p4,'Scenemix','Historical echo intensity',c['scene_mix'],0.,1.)
        floatpar(p4,'Scenebrightness','Original background brightness',c['scene_brightness'],0.,1.)

        p5=root.appendCustomPage('Palette')
        intpar(p5,'Palettemode','Palette (0 adaptive, 1 spectrum, 2 complementary, 3 monochrome)',c['palette_mode'],0,3)
        floatpar(p5,'Palettehue','Base hue / rotation',c['palette_hue'],0.,1.)
        floatpar(p5,'Palettespread','Spectrum hue travel (turns)',c['palette_spread'],0.,2.)
        floatpar(p5,'Palettesaturation','Color saturation',c['palette_saturation'],0.,1.)
        floatpar(p5,'Palettecontrast','Contrast against canvas',c['palette_contrast'],0.,1.)
        floatpar(p5,'Palettemix','Spectrum color mix',c['palette_mix'],0.,1.)
        floatpar(p5,'Edgefeather','Source frame edge feather (px)',c['edge_feather_px'],0.,180.)
        floatpar(p5,'Tailtaper','Oldest echo taper',c['tail_taper'],0.,1.)
        palette_uniforms=(
            ('uPalette',['parent().par.Palettemode','parent().par.Palettehue','parent().par.Palettespread','parent().par.Palettesaturation']),
            ('uFinish',['parent().par.Palettecontrast','parent().par.Palettemix','parent().par.Edgefeather','parent().par.Tailtaper']),
        )

        sample=BASE.parent/'samples'/'overhead-bike.mp4'
        if not sample.is_file():
            raise FileNotFoundError(f'Missing bundled sample: {sample}')
        root.vfs.addByteArray(sample.read_bytes(),'overhead-bike.mp4')
        movie=make(root,moviefileinTOP,'movie_input',-1000,100)
        setpar(movie,'file',expr="parent().par.Movie.eval() or 'vfs:'+parent().path+':overhead-bike.mp4'")
        setpar(movie,'play',expr='parent().par.Play.eval() and not parent().par.Freeze.eval()')
        # A square size limit preserves portrait or landscape aspect without stretching.
        setpar(movie,'outputresolution','limit')
        setpar(movie,'resolutionw',c['preview_max_dimension'])
        setpar(movie,'resolutionh',c['preview_max_dimension'])
        key=shader(root,glslTOP,'movie_matte',MATTE,-750,100,'uKey',
                   ['parent().par.Matte','parent().par.Key','parent().par.Feather',0.],
                   extra=('uTint',['parent().par.Tintred','parent().par.Tintgreen','parent().par.Tintblue','parent().par.Tint']))
        connect(movie,key)
        cache=make(root,cacheTOP,'history',-330,100)
        connect(key,cache)
        setpar(cache,'cachesize',97)
        setpar(cache,'step',1)
        setpar(cache,'active',expr='not parent().par.Freeze.eval()')
        setpar(cache,'alwayscook',1)
        setpar(cache,'outputindex',0)
        setpar(cache,'interp',0)
        # Cache TOP output is age 0; Cache Selects read real lagged slices.
        taps=[cache]
        for i in range(1,9):
            tap=make(root,cacheselectTOP,'age_%02d'%i,-80,300-(i-1)*120)
            setpar(tap,'cachetop',cache.name)
            setpar(tap,'index',expr=f'-{i} * int(parent().par.Stride.eval())')
            taps.append(tap)
        tr=shader(root,glslmultiTOP,'diffusion_trail',render_shader(False),200,130,'uLook',
                  ['parent().par.Layers','parent().par.Fade','parent().par.Blur','parent().par.Drift'],extra=('uAxis',['parent().par.Axis',0.,0.,0.]),more=palette_uniforms)
        sc=shader(root,glslmultiTOP,'time_sculpture',render_shader(True),200,-240,'uLook',
                  ['parent().par.Layers','parent().par.Opacity','parent().par.Spacing','parent().par.Softness'],extra=('uAxis',['parent().par.Axis',0.,0.,0.]),more=palette_uniforms)
        for tap in taps:
            connect(tap,tr); connect(tap,sc)
        connect(movie,tr); connect(movie,sc)
        # Assert exact input ordering before saving or attempting a render.
        for n in (tr,sc):
            if list(n.inputs)!=taps+[movie]:
                raise RuntimeError(f'{n.path}: temporal input ordering wrong; expected ages 0..8 + original')
        for n,name,y in [(tr,'OUT_TRAIL',130),(sc,'OUT_SCULPTURE',-240)]:
            out=make(root,nullTOP,name,460,y); connect(n,out)
            out.viewer=True
        # The same history is composited over the original movie, not over a black
        # image. The live original foreground is restored last using the matte.
        for sculpture,name,outname,y,look in (
            (False,'scene_trail','OUT_SCENE_TRAIL',-610,['parent().par.Layers','parent().par.Fade','parent().par.Blur','parent().par.Drift']),
            (True,'scene_sculpture','OUT_SCENE_SCULPTURE',-980,['parent().par.Layers','parent().par.Opacity','parent().par.Spacing','parent().par.Softness']),
        ):
            stage=shader(root,glslmultiTOP,name,render_shader(sculpture,scene=True),200,y,'uLook',look,
                         extra=('uAxis',['parent().par.Axis',0.,0.,0.]),
                         scene_uniform=('uScene',['parent().par.Scenemix','parent().par.Scenebrightness',0.,0.]),more=palette_uniforms)
            for tap in taps:
                connect(tap,stage)
            connect(movie,stage)
            if list(stage.inputs)!=taps+[movie]:
                raise RuntimeError(f'{stage.path}: scene input order wrong')
            out=make(root,nullTOP,outname,460,y)
            connect(stage,out)
            out.viewer=True
        info=make(root,textDAT,'START_HERE',-1000,410)
        info.text='ECHOFORM\nEdit parameters on parent COMP. Blank Video File plays embedded overhead bike sample. Choose a local video to replace it. Matte 4 = dark subject. Axis 1 = vertical. Reset history when changing clips. For still: Freeze History, save OUT_SCULPTURE. For video: export OUT_TRAIL. OUT_SCENE_TRAIL and OUT_SCENE_SCULPTURE composite the same temporal layers behind the current subject over the real scene. Palette page controls adaptive or custom spectrum, contrast, edge feather and tail taper. See supplied README.'
        # Record useful pointers, not a claim that GPU shaders compiled.
        print('ECHOFORM graph built at',root.path)
        print('Verify all four output viewers, run 97 frames to fill the cache, then Save As a new .toe.')
        return root
    except Exception:
        # Only delete our freshly created, incomplete component; do not touch an existing project.
        root.destroy()
        raise

if __name__ == '__main__':
    build()
