"""가게 출입구 경사로 도면 만들기 / Shop entrance ramp drawings (CC BY 4.0, Kyounghan Bae)
usage: python make_drawings.py <font file, e.g. malgun.ttf> <output folder>
A: 1/12, 문턱에 바로   B: 1/8, 문턱에 바로   C: 1/12, 문 앞 평지 포함   D: 1/8, 문 앞 평지 포함"""
import ezdxf, sys, os, math, json
from ezdxf.enums import TextEntityAlignment as A
S=25.0                      # A3 1:25
W=1200; CT=50; OW=W+2*CT    # clear width, side curb thickness, overall width
CH=50                       # side curb height
RH=850; RD=34               # handrail height, diameter
EXT=300                     # horizontal handrail extension
SP=1500                     # manoeuvring space
DOOR=900; LATCH=600; WALL=200
DATE='2026-12-26'; VER='v1.0'
KIND={'A':(12,False),'B':(8,False),'C':(12,True),'D':(8,True)}
def size(k,H):
    """returns slope n, ramp length L, flat with handrail F, landing P, extension E, occupied length, area(m2)"""
    n,land=KIND[k]; L=H*n; rail=H>=150 or L>=1800; F=EXT if rail else 0; P=SP if land else 0; E=EXT if rail else 0
    ar=(OW*(E+L+F-(CT if land else 0))+((SP+2*CT)*(SP+CT) if land else 0))/1e6+1e-9
    return n,L,rail,F,P,E,E+L+F+P,ar
def new(font):
    d=ezdxf.new('R2010'); d.units=4; d.header['$INSUNITS']=4; d.header['$MEASUREMENT']=1; d.header['$LTSCALE']=1
    d.linetypes.add('DASH',[90,60,-30]); d.styles.add('KR',font=font)
    for n,c,lw,lt in [('외형',7,35,'Continuous'),('경사로',7,50,'Continuous'),('면',254,0,'Continuous'),('가는선',8,13,'Continuous'),('활동공간',5,25,'DASH'),('손잡이',1,35,'Continuous'),('치수',7,13,'Continuous'),('문자',7,18,'Continuous'),('표제',7,25,'Continuous')]:
        l=d.layers.add(n,color=c,linetype=lt); l.dxf.lineweight=lw
    x=d.dimstyles.add('A3_25').dxf
    x.dimtxsty='KR'; x.dimtxt=2.6; x.dimasz=1.6; x.dimtsz=1.2; x.dimexo=1.5; x.dimexe=1.2; x.dimgap=0.8; x.dimscale=S; x.dimtad=1; x.dimdec=0; x.dimtih=0; x.dimtoh=0; x.dimzin=8; x.dimclrd=8; x.dimclre=8; x.dimclrt=7; x.dimtmove=0; x.dimtix=1; x.dimtofl=1
    return d
class Sheet:
    def __init__(s,font,no,title,sub,scale):
        s.d=new(font); s.m=s.d.modelspace(); s.no=no
        s.rect(0,0,420,297,'가는선'); s.rect(10,10,410,287,'표제'); s.line(10,30,410,30,'표제')
        for x in (140,240,300,375): s.line(x,10,x,30,'표제')
        s.t(13,21.5,'가게 출입구 경사로 도면',3.6); s.t(13,14,sub,3)
        s.t(143,24.5,'도면 이름',2,8); s.t(143,15.5,title,3.4)
        s.t(243,24.5,'축척 · 단위',2,8); s.t(243,15.5,scale,3.3)
        s.t(303,24.5,'작성 · 이용 조건',2,8); s.t(303,18,'배경한 (유니컵컴퍼니)',2.6); s.t(303,13,f'CC BY 4.0 · {VER} · {DATE}',2.4)
        s.t(378,24.5,'도면 번호',2,8); s.t(378,14.5,no,5)
    def line(s,x1,y1,x2,y2,l): return s.m.add_line((x1*S,y1*S),(x2*S,y2*S),dxfattribs={'layer':l})
    def rect(s,x1,y1,x2,y2,l): return s.pl([(x1*S,y1*S),(x2*S,y1*S),(x2*S,y2*S),(x1*S,y2*S)],l)
    def t(s,x,y,txt,h=2.8,c=256,al=A.LEFT,rot=0):
        e=s.m.add_text(txt,height=h*S,rotation=rot,dxfattribs={'style':'KR','layer':'문자','color':c}); e.set_placement((x*S,y*S),align=al); return e
    def tm(s,p,txt,h=2.8,c=256,al=A.LEFT,rot=0): return s.t(p[0]/S,p[1]/S,txt,h,c,al,rot)
    def pl(s,pts,l,close=True): return s.m.add_lwpolyline(pts,close=close,dxfattribs={'layer':l})
    def ln(s,a,b,l): return s.m.add_line(a,b,dxfattribs={'layer':l})
    def fill(s,pts,c=254,rgb=None):
        h=s.m.add_hatch(color=c,dxfattribs={'layer':'면'}); h.paths.add_polyline_path(pts,is_closed=True)
        if rgb: h.rgb=rgb
        return h
    def box(s,x1,y1,x2,y2): return [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]
    def dim(s,p1,p2,base,ang=0,text='<>',loc=None):
        s.m.add_linear_dim(base=base,p1=p1,p2=p2,angle=ang,dimstyle='A3_25',text=text,location=loc,text_rotation=0 if loc else None,dxfattribs={'layer':'치수'}).render()
