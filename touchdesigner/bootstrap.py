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

def render_shader(sculpture):
    # Use explicit sampler indices to prevent out-of-range/nonuniform access.
    body = []
    for age in range(8,0,-1):
        if sculpture:
            line = f'  if ({age}. <= uLook.x) {{ r=over(look(sTD2DInputs[{age}], uv+axis*({age}.*uLook.z), max(0.,uLook.w)*{age}./8., {age}., pow(clamp(uLook.y,.01,1.),{age}./2.)),r); }}'
        else:
            line = f'  if ({age}. <= uLook.x) {{ r=over(look(sTD2DInputs[{age}], uv+axis*({age}.*uLook.w), max(0.,uLook.z)*{age}./8., {age}., pow(clamp(uLook.y,.01,1.),{age}.)),r); }}'
        body.append(line)
    return '''
uniform vec4 uLook;
uniform vec4 uAxis;
layout(location=0) out vec4 fragColor;
vec4 insideSample(sampler2D tex, vec2 uv){
  if(any(lessThan(uv,vec2(0.)))||any(greaterThan(uv,vec2(1.)))) return vec4(0.);
  return texture(tex,uv);
}
vec4 over(vec4 f,vec4 b){return f+b*(1.-clamp(f.a,0.,1.));}
// RGB is premultiplied, so averaging RGB+alpha avoids dark fringes.
vec4 look(sampler2D tex,vec2 uv,float px,float age,float opacity){
  vec2 off=px/vec2(textureSize(tex,0));
  vec4 c=insideSample(tex,uv)*.4;
  c+=insideSample(tex,uv+vec2(off.x,0.))*.15;
  c+=insideSample(tex,uv-vec2(off.x,0.))*.15;
  c+=insideSample(tex,uv+vec2(0.,off.y))*.15;
  c+=insideSample(tex,uv-vec2(0.,off.y))*.15;
  vec3 tint=mix(vec3(1.,.66,.32),vec3(.26,.52,1.),age/8.);
  c.rgb=mix(c.rgb,c.a*tint,.30+age*.06);
  return c*opacity;
}
void main(){
  vec2 uv=vUV.st;
  vec2 axis=(uAxis.x>0.5)?vec2(0.,1.):vec2(1.,0.);
  vec4 r=vec4(.009,.011,.020,1.);
#if TD_NUM_2D_INPUTS >= 9
''' + '\n'.join(body) + '''
  // Newest subject always composited last: sharp, no blur, original color.
  r=over(insideSample(sTD2DInputs[0],uv),r);
#endif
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

def shader(comp, kind, name, code, x, y, uniform_name, vals, extra=None):
    t=make(comp,kind,name,x,y)
    d=make(comp,textDAT,name+'_pixel',x,y-100)
    d.text=code
    setpar(t,'pixeldat',d.name)
    uniforms=[(uniform_name,vals)]+([extra] if extra is not None else [])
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

        sample=BASE.parent/'samples'/'overhead-bike.mp4'
        if not sample.is_file():
            raise FileNotFoundError(f'Missing bundled sample: {sample}')
        root.vfs.addByteArray(sample.read_bytes(),'overhead-bike.mp4')
        movie=make(root,moviefileinTOP,'movie_input',-1000,100)
        setpar(movie,'file',expr="parent().par.Movie.eval() or 'vfs:'+parent().path+':overhead-bike.mp4'")
        setpar(movie,'play',expr='parent().par.Play.eval()')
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
                  ['parent().par.Layers','parent().par.Fade','parent().par.Blur','parent().par.Drift'],extra=('uAxis',['parent().par.Axis',0.,0.,0.]))
        sc=shader(root,glslmultiTOP,'time_sculpture',render_shader(True),200,-240,'uLook',
                  ['parent().par.Layers','parent().par.Opacity','parent().par.Spacing','parent().par.Softness'],extra=('uAxis',['parent().par.Axis',0.,0.,0.]))
        for tap in taps:
            connect(tap,tr); connect(tap,sc)
        # Assert exact input ordering before saving or attempting a render.
        for n in (tr,sc):
            if list(n.inputs)!=taps:
                raise RuntimeError(f'{n.path}: temporal input ordering wrong; expected ages 0..8')
        for n,name,y in [(tr,'OUT_TRAIL',130),(sc,'OUT_SCULPTURE',-240)]:
            out=make(root,nullTOP,name,460,y); connect(n,out)
            out.viewer=True
        info=make(root,textDAT,'START_HERE',-1000,410)
        info.text='ECHOFORM\nEdit parameters on parent COMP. Blank Video File plays embedded overhead bike sample. Choose a local video to replace it. Matte 4 = dark subject. Axis 1 = vertical. Reset history when changing clips. For still: Freeze History, save OUT_SCULPTURE. For video: export OUT_TRAIL. See supplied README.'
        # Record useful pointers, not a claim that GPU shaders compiled.
        print('ECHOFORM graph built at',root.path)
        print('Verify both output viewers, run 97 frames to fill the cache, then Save As a new .toe.')
        return root
    except Exception:
        # Only delete our freshly created, incomplete component; do not touch an existing project.
        root.destroy()
        raise

if __name__ == '__main__':
    build()
