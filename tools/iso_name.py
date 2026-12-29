"""BAEK HYE MI as standing isometric letters running up-right, parallel to the map's upper-left edge."""
import math,sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
C,S=math.cos(math.pi/6),.5
def contours(gs,name,n=10):
    pen=DecomposingRecordingPen(gs); gs[name].draw(pen); out=[];cur=[]
    for op,a in pen.value:
        if op=='moveTo':cur=[a[0]]
        elif op=='lineTo':cur.append(a[0])
        elif op=='qCurveTo':
            pts=list(a);p0=cur[-1]
            for i,q in enumerate(pts[:-1]):
                e=pts[-1] if i==len(pts)-2 else ((q[0]+pts[i+1][0])/2,(q[1]+pts[i+1][1])/2)
                for k in range(1,n+1):
                    t=k/n;cur.append(((1-t)**2*p0[0]+2*t*(1-t)*q[0]+t*t*e[0],(1-t)**2*p0[1]+2*t*(1-t)*q[1]+t*t*e[1]))
                p0=e
        elif op=='curveTo':
            p0=cur[-1];b,c,d=a
            for k in range(1,n+1):
                t=k/n;cur.append(tuple((1-t)**3*p0[j]+3*t*(1-t)**2*b[j]+3*t*t*(1-t)*c[j]+t**3*d[j] for j in(0,1)))
        elif op in('closePath','endPath'):
            if len(cur)>1 and cur[0]==cur[-1]:cur.pop()
            out.append([p for i,p in enumerate(cur) if p!=cur[i-1]])
    return out
def merge(cs):
    # the font draws A, E, K... from overlapping strokes: join them into one clean outline
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    ar=lambda c:sum(c[i-1][0]*c[i][1]-c[i][0]*c[i-1][1] for i in range(len(c)))
    big=1 if ar(max(cs,key=lambda c:abs(ar(c))))>0 else -1
    g=unary_union([Polygon(c).buffer(0) for c in cs if ar(c)*big>0])
    for c in cs:
        if ar(c)*big<0:g=g.difference(Polygon(c).buffer(0))
    g=g.buffer(3,join_style=2).buffer(-6,join_style=2).buffer(3,join_style=2).simplify(1.5)
    out=[]
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        from shapely.geometry.polygon import orient
        q=orient(q);out+=[list(r.coords)[:-1] for r in [q.exterior,*q.interiors]]
    return out
