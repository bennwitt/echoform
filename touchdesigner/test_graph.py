"""Graph-level smoke test with a minimal API double. Does NOT run TouchDesigner or compile GLSL."""
import bootstrap as b
class Par:
    val=None
    expr=None
class Pars:
    def __init__(self): self._p={}
    def __getattr__(self,n): return self._p.setdefault(n,Par())
class Page:
    def __init__(self,n): self.n=n
    def __getattr__(self,n):
        if n.startswith('append'): return lambda name,**_: [getattr(self.n.par,name)]
        raise AttributeError(n)
class Connector:
    def __init__(self,n): self.n=n
    def connect(self,target): target.inputs.append(self.n)
class Node:
    def __init__(self,kind,name,parent=None):
        self.kind,self.name,self.parent=kind,name,parent
        self.path=(parent.path.rstrip('/')+'/'+name) if parent else '/'+name
        self.children={}
        self.inputs=[]
        self.outputConnectors=[Connector(self)]
        self.par=Pars()
        from types import SimpleNamespace
        self.seq=SimpleNamespace(vec=SimpleNamespace(numBlocks=0))
        self.embedded={}
        self.vfs=SimpleNamespace(addByteArray=lambda data,name: self.embedded.__setitem__(name, data))
    def create(self,kind,name):
        nn=name
        i=1
        while nn in self.children: nn=f'{name}{i}';i+=1
        n=Node(kind,nn,self); self.children[nn]=n; return n
    def appendCustomPage(self,name): return Page(self)
    def destroy(self):
        self.parent.children.pop(self.name,None)
world=Node('base','project1')
b.op=lambda path:world
for symbol in ('baseCOMP','glslTOP','glslmultiTOP','textDAT','moviefileinTOP','cacheTOP','cacheselectTOP','nullTOP'): setattr(b,symbol,symbol)
first=b.build(); second=b.build()
assert first is not second and first.name != second.name
assert first.children['history'].par.cachesize.val == 97
assert first.embedded['overhead-bike.mp4'] == (b.BASE.parent/'samples'/'overhead-bike.mp4').read_bytes()
assert 'vfs:' in first.children['movie_input'].par.file.expr
assert 'demo_walk' not in first.children and 'choose_source' not in first.children
assert first.children['history'].inputs[0] == first.children['movie_matte']
assert first.children['movie_matte'].inputs[0] == first.children['movie_input']
assert first.children['movie_input'].par.resolutionw.val == first.children['movie_input'].par.resolutionh.val == 960
assert '1.-smoothstep' in first.children['movie_matte_pixel'].text
assert first.children['movie_matte'].par.vec1name.val == 'uTint'
assert first.children['time_sculpture'].par.vec1name.val == 'uAxis'
assert b.CFG['matte_mode']==4
assert [n.name for n in first.children['diffusion_trail'].inputs] == ['history']+[f'age_{i:02d}' for i in range(1,9)]
assert [n.name for n in first.children['time_sculpture'].inputs] == ['history']+[f'age_{i:02d}' for i in range(1,9)]
for i in range(1,9):
    assert first.children[f'age_{i:02d}'].par.index.expr == f'-{i} * int(parent().par.Stride.eval())'
for stage,shader in [('diffusion_trail','diffusion_trail_pixel'),('time_sculpture','time_sculpture_pixel')]:
    assert first.children[stage].par.pixeldat.val == shader
    text=first.children[shader].text
    assert 'TD_NUM_2D_INPUTS >= 9' in text
    for i in range(9): assert f'sTD2DInputs[{i}]' in text
    assert text.index('sTD2DInputs[8]') < text.index('sTD2DInputs[0]')
assert first.children['OUT_TRAIL'].inputs[0] == first.children['diffusion_trail']
assert first.children['OUT_SCULPTURE'].inputs[0] == first.children['time_sculpture']
assert (b.CFG['layers']*b.CFG['stride'])<=96
print('Graph smoke test PASS; 2 components, 2 output branches, nine ordered taps each, bounded indices. TD runtime not tested.')
