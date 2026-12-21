"""Prototype of the CodePath buddy, drawn with the same primitives the Swift Canvas uses
(ellipse, rounded rect, polygon, quad-curve paths) in a 100x100 coordinate space."""
import cairocffi as cairo, math, itertools

def hexc(h, a=1.0):
    h = h.lstrip("#"); return (int(h[0:2],16)/255, int(h[2:4],16)/255, int(h[4:6],16)/255, a)

class G:
    def __init__(self, ctx): self.c = ctx
    def _fill(self, col):
        self.c.set_source_rgba(*col); self.c.fill()
    def ellipse(self, x, y, w, h, col):
        c=self.c; c.save(); c.translate(x+w/2, y+h/2); c.scale(w/2, h/2); c.arc(0,0,1,0,2*math.pi); c.restore(); self._fill(col)
    def rrect(self, x, y, w, h, r, col):
        c=self.c; r=min(r,w/2,h/2)
        c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path(); self._fill(col)
    def rrect_clip(self, x, y, w, h, r):
        c=self.c
        c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path(); c.clip()
    def poly(self, pts, col):
        c=self.c; c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.close_path(); self._fill(col)
    def path(self, cmds, col=None, stroke=None, width=1.0, close=False):
        """cmds: ('M',x,y) ('L',x,y) ('Q',cx,cy,x,y)"""
        c=self.c; cur=None
        for cmd in cmds:
            if cmd[0]=='M': c.move_to(cmd[1],cmd[2]); cur=(cmd[1],cmd[2])
            elif cmd[0]=='L': c.line_to(cmd[1],cmd[2]); cur=(cmd[1],cmd[2])
            elif cmd[0]=='Q':
                x0,y0=cur; cx,cy,x,y=cmd[1:]
                c.curve_to(x0+2/3*(cx-x0), y0+2/3*(cy-y0), x+2/3*(cx-x), y+2/3*(cy-y), x, y); cur=(x,y)
        if close: c.close_path()
        if col is not None:
            c.set_source_rgba(*col)
            if stroke is not None: c.fill_preserve()
            else: c.fill()
        if stroke is not None:
            c.set_source_rgba(*stroke); c.set_line_width(width); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    def line(self, x0,y0,x1,y1,col,w):
        self.path([('M',x0,y0),('L',x1,y1)], stroke=col, width=w)
    def lgrad(self, x, y, w, h, c1, c2):
        g=cairo.LinearGradient(x,y,x,y+h); g.add_color_stop_rgba(0,*c1); g.add_color_stop_rgba(1,*c2)
        self.c.rectangle(x,y,w,h); self.c.set_source(g); self.c.fill()

INK = hexc("#2B2540")
COLORS = {"indigo":"#6C63FF","teal":"#2EC4B6","orange":"#FF9F1C","pink":"#FF6FB5","green":"#4CC96F",
          "red":"#F25F5C","midnight":"#3A3F6B","mint":"#9DE3C4","gold":"#F2C14E","sky":"#4DA8FF"}

def darker(h, f=0.78):
    r,g,b,a=hexc(h); return (r*f,g*f,b*f,1)

BODY = {"orb":(22,30,56,56), "bean":(28,22,44,64), "cube":(22,32,56,52), "bot":(24,34,52,48)}

