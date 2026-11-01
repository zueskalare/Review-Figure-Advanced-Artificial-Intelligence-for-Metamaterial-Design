"""Create temporary, editable OOXML shapes for import into Keynote.

The output is an assembly bridge, not the delivered figure. Native Keynote
equations are added separately. Layout coordinates are Keynote points.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as E
import json, math
from PIL import Image

NS={'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
    'p':'http://schemas.openxmlformats.org/presentationml/2006/main',
    'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
for k,v in NS.items():E.register_namespace(k,v)
def q(n):
    k,n=n.split(':');return '{'+NS[k]+'}'+n
def sub(p,tag,**a):return E.SubElement(p,q(tag),{k:str(v) for k,v in a.items()})
def unit(v):return str(round(float(v)*12700))
def fill(p,color):
    if not color or color=='none':sub(p,'a:noFill')
    else:sub(sub(p,'a:solidFill'),'a:srgbClr',val=color.lstrip('#'))

class Figure:
    def __init__(self,number,caption):
        self.number=number;self.caption=caption;self.manifest=[];self.media={};self.rid=1
        self.root=E.Element(q('p:sld'))
        cs=sub(self.root,'p:cSld',name=f'Figure {number}')
        self.tree=sub(cs,'p:spTree')
        ng=sub(self.tree,'p:nvGrpSpPr');sub(ng,'p:cNvPr',id=1,name='');sub(ng,'p:cNvGrpSpPr');sub(ng,'p:nvPr')
        sub(self.tree,'p:grpSpPr')
        self.count=1;self.rels=[]
    def nv(self,p,key,kind='shape'):
        self.count+=1
        n=sub(p,'p:nvSpPr' if kind=='shape' else 'p:nvPicPr')
        sub(n,'p:cNvPr',id=self.count,name=key,descr=key)
        sub(n,'p:cNvSpPr' if kind=='shape' else 'p:cNvPicPr');sub(n,'p:nvPr')
    def geometry(self,p,x,y,w,h,geom='rect'):
        sp=sub(p,'p:spPr');xf=sub(sp,'a:xfrm')
        sub(xf,'a:off',x=unit(x),y=unit(y));sub(xf,'a:ext',cx=unit(w),cy=unit(h))
        if geom:
            g=sub(sp,'a:prstGeom',prst=geom);av=sub(g,'a:avLst')
            if geom=='roundRect':sub(av,'a:gd',name='adj',fmla='val 6000')
        return sp
    def shape(self,key,x,y,w,h,color=None,edge='#b8c2cc',lw=1,geom='roundRect',dash=False):
        p=sub(self.tree,'p:sp');self.nv(p,key);sp=self.geometry(p,x,y,w,h,geom)
        fill(sp,color);ln=sub(sp,'a:ln',w=unit(lw));fill(ln,edge)
        if dash:sub(ln,'a:prstDash',val='dash')
        self.manifest.append(dict(key=key,type='shape',x=x,y=y,w=w,h=h));return p
    def text(self,key,text,x,y,w,h=24,size=14,bold=False,color='#222222',align='left',font='Arial',italic=False):
        p=self.shape(key,x,y,w,h,None,None,0,'rect')
        tx=sub(p,'p:txBody');sub(tx,'a:bodyPr',wrap='square',lIns=0,rIns=0,tIns=0,bIns=0,anchor='t');sub(tx,'a:lstStyle')
        for line in text.split('\n'):
            para=sub(tx,'a:p');pp=sub(para,'a:pPr',algn={'left':'l','center':'ctr','right':'r'}[align])
            sub(sub(pp,'a:lnSpc'),'a:spcPct',val=110000)
            r=sub(para,'a:r');rp=sub(r,'a:rPr',lang='en-US',sz=round(size*100),b=int(bold),i=int(italic))
            fill(rp,color);sub(rp,'a:latin',typeface=font);sub(r,'a:t').text=line
            sub(para,'a:endParaRPr',lang='en-US',sz=round(size*100))
        self.manifest[-1].update(type='text',text=text,size=size);return p
    def path(self,key,points,color='#536b78',lw=1.5,arrow=False,dash=False,fillcolor=None,closed=False):
        # points: (x,y) for line segments or six-tuples for cubic Bezier controls/end.
        coords=[]
        for v in points:coords.extend(list(zip(v[::2],v[1::2])))
        xs,ys=zip(*coords);x,y=min(xs),min(ys);w=max(max(xs)-x,.1);h=max(max(ys)-y,.1)
        p=sub(self.tree,'p:sp');self.nv(p,key);sp=self.geometry(p,x,y,w,h,None)
        cg=sub(sp,'a:custGeom');sub(cg,'a:avLst');sub(cg,'a:gdLst');sub(cg,'a:ahLst');sub(cg,'a:cxnLst')
        sub(cg,'a:rect',l=0,t=0,r='r',b='b');lst=sub(cg,'a:pathLst')
        path=sub(lst,'a:path',w=unit(w),h=unit(h),fill='norm' if fillcolor else 'none',stroke=1)
        for i,pt in enumerate(points):
            cmd=sub(path,'a:moveTo' if i==0 else ('a:cubicBezTo' if len(pt)==6 else 'a:lnTo'))
            for xx,yy in zip(pt[::2],pt[1::2]):sub(cmd,'a:pt',x=unit(xx-x),y=unit(yy-y))
        if closed:sub(path,'a:close')
        fill(sp,fillcolor);ln=sub(sp,'a:ln',w=unit(lw),cap='rnd');fill(ln,color)
        if dash:sub(ln,'a:prstDash',val='dash')
        if arrow:sub(ln,'a:tailEnd',type='triangle',w='sm',len='sm')
        self.manifest.append(dict(key=key,type='path',x=x,y=y,w=w,h=h));return p
    def line(self,key,x1,y1,x2,y2,**kw):return self.path(key,[(x1,y1),(x2,y2)],**kw)
    def image(self,key,path,x,y,w,h):
        path=Path(path);im=Image.open(path);iw,ih=im.size;sc=min(w/iw,h/ih);ww,hh=iw*sc,ih*sc
        xx=x+(w-ww)/2;yy=y+(h-hh)/2
        p=sub(self.tree,'p:pic');self.nv(p,key,'picture')
        self.rid+=1;rid=f'rId{self.rid}';name=f'figure{self.number}_{self.rid}{path.suffix}'
        bf=sub(p,'p:blipFill');sub(bf,'a:blip',**{q('r:embed'):rid});sub(sub(bf,'a:stretch'),'a:fillRect')
        self.geometry(p,xx,yy,ww,hh,'rect');self.media[name]=path.read_bytes()
        self.rels.append((rid,'image','../media/'+name))
        self.manifest.append(dict(key=key,type='image',path=str(path),x=xx,y=yy,w=ww,h=hh))
    def save(self,path):
        path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
        base=Path(__file__).parent/'bridge_base.pptx'
        rns='http://schemas.openxmlformats.org/package/2006/relationships'
        relroot=E.Element('Relationships',xmlns=rns)
        E.SubElement(relroot,'Relationship',Id='rId1',Type=NS['r']+'/slideLayout',Target='../slideLayouts/slideLayout7.xml')
        for rid,kind,target in self.rels:E.SubElement(relroot,'Relationship',Id=rid,Type=NS['r']+'/'+kind,Target=target)
        with ZipFile(base) as src,ZipFile(path,'w',ZIP_DEFLATED) as out:
            for name in src.namelist():
                if name.startswith('ppt/media/'):continue
                if name=='ppt/slides/slide1.xml':data=E.tostring(self.root,encoding='utf-8',xml_declaration=True)
                elif name=='ppt/slides/_rels/slide1.xml.rels':data=E.tostring(relroot,encoding='utf-8',xml_declaration=True)
                elif name=='[Content_Types].xml':
                    root=E.fromstring(src.read(name));exts={e.attrib.get('Extension') for e in root}
                    for ext,ct in [('png','image/png'),('jpg','image/jpeg')]:
                        if ext not in exts:E.SubElement(root,'{http://schemas.openxmlformats.org/package/2006/content-types}Default',Extension=ext,ContentType=ct)
                    data=E.tostring(root,encoding='utf-8',xml_declaration=True)
                else:data=src.read(name)
                out.writestr(name,data)
            for name,data in self.media.items():out.writestr('ppt/media/'+name,data)
        path.with_suffix('.layout.json').write_text(json.dumps(self.manifest,indent=2))
        path.with_suffix('.caption.txt').write_text(self.caption)
        return path
