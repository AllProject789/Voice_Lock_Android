import numpy as np, os, sys, colorsys
from PIL import Image
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','source')
OUT=sys.argv[1]
NAMES=['logo','onboarding_voice','onboarding_clap','onboarding_private','paywall_hero']
# accent id -> (hex, signature?)
THEMES={'emerald':'#16926A','indigo':'#4F46E5','ocean':'#1E88E5','teal':'#0E8C8C','violet':'#7C3AED','rose':'#DB2777',
 'saffron':'#EA580C','graphite':'#475569','blackgold':'#D4AF37','rosegold':'#E7A889','platinum':'#C9D1DC'}
METAL={'blackgold':('#F3DC8E','#D4AF37','#9C7A1E','#0B0B0C'),'rosegold':('#F8D5C0','#E7A889','#B4705C','#141012'),'platinum':('#F4F6FA','#C9D1DC','#8792A2','#0D0F13')}
def hx(c): c=c.lstrip('#'); return np.array([int(c[i:i+2],16) for i in (0,2,4)],float)/255
def hsv_of(c): return colorsys.rgb_to_hsv(*hx(c))
def load(n):
    im=Image.open(f'{O}/{n}.png').convert('RGBA'); a=np.asarray(im).astype(float)/255
    hsv=np.asarray(Image.fromarray((a[...,:3]*255).astype('uint8')).convert('HSV')).astype(float)/255
    return a,hsv
def to_img(rgb,alpha):
    return Image.fromarray((np.dstack([np.clip(rgb,0,1),alpha])*255).round().astype('uint8'),'RGBA')
def hsv2rgb(h,s,v):
    im=Image.fromarray((np.dstack([h%1,np.clip(s,0,1),np.clip(v,0,1)])*255).round().astype('uint8'),'HSV')
    return np.asarray(im.convert('RGB')).astype(float)/255
def accent(n,theme):
    a,hsv=load(n); h,s,v=hsv[...,0]*360,hsv[...,1],hsv[...,2]
    th,ts,tv=hsv_of(THEMES[theme]); th*=360
    # blue and the cyan glows (165-260 deg) all follow the theme
    m=(h>160)&(h<262)&(s>0.10); w=np.clip((s-0.10)/0.2,0,1)*m
    SIG={'blackgold':(41,0.78,1.9),'rosegold':(12,0.50,1.7),'platinum':(216,0.14,2.4)}
    gamma=1.0
    if theme in SIG: th,sk,gamma=SIG[theme]; vk=1.0
    elif theme=='emerald': sk,vk,th=0.72,0.86,158
    else:
        sk=0.72*ts/0.85; vk=0.86 if tv<0.75 else 0.95
        if theme=='graphite': sk=0.30; vk=0.70
    # keep a little hue variation, but pull stray hues (cyan) towards the theme
    h2=np.where(m,(th+(h-207)*0.35)%360,h)
    s2=np.where(m,s*(1-(1-sk)*w),s)
    v2=np.where(m,v*(1-(1-vk)*w*s),v)
    if gamma!=1.0:
        # metal: deepen mid tones so it reads as polished metal, keep highlights
        v2=np.where(m,v2*(1-w)+(v2**gamma)*w,v2)
    return to_img(hsv2rgb(h2/360,s2,v2),a[...,3])
def metal(n,theme):
    a,hsv=load(n); h,s,v=hsv[...,0]*360,hsv[...,1],hsv[...,2]
    lt,md,dk,bg=[hx(c) for c in METAL[theme]]
    H,W=v.shape; y=np.linspace(0,1,H)[:,None,None]*np.ones((1,W,1))
    # metal ramp: light -> mid -> dark top to bottom, modulated by brightness
    ramp=np.where(y<0.5, lt+(md-lt)*(y/0.5), md+(dk-md)*((y-0.5)/0.5))
    blue=((h>185)&(h<250)&(s>0.12)).astype(float)[...,None]
    w=np.clip((s[...,None]-0.12)/0.25,0,1)*blue
    t=np.clip(v[...,None],0,1)
    if n=='logo':
        # blue square -> deep background, white lock -> metal
        dark=bg+ (md-bg)*0.10*t
        col=ramp*(0.55+0.45*t)
        rgb=a[...,:3]*(1-w)+dark*w
        white=((s<0.18)&(v>0.75)).astype(float)[...,None]
        rgb=rgb*(1-white)+col*white
    else:
        # blue glows/shapes -> metal tones, keeping light/shade
        col=lt*(t**2)+md*(1-t**2)*0.9+dk*0.1*(1-t)
        col=col*(0.75+0.25*t)
        rgb=a[...,:3]*(1-w)+col*w
    return to_img(rgb,a[...,3])
def render(theme,n): return metal(n,theme) if (theme in METAL and n=='logo') else accent(n,theme)

def lock_alpha():
    """Soft mask of the lock (white body plus the mic inside it) in the original logo."""
    from PIL import ImageDraw, ImageFilter
    a,hsv=load('logo'); s,v=hsv[...,1],hsv[...,2]
    white=((s<0.2)&(v>0.75)&(a[...,3]>0.5))
    m=Image.fromarray((white*255).astype('uint8')).copy(); ImageDraw.floodfill(m,(0,0),128)
    lock=(np.asarray(m)!=128)
    return np.asarray(Image.fromarray((lock*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.8))).astype(float)/255

def flat_colors(theme):
    """Solid background, lock and mic colours for the flat (no gradient) logo."""
    g=np.asarray(render(theme,'logo').convert('RGBA')).astype(float)/255
    a,hsv=load('logo'); s=hsv[...,1]; la=lock_alpha()
    bgm=(la<0.05)&(a[...,3]>0.9); micm=(la>0.95)&(s>0.3)
    if theme in METAL:
        lt,md,dk,bg=[hx(c) for c in METAL[theme]]
        return bg, md, bg
    return np.median(g[...,:3][bgm],axis=0), np.array([1.0,1.0,1.0]), np.median(g[...,:3][micm],axis=0)

def flat_logo(theme):
    a,hsv=load('logo'); s=hsv[...,1]; la=lock_alpha()[...,None]
    cb,cw,cm=flat_colors(theme)
    wh=(1-np.clip(s/0.45,0,1))[...,None]          # white lock vs coloured mic, anti-aliased
    glyph=cw*wh+cm*(1-wh)
    rgb=cb*(1-la)+glyph*la
    return to_img(rgb,a[...,3])
if __name__=='__main__':
    SIZES={'logo':384,'onboarding_voice':720,'onboarding_clap':720,'onboarding_private':720,'paywall_hero':720}
    for t in THEMES:
        os.makedirs(f'{OUT}/art/{t}',exist_ok=True)
        for n in NAMES:
            im=render(t,n); im.thumbnail((SIZES[n],SIZES[n]),Image.LANCZOS)
            im.save(f'{OUT}/art/{t}/{n}.webp','WEBP',quality=82,method=6)
        im=flat_logo(t); im.thumbnail((384,384),Image.LANCZOS)
        im.save(f'{OUT}/art/{t}/logo_flat.webp','WEBP',quality=82,method=6)
