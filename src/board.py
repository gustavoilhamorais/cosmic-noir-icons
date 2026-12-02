"""Compare the system's original icons with this theme.

usage: board.py <theme_dir> <out.png> light,dark[,wall] <icon names...>
set BOARD_WALLPAPER=/path/to/image to use it as the 'wall' background.
"""
import sys, os, io, gi, cairo
gi.require_version('GdkPixbuf','2.0')
from gi.repository import GdkPixbuf
H='/usr/share/icons/hicolor'; FP=os.path.expanduser('~/.local/share/flatpak/exports/share/icons/hicolor/scalable/apps')
CP='/usr/share/icons/Cosmic/scalable'
WALL=os.environ.get('BOARD_WALLPAPER')  # optional image for the 'wall' background
SIZES=(16,24,32,48,128)
def orig(name,size):
    for c in (f'{H}/{size}x{size}/apps/{name}.svg', f'{H}/scalable/apps/{name}.svg', f'{FP}/{name}.svg',
              f'{CP}/places/{name}.svg', f'{CP}/status/{name}.svg'):
        if os.path.exists(c): return c
def new(theme,name,size):
    for ctx in ('apps','places'):
        c=f'{theme}/{size}x{size}/{ctx}/{name}.svg'
        if os.path.exists(c): return c
def surf(path,size):
    pb=GdkPixbuf.Pixbuf.new_from_file_at_size(path,size,size)
    ok,buf=pb.save_to_bufferv('png',[],[]); return cairo.ImageSurface.create_from_png(io.BytesIO(buf))
def wall(W,Hh):
    pb=GdkPixbuf.Pixbuf.new_from_file(WALL); s=Hh/pb.get_height()*1.0
    pb=pb.scale_simple(max(W,int(pb.get_width()*s)),Hh,GdkPixbuf.InterpType.BILINEAR)
    ok,buf=pb.save_to_bufferv('png',[],[]); return cairo.ImageSurface.create_from_png(io.BytesIO(buf))
def board(theme,names,out,bgs=('light','dark','wall'),sizes=SIZES):
    pad=10; half=sum(sizes)+pad*(len(sizes)+1); gap=24
    panelw=half*2+gap; rowh=max(sizes)+pad*2
    W=panelw*len(bgs)+gap*(len(bgs)-1); Hh=rowh*len(names)
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,Hh); c=cairo.Context(s)
    for bi,bg in enumerate(bgs):
        x0=bi*(panelw+gap)
        c.save(); c.rectangle(x0,0,panelw,Hh); c.clip()
        if bg=='light': c.set_source_rgb(.93,.93,.94); c.paint()
        elif bg=='dark': c.set_source_rgb(.11,.11,.12); c.paint()
        elif WALL:
            ws=wall(panelw,Hh); c.set_source_surface(ws,x0,0); c.paint()
        else:
            c.set_source_rgb(.55,.45,.6); c.paint()
        c.restore()
        for i,n in enumerate(names):
            for k,getter in enumerate((lambda sz:orig(n,sz), lambda sz:new(theme,n,sz))):
                x=x0+k*(half+gap)+pad
                for sz in sizes:
                    p=getter(sz)
                    if p:
                        c.set_source_surface(surf(p,sz),x,i*rowh+pad+(max(sizes)-sz)/2); c.paint()
                    x+=sz+pad
        c.set_source_rgba(.5,.5,.5,.5); c.rectangle(x0+half+gap/2-1,0,2,Hh); c.fill()
    s.write_to_png(out)
if __name__=='__main__':
    theme,out,bgs=sys.argv[1],sys.argv[2],sys.argv[3].split(',')
    board(theme,sys.argv[4:],out,bgs)
