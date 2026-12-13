"""Portable ANSI player. No third-party dependencies."""
import os, sys, time, shutil, base64, zlib, struct
from contextlib import contextmanager

ESC='\x1b['
RESET=ESC+'0m'
CYAN=ESC+'38;2;80;221;242m'
PURPLE=ESC+'38;2;190;111;255m'
DIM=ESC+'38;2;132;145;164m'
WHITE=ESC+'38;2;230;235;244m'
RAMP=' .,:;irsXA253hMHGS#9B&@'

def enable_ansi():
    if os.name=='nt':
        import ctypes
        k=ctypes.windll.kernel32; h=k.GetStdHandle(-11); mode=ctypes.c_ulong()
        if k.GetConsoleMode(h,ctypes.byref(mode)): k.SetConsoleMode(h,mode.value|4)

def out(s):
    sys.stdout.write(s); sys.stdout.flush()

def rgb(r,g,b,bg=False):
    return f'{ESC}{48 if bg else 38};2;{r};{g};{b}m'

@contextmanager
def keyboard():
    if os.name=='nt':
        import msvcrt
        def get():
            if not msvcrt.kbhit(): return ''
            c=msvcrt.getwch()
            if c in ('\x00','\xe0'):
                if msvcrt.kbhit(): msvcrt.getwch()
                return ''
            return c.lower()
        yield get
    else:
        import termios, tty, select
        fd=sys.stdin.fileno(); old=termios.tcgetattr(fd)
        try:
            tty.setcbreak(fd)
            def get():
                return sys.stdin.read(1).lower() if select.select([sys.stdin],[],[],0)[0] else ''
            yield get
        finally: termios.tcsetattr(fd,termios.TCSADRAIN,old)

def fit(w,h,cols,rows):
    # Most terminal cells are approximately twice as tall as they are wide.
    dw=max(1,min(w,cols,int(rows*w*2/h)))
    dh=max(1,min(rows,round(dw*h/w/2)))
    return dw,dh

def render(raw,w,h,dw,dh):
    # Sample the original raster, with a small two-by-two box filter on downsampling.
    xs=[(min(w-1,int((x+.25)*w/dw)),min(w-1,int((x+.75)*w/dw))) for x in range(dw)]
    ys=[(min(h-1,int((y+.25)*h/dh)),min(h-1,int((y+.75)*h/dh))) for y in range(dh)]
    lines=[]
    for ya,yb in ys:
        line=[]; last=None
        for xa,xb in xs:
            a=(ya*w+xa)*3; b=(ya*w+xb)*3; c=(yb*w+xa)*3; d=(yb*w+xb)*3
            r=(raw[a]+raw[b]+raw[c]+raw[d])//4; g=(raw[a+1]+raw[b+1]+raw[c+1]+raw[d+1])//4; bl=(raw[a+2]+raw[b+2]+raw[c+2]+raw[d+2])//4
            lum=(54*r+183*g+19*bl)/256
            if max(r,g,bl)<8:
                key=(0,0,0,0,0,0); ch=' '
            else:
                density=(lum/255)**.70
                ch=RAMP[max(1,min(len(RAMP)-1,round(density*(len(RAMP)-1))))]
                # Slight background tint retains shadow detail without becoming a solid mosaic.
                key=(min(255,round(r*1.25+9)),min(255,round(g*1.25+9)),min(255,round(bl*1.25+9)),r//6,g//6,bl//6)
            if key!=last:
                line.append(rgb(*key[:3])+rgb(*key[3:],bg=True)); last=key
            line.append(ch)
        lines.append(''.join(line)+RESET)
    return lines

def decode(blob):
    data=zlib.decompress(base64.b85decode(blob)); w,h,n,fps=struct.unpack_from('<HHIf',data)
    frames=memoryview(data)[12:]; stride=w*h*3
    if not w or not h or not n or len(frames)!=n*stride or fps<=0: raise ValueError('Animation invalide')
    return w,h,n,fps,frames

def clock(t): return f'{int(t)//60:02}:{int(t)%60:02}'

def play(w,h,n,fps,frames,name='Animation'):
    if not sys.stdout.isatty() or not sys.stdin.isatty():
        raise RuntimeError('Ouvrez ce programme dans un vrai terminal (pas IDLE).')
    enable_ansi(); stride=w*h*3; paused=False; index=0; deadline=time.monotonic(); cached=None
    out(ESC+'?1049h'+ESC+'?25l'+ESC+'2J')
    try:
        with keyboard() as key:
            while True:
                k=key()
                if k in ('q','\x03','\x1b'): break
                if k==' ': paused=not paused; deadline=time.monotonic(); cached=None
                if k=='r': index=0; deadline=time.monotonic(); cached=None
                cols,rows=shutil.get_terminal_size((100,30)); cols=max(1,cols-1)
                if cols<32 or rows<10:
                    state=('small',cols,rows)
                    if cached!=state: out(ESC+'2J'+ESC+'H'+'Agrandissez le terminal. Q : quitter'); cached=state
                    time.sleep(.05); continue
                now=time.monotonic()
                if not paused and now>=deadline:
                    if cached is not None:
                        step=max(1,int((now-deadline)*fps)+1); index=(index+step)%n; deadline+=step/fps
                    else: deadline=now+1/fps
                state=(index,cols,rows,paused)
                if state!=cached:
                    dw,dh=fit(w,h,cols-4,rows-7)
                    art=render(frames[index*stride:(index+1)*stride],w,h,dw,dh)
                    pad=(cols-dw)//2
                    title=' ASCII STUDIO / RGB PLAYER '
                    info=f' {name}  |  {dw}x{dh}  |  {fps:g} FPS'
                    barw=max(5,min(38,cols-30)); progress=round((index+1)/n*barw)
                    bar='━'*progress+'─'*(barw-progress)
                    status=f' {"PAUSE" if paused else "PLAY"}  {clock(index/fps)}/{clock(n/fps)}  '
                    result=[ESC+'H',PURPLE+title[:cols]+RESET+ESC+'K',DIM+info[:cols]+RESET+ESC+'K',CYAN+'─'*cols+RESET]
                    result.extend(' '*pad+line+ESC+'K' for line in art)
                    result.extend(['']*max(0,rows-7-dh))
                    result.extend([CYAN+'─'*cols+RESET,(WHITE+status+CYAN+bar+RESET+ESC+'K'),DIM+' [ESPACE] Pause   [R] Rejouer   [Q] Quitter'[:cols]+RESET+ESC+'K'])
                    out('\r\n'.join(result)+ESC+'J'); cached=state
                time.sleep(.008 if not paused else .04)
    finally: out(RESET+ESC+'?25h'+ESC+'?1049l')
