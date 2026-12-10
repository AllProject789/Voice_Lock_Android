import sys, os
sys.argv=[sys.argv[0],'/tmp/unused']+sys.argv[1:]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image
RES=sys.argv[2]
D={'mdpi':1,'hdpi':1.5,'xhdpi':2,'xxhdpi':3,'xxxhdpi':4}
la=Image.fromarray((R.lock_alpha()*255).astype('uint8')); bbox=la.getbbox()
for t in R.THEMES:
    logo=R.flat_logo(t)
    cb,_,_=R.flat_colors(t); hexc='#%02X%02X%02X'%tuple(int(round(x*255)) for x in cb)
    glyph=logo.copy(); glyph.putalpha(la); glyph=glyph.crop(bbox)
    for d,k in D.items():
        n=int(48*k); logo.resize((n,n),Image.LANCZOS).save(f'{RES}/mipmap-{d}/ic_launcher_{t}_flat.webp','WEBP',quality=90,method=6)
        F=int(108*k); fg=Image.new('RGBA',(F,F),(0,0,0,0)); g=glyph.copy(); sc=0.46*F/max(g.size)
        g=g.resize((max(1,int(g.width*sc)),max(1,int(g.height*sc))),Image.LANCZOS); fg.paste(g,((F-g.width)//2,(F-g.height)//2),g)
        fg.save(f'{RES}/mipmap-{d}/ic_launcher_fg_{t}_flat.webp','WEBP',quality=90,method=6)
    open(f'{RES}/drawable/ic_launcher_bg_{t}_flat.xml','w').write(f'''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="{hexc}" />
</shape>
''')
    open(f'{RES}/mipmap-anydpi-v26/ic_launcher_{t}_flat.xml','w').write(f'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_bg_{t}_flat" />
    <foreground android:drawable="@mipmap/ic_launcher_fg_{t}_flat" />
    <monochrome android:drawable="@mipmap/ic_launcher_fg_{t}_flat" />
</adaptive-icon>
''')
    print(t,hexc)