def build(font,x0,y0,cap,depth,gap,word,front,side,top,text='BAEK HYE MI',sw=.9):
    f=TTFont(font);gs=f.getGlyphSet();cm=f.getBestCmap()
    H=max(p[1] for c in contours(gs,cm[ord('E')]) for p in c);k=cap/H;u=0;L=[]
    P=lambda a,z,d=0:(x0+a*C-d*C,y0-a*S-z-d*S)
    for ch in text:
        if ch==' ':u+=word;continue
        cs=merge(contours(gs,cm[ord(ch)]));l=min(p[0] for c in cs for p in c);r=max(p[0] for c in cs for p in c)
        L.append((u,[[((p[0]-l)*k+u,p[1]*k) for p in c] for c in cs]));u+=(r-l)*k+gap
    fmt=lambda ps:'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in ps)+'Z'
    o=[]
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    dx,dy=-depth*C,-depth*S
    def draw(g,fill):
        d=''
        for q in getattr(g,'geoms',[g]):
            if q.geom_type=='Polygon' and q.area>.15:d+=''.join(fmt(list(r.coords)[:-1]) for r in [q.exterior,*q.interiors])
        return f'<path fill-rule="evenodd" fill="{fill}" d="{d}"/>' if d else ''
    def corner_first(c):                       # start each outline at a sharp corner so curves stay in one piece
        an=lambda i:math.atan2(c[i][1]-c[i-1][1],c[i][0]-c[i-1][0]);n=len(c)
        k=max(range(n),key=lambda i:abs((an((i+1)%n)-an(i)+math.pi)%(2*math.pi)-math.pi))
        return c[k+1:]+c[:k+1]
    for u0,cs in reversed(L):
        cs=[corner_first(c) for c in cs]
        rings=[[P(*p) for p in c] for c in cs]
        face=Polygon(rings[0],rings[1:])
        Q=[]                                   # visible side strips: polygon, start point, edge, surface group
        for c,r in zip(cs,rings):
            grp=object();prev=None
            for i in range(len(c)):
                a,b=c[i-1],c[i];du,dz=b[0]-a[0],b[1]-a[1];ang=math.atan2(dz,du)
                if prev is None or abs((ang-prev+math.pi)%(2*math.pi)-math.pi)>.5:grp=object()
                prev=ang
                if -du-dz<=1e-6:continue        # faces away from the viewer
                A,B=r[i-1],r[i]
                Q.append([Polygon([A,B,(B[0]+dx,B[1]+dy),(A[0]+dx,A[1]+dy)]),A,(B[0]-A[0],B[1]-A[1]),grp,-du/math.hypot(du,dz)])
        def t(q,p):                             # how far behind the front face the strip is at point p
            ex,ey=q[2];wx,wy=p.x-q[1][0],p.y-q[1][1]
            return (ex*wy-ey*wx)/(ex*dy-ey*dx)
        G={}
        for i,q in enumerate(Q):
            v=q[0].difference(face)
            for j,w2 in enumerate(Q):
                if i!=j:
                    ov=q[0].intersection(w2[0])
                    if ov.area>.01:
                        p=ov.representative_point()
                        if t(w2,p)<t(q,p)-1e-6:v=v.difference(w2[0])
            G.setdefault(q[3],[[],q[4]])[0].append(v)
        s=''
        for vs,nz in G.values():
            g=unary_union([v.buffer(.02,join_style=2) for v in vs]).buffer(-.02,join_style=2)
            s+=draw(g,top if nz>.35 else side)
        s+=draw(face,front)
        o.append(f'<g>{s}</g>')
    return f'<g stroke="#141414" stroke-width="{sw}" stroke-linejoin="round">{"".join(o)}</g>',u
if __name__=='__main__':
    # run from the repo root: python3 tools/iso_name.py  (needs: pip install fonttools shapely)
    # lined up with the map: name = left corner (77.5) to the notch (409.2), tagline = front edge of the B to the peak (368.7)
    depth=6.42                                  # same thickness as the map's black floor edge
    K=((409.2-77.5)/C-depth)/486.66             # 486.66 = length of the letters at size 1
    x0,cap=77.5+depth*C,62*K
    G=31.2                                      # name baseline to tagline baseline
    y0=317.2+(136.5-x0)*S/C-G                   # tagline floats 38 above the tree at x=136.5
    g,u=build('tools/src/name-font.ttf',x0,y0,cap,depth,5*K,17*K,'#fff','#B2D2E4','#B2D2E4')
    l,t=x0-depth*C-1,y0-u*S-cap-depth*S-1
    # tagline under the name, on the same slanted plane from the front edge of the B to the map's peak
    n=(368.7-x0+.5)/C
    tag=(f'<text class="tag-line" transform="matrix({C:.4f} -.5 0 1 {x0-.5:.1f} {y0+G:.1f})" textLength="{n:.1f}" lengthAdjust="spacing">'
         'SPACE · EXHIBITION DESIGN PORTFOLIO</text>')
    w,h=x0+u*C+1-l,y0+G+4-t
    open('tools/src/name.svg','w').write(f'<svg class="logo" viewBox="{l:.1f} {t:.1f} {w:.1f} {h:.1f}" role="img" aria-label="BAEK HYE MI, SPACE · EXHIBITION DESIGN PORTFOLIO">{g}{tag}</svg>')
    print('css: left %.1f top %.1f width %.1f height %.1f'%(l,t,w,h))

    # browser-tab icon: the B of the name, with thicker lines so it reads at 16 px
    cap,depth,sw=44,11,3.4
    b,u=build('tools/src/name-font.ttf',0,0,cap,depth,0,0,'#fff','#B2D2E4','#B2D2E4',text='B',sw=sw)
    left,right,top,bottom=-depth*C,u*C,-u*S-cap-depth*S+6,0
    cx,cy,half=(left+right)/2,(top+bottom)/2,max(right-left,bottom-top)/2+sw/2
    open('assets/img/favicon.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{cx-half:.1f} {cy-half:.1f} {2*half:.1f} {2*half:.1f}">{b}</svg>')