def draw(g, cfg, mood="happy", talk=0.0, blink=False):
    body=cfg["body"]; col=COLORS[cfg["color"]]
    # background
    bg=cfg["bg"]
    g.c.save(); g.rrect_clip(0,0,100,100,22)
    if bg=="plain": g.rrect(0,0,100,100,22,hexc("#F1EEFF"))
    elif bg=="sky": g.lgrad(0,0,100,100,hexc("#BFE3FF"),hexc("#EAF6FF"))
    elif bg=="sunset": g.lgrad(0,0,100,100,hexc("#FFB46B"),hexc("#B86BFF"))
    elif bg=="space":
        g.lgrad(0,0,100,100,hexc("#141033"),hexc("#2C1F5C"))
        for (sx,sy,s) in [(12,14,1.6),(80,10,1.2),(88,40,1.8),(8,60,1.2),(25,35,1),(70,26,1),(92,75,1.3),(15,88,1.5)]:
            g.ellipse(sx-s/2,sy-s/2,s,s,hexc("#FFFFFF",0.9))
        g.ellipse(74,64,16,16,hexc("#FF9F1C",0.85)); g.ellipse(70,70,24,4,hexc("#FFD9A0",0.6))
    elif bg=="matrix":
        g.lgrad(0,0,100,100,hexc("#071A0E"),hexc("#0F2F1A"))
        for i,x in enumerate(range(6,100,11)):
            for j in range(6):
                y=(i*17+j*16)%100
                g.rrect(x,y,3,6,1,hexc("#39FF88",0.15+0.12*(j%3)))
    g.c.restore()
    x,y,w,h=BODY[body]
    cx=x+w/2
    # hood goes behind
    if cfg["hat"]=="hood":
        g.rrect(x-7,y-8,w+14,h*0.8,26,hexc("#2F2F3A"))
    # shadow
    g.ellipse(cx-22,y+h+5,44,6,hexc("#000000",0.15))
    # feet
    g.ellipse(cx-16,y+h-4,13,8,darker(col,0.7)); g.ellipse(cx+3,y+h-4,13,8,darker(col,0.7))
    # arms
    g.ellipse(x-6,y+h*0.45,11,17,darker(col,0.85)); g.ellipse(x+w-5,y+h*0.45,11,17,darker(col,0.85))
    # body
    r={"orb":28,"bean":22,"cube":12,"bot":8}[body]
    if body=="orb": g.ellipse(x,y,w,h,hexc(col))
    else: g.rrect(x,y,w,h,r,hexc(col))
    if body=="bot":
        g.line(cx,y,cx,y-9,INK,1.8); g.ellipse(cx-3.2,y-14,6.4,6.4,hexc("#F25F5C"))
        g.rrect(x-3,y+12,4,12,2,darker(col,0.6)); g.rrect(x+w-1,y+12,4,12,2,darker(col,0.6))
        g.rrect(cx-10,y+h-14,20,7,3,darker(col,0.8))
    # belly / highlight
    g.ellipse(x+w*0.16,y+h*0.1,w*0.26,h*0.16,hexc("#FFFFFF",0.28))
    # face
    fy=y+h*0.42
    if body=="bot":
        g.rrect(x+6,fy-9,w-12,24,8,hexc("#1E2235"))
    ex=9.5
    eye_col=hexc("#FFFFFF") if body=="bot" else INK
    eyes=cfg["eyes"]
    if mood=="surprised" and eyes not in ("stars",): eyes="big"
    for s in (-1,1):
        ecx=cx+s*ex
        if blink:
            g.line(ecx-3,fy,ecx+3,fy,eye_col,2); continue
        if eyes=="dots": g.ellipse(ecx-3,fy-3.5,6,7,eye_col); g.ellipse(ecx-1.6,fy-2.6,2,2,hexc("#FFFFFF",0.9 if body!="bot" else 0))
        elif eyes=="big":
            g.ellipse(ecx-5.5,fy-6,11,12,hexc("#FFFFFF")); g.ellipse(ecx-2.8+s*0.6,fy-2.6,5.6,6,INK); g.ellipse(ecx-1.6,fy-2.2,2,2,hexc("#FFFFFF"))
        elif eyes=="happy": g.path([('M',ecx-4,fy+1.5),('Q',ecx,fy-5,ecx+4,fy+1.5)],stroke=eye_col,width=2.3)
        elif eyes=="sleepy": g.path([('M',ecx-4,fy-0.5),('Q',ecx,fy+3.5,ecx+4,fy-0.5)],stroke=eye_col,width=2.3)
        elif eyes=="stars":
            pts=[]
            for k in range(10):
                a=-math.pi/2+k*math.pi/5; rr=5.2 if k%2==0 else 2.3
                pts.append((ecx+rr*math.cos(a), fy+rr*math.sin(a)))
            g.poly(pts,hexc("#FFD23F"));
    # cheeks
    if body!="bot":
        g.ellipse(cx-ex-8,fy+4,7,4,hexc("#FF6F91",0.35)); g.ellipse(cx+ex+1,fy+4,7,4,hexc("#FF6F91",0.35))
    # mouth
    my=fy+10
    mcol=hexc("#FFFFFF") if body=="bot" else INK
    mouth=cfg["mouth"]
    if talk>0.05:
        g.ellipse(cx-3.5,my-1.5,7,2+5*talk,mcol)
    elif mood=="surprised": g.ellipse(cx-2.5,my-2,5,6,mcol)
    elif mood=="thinking": g.line(cx-3,my+0.5,cx+4,my-0.8,mcol,2)
    elif mouth=="smile": g.path([('M',cx-5,my-1),('Q',cx,my+4.5,cx+5,my-1)],stroke=mcol,width=2.2)
    elif mouth=="grin":
        g.path([('M',cx-6,my-2),('Q',cx,my-1,cx+6,my-2),('Q',cx+5.5,my+6,cx,my+6),('Q',cx-5.5,my+6,cx-6,my-2)],col=mcol,close=True)
        g.ellipse(cx-2.5,my+2.2,5,3,hexc("#FF6F91"))
    elif mouth=="open": g.ellipse(cx-3,my-2,6,6.5,mcol)
    elif mouth=="cat": g.path([('M',cx-5,my-1),('Q',cx-2.5,my+3,cx,my-0.5),('Q',cx+2.5,my+3,cx+5,my-1)],stroke=mcol,width=2)
    # glasses
    gl=cfg["glasses"]
    if gl=="round":
        for s in (-1,1):
            g.path([('M',cx+s*ex-6.5,fy),('Q',cx+s*ex-6.5,fy-6.5,cx+s*ex,fy-6.5),('Q',cx+s*ex+6.5,fy-6.5,cx+s*ex+6.5,fy),('Q',cx+s*ex+6.5,fy+6.5,cx+s*ex,fy+6.5),('Q',cx+s*ex-6.5,fy+6.5,cx+s*ex-6.5,fy)],stroke=INK,width=1.6)
        g.line(cx-3,fy-1,cx+3,fy-1,INK,1.6)
    elif gl=="shades":
        for s in (-1,1): g.rrect(cx+s*ex-7,fy-5,14,9,3.5,hexc("#111111"))
        g.line(cx-3,fy-2.5,cx+3,fy-2.5,hexc("#111111"),1.8)
        for s in (-1,1): g.line(cx+s*ex-4,fy-3,cx+s*ex-1,fy-3,hexc("#FFFFFF",0.6),1.2)
    elif gl=="visor":
        g.rrect(cx-ex-8,fy-5.5,2*ex+16,10,5,hexc("#2EF2FF",0.55)); g.line(cx-ex-5,fy-2.5,cx+ex+3,fy-2.5,hexc("#FFFFFF",0.8),1.3)
    # hats
    hat=cfg["hat"]; top=y if body!="bot" else y
    if body=="orb": top=y+2
    if hat=="cap":
        g.path([('M',cx-17,top+7),('Q',cx-16,top-9,cx,top-9),('Q',cx+16,top-9,cx+17,top+7),('Q',cx,top+3,cx-17,top+7)],col=hexc("#F25F5C"),close=True)
        g.path([('M',cx+5,top+5),('Q',cx+24,top+1,cx+29,top+7),('Q',cx+18,top+9,cx+5,top+7)],col=darker("#F25F5C",0.8),close=True)
        g.ellipse(cx-2,top-11,4,4,darker("#F25F5C",0.8))
    elif hat=="beanie":
        g.path([('M',cx-18,top+6),('Q',cx-17,top-14,cx,top-14),('Q',cx+17,top-14,cx+18,top+6)],col=hexc("#2EC4B6"),close=True)
        g.rrect(cx-19,top+1,38,8,4,darker("#2EC4B6",0.8)); g.ellipse(cx-4.5,top-20,9,9,hexc("#FFFFFF"))
    elif hat=="party":
        g.poly([(cx-11,top+4),(cx+11,top+4),(cx+2,top-22)],hexc("#FF6FB5"))
        g.poly([(cx-6.5,top-5),(cx+7.5,top-5),(cx+5,top-10),(cx-3.5,top-10)],hexc("#FFD23F"))
        g.ellipse(cx-2,top-26,8,8,hexc("#FFD23F"))
    elif hat=="crown":
        g.poly([(cx-15,top+5),(cx-17,top-11),(cx-8,top-3),(cx,top-15),(cx+8,top-3),(cx+17,top-11),(cx+15,top+5)],hexc("#F2C14E"))
        for (jx,jc) in [(-9,"#F25F5C"),(0,"#4DA8FF"),(9,"#4CC96F")]: g.ellipse(cx+jx-2,top-1,4,4,hexc(jc))
    elif hat=="wizard":
        g.ellipse(cx-24,top-1,48,10,hexc("#5B3FD1"))
        g.path([('M',cx-14,top+3),('Q',cx-6,top-20,cx+10,top-32),('Q',cx+6,top-14,cx+14,top+3)],col=hexc("#6C4CF0"),close=True)
        for (sx,sy) in [(-4,-8),(4,-18)]:
            pts=[]
            for k in range(10):
                a=-math.pi/2+k*math.pi/5; rr=2.8 if k%2==0 else 1.2
                pts.append((cx+sx+rr*math.cos(a), top+sy+rr*math.sin(a)))
            g.poly(pts,hexc("#FFD23F"))
    elif hat=="headphones":
        g.path([('M',x+3,fy-2),('Q',cx,top-24,x+w-3,fy-2)],stroke=hexc("#333344"),width=3.5)
        g.rrect(x-4,fy-8,9,16,4,hexc("#333344")); g.rrect(x+w-5,fy-8,9,16,4,hexc("#333344"))
        g.rrect(x-2,fy-5,4,10,2,hexc("#FF6FB5")); g.rrect(x+w-2,fy-5,4,10,2,hexc("#FF6FB5"))
    elif hat=="hood":
        g.line(cx-6,y+h*0.72,cx-7,y+h*0.9,hexc("#DDDDDD"),1.2); g.line(cx+6,y+h*0.72,cx+7,y+h*0.9,hexc("#DDDDDD"),1.2)
    # extras (held at the right hand)
    ex_=cfg["extra"]; hx=x+w+1; hy=y+h*0.55
    if ex_=="laptop":
        g.rrect(cx-16,y+h-3,32,4,1.5,hexc("#9AA0B5"))
        g.poly([(cx-13,y+h-3),(cx+13,y+h-3),(cx+11,y+h-19),(cx-11,y+h-19)],hexc("#2B2F3F"))
        for i in range(3): g.line(cx-7,y+h-15+i*3.5,cx-7+(8 if i!=1 else 13),y+h-15+i*3.5,hexc("#39FF88"),1.2)
    elif ex_=="shield":
        g.path([('M',hx,hy-9),('Q',hx+7,hy-7,hx+13,hy-9),('Q',hx+14,hy+5,hx+6.5,hy+11),('Q',hx-1,hy+5,hx,hy-9)],col=hexc("#4DA8FF"),stroke=hexc("#FFFFFF"),width=1.4,close=True)
        g.path([('M',hx+3.5,hy+0.5),('L',hx+6,hy+3.5),('L',hx+10,hy-3)],stroke=hexc("#FFFFFF"),width=1.8)
    elif ex_=="coffee":
        g.rrect(hx,hy-4,10,12,2,hexc("#FFFFFF")); g.rrect(hx,hy-1,10,4,0,hexc("#8B5E3C"))
        g.path([('M',hx+10,hy-1),('Q',hx+15,hy+1,hx+10,hy+5)],stroke=hexc("#FFFFFF"),width=1.6)
        for sx in (3,7): g.path([('M',hx+sx,hy-6),('Q',hx+sx-2,hy-9,hx+sx,hy-12)],stroke=hexc("#AAAAAA",0.8),width=1.1)
    elif ex_=="flag":
        g.line(hx+3,hy+8,hx+3,hy-22,hexc("#555555"),1.6)
        g.poly([(hx+3,hy-22),(hx+17,hy-17),(hx+3,hy-12)],hexc("#F25F5C"))

