import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0,os.path.dirname(__file__)); import render as R
RES=sys.argv[1]; PREV=sys.argv[2]
D={'mdpi':1,'hdpi':1.5,'xhdpi':2,'xxhdpi':3,'xxxhdpi':4}
# lock mask from the original logo: white lock + enclosed holes (the mic)
a,hsv=R.load('logo'); s,v=hsv[...,1],hsv[...,2]
white=((s<0.2)&(v>0.75)&(a[...,3]>0.5))
m=Image.fromarray((white*255).astype('uint8'))
flood=m.copy(); ImageDraw.floodfill(flood,(0,0),128)
f=np.asarray(flood); lock=(f!=128)
alpha=Image.fromarray((lock*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.8))
bbox=alpha.getbbox(); print('lock bbox',bbox)
xml=[]; sheet=[]
for t in R.THEMES:
    logo=R.render(t,'logo')
    glyph=logo.copy(); glyph.putalpha(alpha); glyph=glyph.crop(bbox)
    big=logo.resize((512,512)).convert('RGB')
    c1='#%02X%02X%02X'%big.getpixel((60,40)); c2='#%02X%02X%02X'%big.getpixel((452,470))
    for d,k in D.items():
        os.makedirs(f'{RES}/mipmap-{d}',exist_ok=True)
        n=int(48*k); logo.resize((n,n),Image.LANCZOS).save(f'{RES}/mipmap-{d}/ic_launcher_{t}.png',optimize=True)
        F=int(108*k); fg=Image.new('RGBA',(F,F),(0,0,0,0))
        g=glyph.copy(); sc=0.46*F/max(g.size); g=g.resize((max(1,int(g.width*sc)),max(1,int(g.height*sc))),Image.LANCZOS)
        fg.paste(g,((F-g.width)//2,(F-g.height)//2),g); fg.save(f'{RES}/mipmap-{d}/ic_launcher_fg_{t}.png',optimize=True)
    os.makedirs(f'{RES}/drawable',exist_ok=True)
    open(f'{RES}/drawable/ic_launcher_bg_{t}.xml','w').write(f'''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <gradient android:angle="315" android:startColor="{c1}" android:endColor="{c2}" />
</shape>
''')
    os.makedirs(f'{RES}/mipmap-anydpi-v26',exist_ok=True)
    open(f'{RES}/mipmap-anydpi-v26/ic_launcher_{t}.xml','w').write(f'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_bg_{t}" />
    <foreground android:drawable="@mipmap/ic_launcher_fg_{t}" />
    <monochrome android:drawable="@mipmap/ic_launcher_fg_{t}" />
</adaptive-icon>
''')
    # preview: circle mask of adaptive icon
    F=216; bg=Image.linear_gradient('L').rotate(45).resize((F,F))
    col=Image.composite(Image.new('RGB',(F,F),c2),Image.new('RGB',(F,F),c1),bg)
    fg=Image.open(f'{RES}/mipmap-xhdpi/ic_launcher_fg_{t}.png'); col.paste(fg,(0,0),fg)
    mk=Image.new('L',(F,F),0); ImageDraw.Draw(mk).ellipse((F*0.17,F*0.17,F*0.83,F*0.83),255)
    tile=Image.new('RGB',(F,F),(230,230,230)); tile.paste(col,(0,0),mk); sheet.append(tile)
sh=Image.new('RGB',(len(sheet)*110,110),(230,230,230))
for i,im in enumerate(sheet): sh.paste(im.crop((30,30,186,186)).resize((106,106)),(i*110,2))
sh.save(PREV)
