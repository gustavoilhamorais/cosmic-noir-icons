import sys, os, io, gi, cairo
gi.require_version('GdkPixbuf','2.0')
from gi.repository import GdkPixbuf
theme=sys.argv[1]; out=sys.argv[2]; names=sys.argv[3:]
Z=4; sizes=(16,24,32); pad=8
def surf(p,sz):
    pb=GdkPixbuf.Pixbuf.new_from_file_at_size(p,sz,sz); ok,b=pb.save_to_bufferv('png',[],[])
    return cairo.ImageSurface.create_from_png(io.BytesIO(b))
cols=len(names); cw=sum(sizes)*Z+pad*4; rh=32*Z+pad*2
bgs=[(.93,.93,.94),(.11,.11,.12)]
W=cw*min(cols,6); rows=(cols+5)//6; Hh=rh*rows*2
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,Hh); c=cairo.Context(s)
for bi,bg in enumerate(bgs):
    c.set_source_rgb(*bg); c.rectangle(0,bi*rh*rows,W,rh*rows); c.fill()
    for i,n in enumerate(names):
        x=(i%6)*cw+pad; y=bi*rh*rows+(i//6)*rh+pad
        for sz in sizes:
            p=None
            for ctx in ('apps','places'):
                q=f'{theme}/{sz}x{sz}/{ctx}/{n}.svg'
                if os.path.exists(q): p=q
            im=surf(p,sz); c.save(); c.translate(x,y); c.scale(Z,Z)
            c.set_source_surface(im,0,0); c.get_source().set_filter(cairo.FILTER_NEAREST); c.paint(); c.restore()
            x+=sz*Z+pad
s.write_to_png(out)