def render(cfgs, path, cols=4, size=220, moods=None):
    rows=math.ceil(len(cfgs)/cols)
    surf=cairo.ImageSurface(cairo.FORMAT_ARGB32, cols*size, rows*size)
    c=cairo.Context(surf); c.set_source_rgb(1,1,1); c.paint()
    for i,cfg in enumerate(cfgs):
        c.save(); c.translate((i%cols)*size+10,(i//cols)*size+10); c.scale((size-20)/100,(size-20)/100)
        draw(G(c), cfg, mood=(moods[i] if moods else "happy"), talk=cfg.get("_talk",0), blink=cfg.get("_blink",False)); c.restore()
    surf.write_to_png(path)

D=dict(body="orb",color="indigo",eyes="dots",mouth="smile",hat="none",glasses="none",extra="none",bg="plain")
def V(**k): d=dict(D); d.update(k); return d
cfgs=[V(), V(body="bean",color="teal",eyes="big",hat="cap"), V(body="cube",color="orange",eyes="happy",mouth="grin",hat="beanie",extra="coffee"),
      V(body="bot",color="sky",glasses="visor",hat="headphones",bg="matrix",extra="laptop"),
      V(color="pink",eyes="stars",mouth="cat",hat="crown",bg="sunset"), V(body="bean",color="midnight",hat="hood",glasses="shades",bg="matrix",extra="laptop"),
      V(color="green",eyes="sleepy",hat="wizard",bg="space",extra="shield"), V(body="cube",color="gold",glasses="round",hat="party",extra="flag",bg="sky"),
      V(_talk=0.8), V(_blink=True,color="mint"), V(body="bot",color="red",eyes="big"), V(body="bean",color="red",mouth="open",extra="shield")]
render(cfgs,"/home/claude/proto/avatars.png", moods=["happy"]*10+["surprised","thinking"])
print("ok")