def ramp(font,out,k,h):
    H=h*10; n,L,rail,F,P,E,T,area=size(k,H); no=f'{k}{h:02d}'
    base='기본' if n==12 else '기존 건물 완화'
    sh=Sheet(font,no,f'턱 {h}cm · 기울기 1/{n}'+(' · 문 앞 평지' if P else ''),('밖으로 열리는 문용' if P else '미닫이 자동문 · 미닫이문 · 안으로만 여는 문용')+f' · {base}','1:25 (A3) · mm')
    B=L+F; inside=SP if not P else 700
    total=SP+E+B+P+WALL+inside
    x0=(10+(400-total/S)/2)*S+SP+E; xr=x0+B; xe=xr+P; ha=OW/2; hp=SP/2; hq=hp+CT
    # ---------------- plan
    yc=228*S; sh.t(14,280,'평면도',4.2); sh.t(33,280.4,'위에서 본 모습',2.6,8)
    sh.fill(sh.box(x0,yc-W/2,xr,yc+W/2))
    i=1
    while i*100<L: sh.ln((x0+i*100,yc-W/2),(x0+i*100,yc+W/2),'가는선'); i+=1
    if P:
        sh.fill(sh.box(xr,yc-hp,xe,yc+hp))
        sh.pl([(x0,yc-ha),(xr-CT,yc-ha),(xr-CT,yc-hq),(xe,yc-hq),(xe,yc+hq),(xr-CT,yc+hq),(xr-CT,yc+ha),(x0,yc+ha)],'경사로')
        sh.pl([(xr,yc-W/2),(xr,yc-hp),(xe,yc-hp)],'외형',False); sh.pl([(xr,yc+W/2),(xr,yc+hp),(xe,yc+hp)],'외형',False)
    else: sh.pl(sh.box(x0,yc-ha,xr,yc+ha),'경사로')
    for q in (-W/2,W/2): sh.ln((x0,yc+q),(xr,yc+q),'외형')
    if F: sh.ln((x0+L,yc-W/2),(x0+L,yc+W/2),'외형')
    d0=yc-hp if P else yc-DOOR/2; d1=d0+DOOR          # door opening, latch side is up
    for a,b in ((yc-1000,d0),(d1,yc+1100)):
        sh.fill(sh.box(xe,a,xe+WALL,b),c=252); sh.pl(sh.box(xe,a,xe+WALL,b),'외형')
    # tactile strip 300 in front of the door
    tact=T-E>=750
    if tact:
        sh.fill(sh.box(xe-600,d0,xe-300,d1),c=2)
        for a in range(6):
            for b in range(2): sh.m.add_circle((xe-600+75+150*b,d0+75+150*a),22,dxfattribs={'layer':'가는선'})
        sh.pl(sh.box(xe-600,d0,xe-300,d1),'가는선')
    ax=x0-E
    sh.pl(sh.box(ax-SP,yc-hp,ax,yc+hp),'활동공간')
    sh.tm((ax-SP/2-130,yc+60),'보도 활동공간',2.7,5,A.MIDDLE_CENTER); sh.tm((ax-SP/2-130,yc-60),'1500×1500 이상',2.5,5,A.MIDDLE_CENTER)
    if P:
        sh.pl(sh.box(xr,yc-hp,xe,yc+hp),'활동공간')
        sh.tm((xr+450,yc+420),'문 앞 평지',2.7,5,A.MIDDLE_CENTER); sh.tm((xr+450,yc+310),'1500×1500',2.5,5,A.MIDDLE_CENTER)
        sh.ln((xe,d0),(xe-DOOR,d0),'가는선'); sh.m.add_arc((xe,d0),DOOR,90,180,dxfattribs={'layer':'가는선'})
    else:
        sh.pl(sh.box(xe+WALL,d0,xe+WALL+SP,d0+SP),'활동공간')
        cx=xe+WALL+SP/2; cy=d0+DOOR/2
        for dy,tx,hh in ((60,'매장 안 활동공간',2.7),(-60,'1500×1500 이상',2.5)): sh.tm((cx,cy+dy),tx,hh,5,A.MIDDLE_CENTER)
    # up arrow
    m0=min(L*0.12,150); axx=x0+m0; bx=x0+L-m0
    if tact and not P: bx=min(bx,xe-600-60)
    ya=yc
    if bx-axx<150: ya=yc+525; bx=x0+L-m0
    sh.ln((axx,ya),(bx,ya),'외형'); sh.fill([(bx,ya),(bx-80,ya+32),(bx-80,ya-32)],c=7)
    if ya==yc and bx-axx>=820:
        cx=(axx+bx)/2; w=15*S; sh.fill(sh.box(cx-w,yc+45,cx+w,yc+165),c=7,rgb=(255,255,255)); sh.tm((cx,yc+105),f'오르막 1/{n}',3,256,A.MIDDLE_CENTER)
    if rail:
        for q in (-(W+CT)/2,(W+CT)/2):
            for o in (-RD/2,RD/2): sh.ln((x0-E,yc+q+o),(xr,yc+q+o),'손잡이')
            sh.ln((x0-E,yc+q-RD/2),(x0-E,yc+q+RD/2),'손잡이'); sh.ln((xr,yc+q-RD/2),(xr,yc+q+RD/2),'손잡이')
    yb=yc-1000-5*S
    pts=[ax-SP,ax]+([x0] if E else [])+[x0+L]+([xr] if F else [])+([xe] if P else [])+[xe+WALL]+([xe+WALL+SP] if not P else [])
    for a,b in zip(pts,pts[1:]): sh.dim((a,yc-1000),(b,yc-1000),(0,yb))
    sh.dim((x0-E,yc+1000),(xe,yc+1000),(0,yc+1100+4*S),text='보도에서 차지하는 길이 <>' if T>=1100 else '<>')
    sh.dim((x0,yc-W/2),(x0,yc+W/2),(x0-E-5*S,0),90,'유효폭 <>')
    dx=(xe+WALL+SP if not P else xe+WALL)+7*S
    sh.dim((xe+WALL,d0),(xe+WALL,d1),(dx,0),90,'문 통과폭 <> 이상'); sh.dim((xe+WALL,d1),(xe+WALL,d1+LATCH),(dx,0),90,'문 옆 <>')
    if P: sh.dim((xe,yc-hp),(xe,yc+hp),(xe+WALL+16*S,0),90,'평지 폭 <>')
    # ---------------- side
    yg=121*S; sh.t(14,171,'측면도',4.2); sh.t(33,171.4,'옆에서 본 모습',2.6,8)
    gl=ax-SP; gr=xe+WALL+inside
    sh.fill(sh.box(gl,yg-60,x0,yg),c=252); sh.fill(sh.box(x0,yg-60,xe,yg),c=252); sh.fill(sh.box(xe,yg-60,gr,yg+H),c=252)
    sh.ln((gl,yg),(xe,yg),'외형'); sh.pl([(xe,yg),(xe,yg+H),(gr,yg+H)],'외형',False)
    prof=[(x0,yg),(x0+L,yg+H)]+([(xe,yg+H)] if F+P else [])+[(xe,yg)]
    sh.fill(prof); sh.pl(prof,'경사로')
    sh.pl([(x0,yg),(x0,yg+CH),(x0+L,yg+H+CH)]+([(xe,yg+H+CH)] if F+P else [])+[(xe,yg+H)],'가는선',False)
    if rail:
        c=[(x0-E,yg+RH),(x0,yg+RH),(x0+L,yg+H+RH),(xr,yg+H+RH)]
        for o in (-RD/2,RD/2): sh.pl([(a,b+o) for a,b in c],'손잡이',False)
        for a,b in (c[0],c[-1]): sh.ln((a,b-RD/2),(a,b+RD/2),'손잡이')
        nn=max(1,math.ceil(L/900))
        for i in range(nn+1):
            px=x0+40+(L-40)*i/nn; py=yg+(px-x0)/n
            for o in (-17,17): sh.ln((px+o,py),(px+o,py+RH-RD/2),'손잡이')
        sh.dim((x0-E,yg+RH),(x0,yg+RH),(0,yg+RH+5*S)); sh.dim((x0+L,yg+H+RH),(xr,yg+H+RH),(0,yg+H+RH+5*S))
        sh.dim((x0-E,yg),(x0-E,yg+RH),(x0-E-7*S,0),90,'손잡이 <>')
    yb=yg-60-5*S
    sh.dim((x0,yg),(x0+L,yg),(0,yb),text='경사 길이(수평) <>' if L>=900 else '<>')
    if F: sh.dim((x0+L,yg),(xr,yg),(0,yb))
    if P: sh.dim((xr,yg),(xe,yg),(0,yb),text='평지 <>')
    if F+P: sh.dim((x0,yg),(xe,yg),(0,yb-6.5*S),text='전체 <>')
    sh.dim((xe,yg),(xe,yg+H),(gr+4*S,0),90,'턱 <>',loc=(gr+13*S,yg+H/2))
    sh.tm((gl+20,yg+40),'보도',2.8); sh.tm((gr-20,yg+H+40),'매장 바닥',2.8,256,A.RIGHT)
    # ---------------- section
    ys=43*S; xa=39*S; sh.t(14,95,'정면 단면도',4.2); sh.t(44,95.4,'경사로 가장 높은 곳'+(f'. 평지는 안쪽 폭 {SP}, 전체 {SP+2*CT}' if P else ''),2.6,8)
    sh.fill(sh.box(xa-250,ys-60,xa+OW+250,ys),c=252); sh.ln((xa-250,ys),(xa+OW+250,ys),'외형')
    sh.fill(sh.box(xa,ys,xa+OW,ys+H))
    sh.pl([(xa,ys),(xa+OW,ys),(xa+OW,ys+H+CH),(xa+OW-CT,ys+H+CH),(xa+OW-CT,ys+H),(xa+CT,ys+H),(xa+CT,ys+H+CH),(xa,ys+H+CH)],'경사로')
    lx=(xa+OW)/S; ly=(ys+H+CH/2)/S
    sh.line(lx,ly,lx+3.5,ly+4,'가는선'); sh.line(lx+3.5,ly+4,lx+5,ly+4,'가는선'); sh.t(lx+5.8,ly+2.9,f'옆 턱 {CT}×{CH}',2.5)
    if rail:
        for cx in (xa+CT/2,xa+OW-CT/2):
            sh.m.add_circle((cx,ys+H+RH),RD/2,dxfattribs={'layer':'손잡이'})
            for o in (-17,17): sh.ln((cx+o,ys+H+CH),(cx+o,ys+H+RH-RD/2),'손잡이')
        sh.dim((xa+OW,ys+H),(xa+OW,ys+H+RH),(xa+OW+250+18*S,0),90)
        sh.dim((xa+CT/2+17,ys+H+RH-60),(xa+OW-CT/2-17,ys+H+RH-60),(0,ys+H+RH-13*S),text='손잡이 사이 <>')
    sh.dim((xa+CT,ys),(xa+OW-CT,ys),(0,ys-60-5*S),text='유효폭 <>')
    sh.dim((xa,ys),(xa,ys+H),(xa-250-3*S,0),90,loc=(xa-250-8*S,ys+H/2))
    # ---------------- notes
    nx=142; ny=95; sh.t(nx,ny,'이 도면의 기준',4.2)
    rows=[('기울기',f'1/{n} (약 {math.degrees(math.atan(1/n)):.1f}°). 길이 = 턱 높이 × {n}. 1cm 미만은 올려 길이를 정하고, 위쪽 높이는 잰 값에 맞춘다'),
          ('폭',f'유효폭 {W} 이상. 양옆 턱을 더한 전체 폭 {OW}'+(f', 평지는 {SP+2*CT}' if P else ''))]
    if P: rows.append(('차지하는 면적',f'{OW/1000:.2f}m × {(E+B-CT)/1000:.2f}m + 평지 {(SP+2*CT)/1000:.2f}m × {(SP+CT)/1000:.2f}m = {area:.2f}㎡ (옆 턱'+('과 손잡이 연장' if rail else '')+' 포함)'))
    else: rows.append(('차지하는 면적',f'{OW/1000:.2f}m × {T/1000:.2f}m = {area:.2f}㎡'+(' (손잡이 연장 포함)' if rail else '')))
    if rail: rows+=[('손잡이',f'양쪽에 이어서 설치. 높이 800~900(그림 {RH}), 지름 32~38'),('손잡이 끝',f'시작과 끝에서 수평으로 {EXT} 이상 연장. 양 끝과 꺾이는 곳에 점자표지판')]
    else: rows.append(('손잡이','의무 아님 (높이 150 미만, 길이 1800 미만)'))
    rows+=[('바닥','미끄러지지 않는 재질. 아래쪽은 보도와, 위쪽은 매장 바닥과 턱 없이 맞춘다'),
           ('옆 턱',f'바퀴가 빠지지 않게 높이 {CH} 이상 (권장). 폭 {CT}은 예시')]
    if P: rows.append(('문','밖으로 열리는 문 기준. 평지 폭은 문 통과폭 + 600(문손잡이 쪽) 이상이므로, 문이 900보다 넓으면 평지도 넓힌다'))
    else: rows.append(('문','밖으로 열리는 문에는 쓰지 않는다('+('C' if n==12 else 'D')+f'{h:02d} 사용). 활동공간을 매장 안에 두고 문 바로 앞을 경사로로 해도 되는지 구청에 확인한다'))
    rows.append(('점형블록','주출입구 300 앞에 문 폭만큼 깔거나 바닥 질감을 다르게 한다'+('' if tact else '. 길이가 짧으면 위치를 구청에 확인한다')))
    if n==8: rows.append(('1/8 조건','기존 건물이고, 높이 1m 이하이면서 1/12이 어렵고, 직원이 늘 도와줄 때만'))
    rows.append(('제작소가 정할 것','재질, 판 두께, 받침 구조, 하중, 바닥 고정 방법'))
    pitch=min(5.35,48/(len(rows)-1)); y=ny-6.8
    for a,b in rows: sh.t(nx,y,a,2.6,5); sh.t(nx+32,y,b,2.6); y-=pitch
    sh.t(nx,33.2,'근거: 장애인등편의법 시행규칙 별표 1 제5호·제6호·제7호·제12호 (2026-07-02 시행본). 기준에 맞는지와 도로점용허가는 관할 구청에 확인',2.2,8)
    sh.d.saveas(f'{out}/{no}.dxf')
def cover(font,out):
    sh=Sheet(font,'00','고르는 표와 쓰는 순서','먼저 이 장을 읽으세요','없음')
    sh.t(18,274,'가게 출입구 경사로 도면 묶음',8.2); sh.t(18,265.5,'문 여는 방향으로 글자를, 턱 높이로 숫자를 고릅니다. 예: 밖으로 열리는 문에 턱이 15cm면 C15',3.6,8)
    rh=7.5; top=260; ws=[21]+[17.6]*8+[23]; heads=['턱 높이','A 길이','A 면적','B 길이','B 면적','C 길이','C 면적','D 길이','D 면적','손잡이']
    for b in range(2):
        x0=18+b*199; xs=[x0]
        for w in ws: xs.append(xs[-1]+w)
        y=top; sh.fill([(x0*S,(y-rh)*S),(xs[-1]*S,(y-rh)*S),(xs[-1]*S,y*S),(x0*S,y*S)])
        for j,t in enumerate(heads): sh.t((xs[j]+xs[j+1])/2,y-rh/2,t,2.8,256,A.MIDDLE_CENTER)
        sh.line(x0,y,xs[-1],y,'표제'); y-=rh; sh.line(x0,y,xs[-1],y,'표제')
        for h in range(3+14*b,17+14*b):
            c=[f'{h}cm']
            for k in 'ABCD': r=size(k,h*10); c+=[f'{r[6]/1000:.2f}m',f'{r[7]:.2f}㎡']
            c.append('양쪽 설치' if h>=15 else '의무 아님')
            for j,v in enumerate(c): sh.t((xs[j]+xs[j+1])/2,y-rh/2,v,2.9 if j else 3.5,5 if j==0 else 256,A.MIDDLE_CENTER)
            y-=rh; sh.line(x0,y,xs[-1],y,'가는선')
    sh.t(18,y-5.5,'A 옆으로 열리는 자동문·미닫이문·안으로만 여는 문, 1/12    B 같은 문, 1/8 완화    C 밖으로 열리는 문, 문 앞 평지 1.5m 포함, 1/12    D 같은 문, 1/8 완화',2.7,8)
    sh.t(18,y-10,'길이와 면적은 보도에서 차지하는 값. 15cm부터는 아래쪽 손잡이 연장 0.3m와 위쪽 평평한 곳 0.3m를 포함한다.',2.7,8)
    y-=20; sh.t(18,y,'쓰는 순서',4.6); sh.t(217,y,'알아둘 점',4.6)
    st=['1. 문을 본다. 옆으로 열리는 자동문이나 미닫이문, 안으로만 여는 문이면 A. 밖으로','    열리는 문은 자동문이라도 C. 회전문만 있으면 먼저 구청에 문의한다.','2. 문 앞에서 턱 높이를 cm로 잰다. 1cm 미만은 올린다. 14.4cm면 15로 본다.','3. 표에서 길이를 찾아, 그만큼 떨어진 보도 위에서 매장 바닥까지 높이를 다시 잰다.','    커졌으면 커진 숫자의 길이로 또 잰다. 숫자가 그대로일 때까지 되풀이한다.','4. 경사로 앞에 1.5m×1.5m 빈 자리가 있는지 본다. A와 B는 매장 안에도 있어야 한다.','    사람이 지나갈 폭도 1.2m 이상 남긴다.','5. 가게 땅 안이면 도면을 제작소에 보내 견적을 받는다.','6. 보도로 나가면 도로점용허가를 받은 뒤에 제작한다. 신청서에 이 도면을 붙이고,','    면적은 보도로 나간 부분만 적는다.']
    nt=['도로점용허가 신청서에는 설계도면(전자도면)을 붙인다. 목적, 장소와 면적, 기간, 구조,','공사 방법과 시기, 도로 복구 방법도 적는다. 도로법 시행령 제54조','장애인등편의법에 따른 높이 차이 제거 시설은 점용료 전액 면제 대상이다. 적용되는지','도로관리청에 확인한다. 도로법 제68조, 시행령 제73조','A와 B는 활동공간을 매장 안에 두는 배치다. 되는지 구청 편의시설 담당에 확인한다.','B와 D(1/8)는 기존 건물이고, 높이 1m 이하이면서 1/12이 어렵고, 직원이 늘 도와줄 때만.','주출입구 높이 차이는 2cm까지 허용된다. 30cm를 넘는 턱은 전문가에게 맡긴다.','보도에 남겨야 할 폭은 도로관리청에 확인한다.','설치비를 지원하는 구청이 있으니 제작 전에 장애인 편의시설 담당에 문의한다.','이 도면은 치수 기준이다. 재질, 받침 구조, 하중은 제작소가 정한다.']
    dots=[1,0,1,0,1,1,1,1,1,1]; yy=y-7
    for a,b,q in zip(st,nt,dots):
        sh.t(18,yy,a,3.0); sh.t(222,yy,b,2.9)
        if q: sh.t(217,yy,'·',3.4,5)
        yy-=6.5
    sh.t(18,37.6,'근거: 장애인·노인·임산부 등의 편의증진 보장에 관한 법률 시행규칙 별표 1 (2026-07-02 시행본), 도로법 제68조, 도로법 시행령 제54조·제55조·제73조 (2026-09-18 시행본)',2.3,8)
    sh.t(18,33.6,'참고: 모두의1층×서울 경사로 길라잡이 (서울특별시 발행, 서울특별시·모두의 1층 이니셔티브(준) 공동기획, 2024)',2.3,8)
    sh.d.saveas(f'{out}/00.dxf')
if __name__=='__main__':
    font,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True); cover(font,out)
    for k in 'ABCD':
        for h in range(3,31): ramp(font,out,k,h)
