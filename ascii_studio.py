#!/usr/bin/env python3
"""ASCII Studio — full-screen native terminal application for macOS/Linux."""
import ast, base64, math, os, select, shlex, shutil, struct, sys, termios, time, tty, zlib, unicodedata
from pathlib import Path
import cv2
import numpy as np
from player import decode, render, fit, clock, RESET, ESC, out, play

ROOT=Path(__file__).resolve().parent
EXPORTS=ROOT/'exports'
C=ESC+'38;2;0;224;255m'; M=ESC+'38;2;218;79;255m'; W=ESC+'38;2;234;239;255m'; D=ESC+'38;2;125;139;171m'; G=ESC+'38;2;76;240;149m'; B=ESC+'48;2;88;20;138m'; BLACK=ESC+'48;2;0;0;0m'
LOGO_A=[r'    ___   _____ __________  ____',r'   /   | / ___// ____/  _/ /  _/',r'  / /| | \__ \/ /    / /   / /  ',r' / ___ |___/ / /____/ /  _/ /   ',r'/_/  |_/____/\____/___/ /___/   ']
LOGO_B=[r'   _____ ________  ______  _______  ',r'  / ___//_  __/ / / / __ \/  _/ __ \ ',r'  \__ \  / / / / / / / / // // / / / ',r' ___/ / / / / /_/ / /_/ // // /_/ /  ',r'/____/ /_/  \____/_____/___/\____/   ']
MENU=['Convertir une vidéo','Lire une conversion','Mes conversions','Plein écran','À propos','Quitter']

# All panel strings are padded before adding ANSI codes; every border aligns in cells.
def plain(s,n):
    result=[]; cells=0
    for c in str(s):
        if unicodedata.combining(c):
            if result: result.append(c)
            continue
        if not c.isprintable(): c=' '
        width=2 if unicodedata.east_asian_width(c) in ('W','F') else 1
        if cells+width>n: break
        result.append(c); cells+=width
    return ''.join(result)+' '*max(0,n-cells)
def top(n,title,col):
    t='[ '+title+' ]'; t=t[:n-3]
    return col+'╭'+t+'─'*(n-2-len(t))+'╮'+RESET
def bottom(n,col): return col+'╰'+'─'*(n-2)+'╯'+RESET
def row(n,s='',col=C,ink=W): return col+'│'+RESET+ink+plain(s,n-2)+RESET+col+'│'+RESET
def artrow(n,s,visible,col=C): return col+'│'+RESET+s+' '*max(0,n-2-visible)+col+'│'+RESET

def terminal_size():
    s=shutil.get_terminal_size((120,40)); return s.columns-1,s.lines

def clean_path(s):
    s=s.strip()
    if not s: return None
    direct=Path(s.strip('"\'')).expanduser()
    if direct.is_file(): return direct
    try:
        parts=shlex.split(s)
        if len(parts)==1: return Path(parts[0]).expanduser()
    except ValueError: pass
    return direct

def unique_export(path,data):
    w,h,n,fps,frames=data; EXPORTS.mkdir(exist_ok=True)
    target=EXPORTS/(path.stem+'_ascii.py'); i=2
    while target.exists(): target=EXPORTS/(path.stem+f'_ascii_{i}.py'); i+=1
    packed=zlib.compress(struct.pack('<HHIf',w,h,n,fps)+frames,5)
    blob=base64.b85encode(packed).decode('ascii')
    chunks='\n'.join('    '+repr(blob[i:i+100]) for i in range(0,len(blob),100))
    source=(ROOT/'player.py').read_text(encoding='utf-8')
    target.write_text('# -*- coding: utf-8 -*-\n'+source+'\n\nDATA = (\n'+chunks+'\n)\n\nif __name__ == "__main__":\n    play(*decode(DATA), name='+repr(path.stem)+')\n',encoding='utf-8')
    return target

def load_export(path):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='DATA' for t in node.targets): return decode(ast.literal_eval(node.value))
    raise ValueError('Export non reconnu.')

def convert(path,callback):
    cap=cv2.VideoCapture(str(path))
    try:
        if not cap.isOpened(): raise ValueError('Vidéo illisible ou codec non pris en charge.')
        sourcefps=cap.get(cv2.CAP_PROP_FPS)
        if not math.isfinite(sourcefps) or sourcefps<=0: sourcefps=25.
        total=int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        ok,frame=cap.read()
        if not ok: raise ValueError('Aucune image lisible.')
        sh,sw=frame.shape[:2]; duration=total/sourcefps if total>0 else 0
        fps=min(24.,sourcefps)
        if duration: fps=min(fps,max(1.,2400/duration))
        budget=min(320*180,max(3500,int(100_000_000/(3*max(1,duration*fps))))) if duration else 320*180
        scale=min(1.,320/sw,240/sh,math.sqrt(budget/(sw*sh)))
        w,h=max(1,round(sw*scale)),max(1,round(sh*scale)); frames=bytearray(); i=n=0; next_sample=0.; last=-1.
        while True:
            if i/sourcefps+1e-8>=next_sample:
                small=cv2.cvtColor(cv2.resize(frame,(w,h),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)
                frames.extend(small.tobytes()); n+=1; next_sample+=1/fps
                if len(frames)>160_000_000: raise ValueError('Vidéo trop longue. Utilisez un extrait plus court.')
                now=time.monotonic()
                if now-last>.15:
                    callback((w,h,1,fps,small.tobytes()),min(1,(i+1)/total) if total else None,n); last=now
            ok,frame=cap.read(); i+=1
            if not ok: break
        return w,h,n,fps,frames
    finally: cap.release()

# A procedural animated sample provides a real ASCII preview before importing a video.
def demo():
    w,h=160,90; y,x=np.mgrid[-1:1:complex(h),-1.78:1.78:complex(w)]; rr=np.sqrt(x*x+y*y); a=np.arctan2(y,x); data=[]
    rng=np.random.default_rng(42); stars=rng.random((h,w))>.993
    for k in range(32):
        phase=k*2*np.pi/32; wave=(np.sin(a*7+rr*14-phase)+1)/2; ring=np.exp(-((rr-.68-.04*np.sin(a*5+phase))/.045)**2); halo=np.exp(-((rr-.73)/.20)**2)*wave; core=np.clip(1-rr/.66,0,1)*(.5+.5*np.cos(x*13+y*9-phase)); rays=np.exp(-((rr-.92)/.35)**2)*wave**9
        rgb=np.stack([20+150*ring+95*halo+160*core+90*rays,12+180*ring+65*halo+110*core+20*rays,28+225*ring+190*halo+150*core+160*rays],axis=-1)
        rgb*=np.clip(1.35-rr,.05,1)[...,None]; rgb[stars]=[160,180,255]; data.append(np.clip(rgb,0,255).astype('uint8').tobytes())
    return w,h,len(data),12.,b''.join(data)

# Vectorized sampling + contrast-aware characters; output is genuine terminal text.
RAMP=' .,:;irsXA253hMHGS#9B&@'
def fast_render(raw,w,h,dw,dh):
    pixels=np.frombuffer(raw,dtype=np.uint8).reshape(h,w,3)
    im=cv2.resize(pixels,(dw,dh),interpolation=cv2.INTER_AREA).astype(np.int32)
    lum=(54*im[:,:,0]+183*im[:,:,1]+19*im[:,:,2])/256
    bright=im.max(axis=2); density=np.clip(np.rint((np.maximum(lum,bright*.35)/255)**.67*(len(RAMP)-1)),1,len(RAMP)-1).astype(int); density[bright<12]=0
    fg=np.minimum(255,im*5//4+8)//8*8; bg=im//7//8*8
    lines=[]
    for yy in range(dh):
        line=[]; prev=None
        for xx in range(dw):
            ch=RAMP[density[yy,xx]]; key=(*fg[yy,xx],*bg[yy,xx]) if ch!=' ' else (0,0,0,0,0,0)
            if key!=prev:
                r,g,b,br,bg_,bb=key; line.append(f'{ESC}38;2;{r};{g};{b};48;2;{br};{bg_};{bb}m'); prev=key
            line.append(ch)
        lines.append(''.join(line)+RESET)
    return lines

class Studio:
    def __init__(self):
        self.data=demo(); self.is_demo=True; self.name='Démo / nébuleuse'; self.target=None; self.selected=0; self.paused=False; self.started=time.monotonic(); self.index=0; self.logs=[]; self.mode='main'; self.files=[]; self.file_idx=0; self.progress=None; self.status='PRÊT'; self.old=None; self.cache=None
        self.log('Moteur RGB 24 bits initialisé.'); self.log('Démonstration animée chargée.'); self.log('Importez une vidéo pour commencer.')
    def log(self,s): self.logs.append(time.strftime('%H:%M:%S')+'  '+s); self.logs=self.logs[-50:]
    def reset_play(self): self.index=0; self.started=time.monotonic(); self.paused=False; self.cache=None
    def draw(self):
        cols,rows=terminal_size()
        if cols<64 or rows<23:
            out(ESC+'H'+ESC+'2J'+M+'ASCII STUDIO'+RESET+'\r\nAgrandissez le terminal (64 × 23 minimum). Q : quitter.'); return
        header=[]
        if cols>=90 and rows>=32:
            header.append(top(cols,' ASCII STUDIO / CLI  v4.0 ',M))
            for aa,bb in zip(LOGO_A,LOGO_B):
                p=max(0,(cols-2-len(aa)-len(bb))//2); txt=' '*p+M+aa+C+bb+RESET; header.append(artrow(cols,txt,p+len(aa)+len(bb),M))
            header.append(row(cols,'VIDEO  →  ASCII   /   HD   •   TRUECOLOR   •   AUTO'.center(cols-2),M,D)); header.append(bottom(cols,M))
        else: header=[top(cols,'ASCII STUDIO / CLI v4.0',M),row(cols,'VIDEO → ASCII  /  RGB 24 BIT  /  AUTO'.center(cols-2),M,C),bottom(cols,M)]
        logh=5 if rows>=29 else 4; bodyh=rows-len(header)-logh-1
        left=min(35,max(25,cols//4)); right=cols-left-1
        menu_h=10 if bodyh>=19 else 8
        menu=[top(left,'MENU',M)]
        for i,label in enumerate(MENU):
            s=plain(f' {"›" if i==self.selected else " "} {label}',left-7)+f' [{(i+1)%6 if i!=5 else 0}]'
            menu.append(row(left,s,M,(B+W) if i==self.selected else W))
        while len(menu)<menu_h-1: menu.append(row(left,'',M))
        menu.append(bottom(left,M))
        w,h,n,fps,frames=self.data
        info=[top(left,'INFOS',C)]
        fields=[('Entrée',self.name),('Sortie',self.target.name if self.target else '—'),('Format',f'{w}×{h} / RGB'),('FPS',f'{fps:g}'),('Durée',clock(n/fps)),('Statut',self.status)]
        room=bodyh-len(menu)
        for label,value in fields[:max(0,room-2)]: info.append(row(left,f' {label:<7}: {value}',C,G if label=='Statut' else W))
        while len(info)<room-1: info.append(row(left,'',C))
        info.append(bottom(left,C)); side=menu+info
        main=[top(right,'APERÇU ASCII / '+('DÉMO' if self.is_demo else 'RGB'),C)]
        avail=bodyh-3
        dw,dh=fit(w,h,right-4,avail)
        if self.mode in ('files','about'):
            title='MES CONVERSIONS' if self.mode=='files' else 'À PROPOS'
            main=[top(right,title,C)]
            if self.mode=='files':
                entries=self.files or [None]; offset=max(0,self.file_idx-max(0,avail-2)); visible=entries[offset:offset+avail]
                for j,f in enumerate(visible,offset): main.append(row(right,(' > ' if j==self.file_idx else '   ')+(f.name if f else 'Aucun export disponible.'),C,B+W if j==self.file_idx else W))
            else:
                for line in [' ASCII STUDIO / V4.0',' Interface native de terminal.',' Conversion automatique • RGB 24 bits.',' Export Python autonome dans exports/.',' Aucun navigateur, aucun serveur.']: main.append(row(right,line,C))
            while len(main)<bodyh-2: main.append(row(right,'',C))
            main.append(row(right,' Entrée : ouvrir   Échap : retour',C,D)); main.append(bottom(right,C))
        else:
            if not self.paused and self.status!='CONVERSION': self.index=int((time.monotonic()-self.started)*fps)%n
            idx=min(n-1,self.index); key=(id(frames),idx,dw,dh)
            if self.cache is None or self.cache[0]!=key:
                stride=w*h*3; self.cache=(key,fast_render(memoryview(frames)[idx*stride:(idx+1)*stride],w,h,dw,dh))
            art=self.cache[1]; pad=(right-2-dw)//2; above=(avail-dh)//2
            main.extend(row(right,'',C) for _ in range(above))
            main.extend(artrow(right,' '*pad+line,pad+dw,C) for line in art)
            while len(main)<bodyh-2: main.append(row(right,'',C))
            fraction=self.progress if self.progress is not None else (idx+1)/n
            prefix=' '+('CONV' if self.status=='CONVERSION' else 'II' if self.paused else '▶')+' '+clock(idx/fps)+' / '+clock(n/fps)+'  '
            suffix=f' {fraction:4.0%}' if self.status=='CONVERSION' else f' {fps:g} FPS'; bw=max(1,right-2-len(prefix)-len(suffix)); fill=round(bw*fraction)
            main.append(artrow(right,W+prefix+C+'━'*fill+D+'─'*(bw-fill)+W+suffix+RESET,len(prefix)+bw+len(suffix),C)); main.append(bottom(right,C))
        journal=[top(cols,'JOURNAL',M)]
        for line in self.logs[-(logh-2):]: journal.append(row(cols,' '+line,M,G if 'terminée' in line else D))
        while len(journal)<logh-1: journal.append(row(cols,'',M))
        journal.append(bottom(cols,M))
        footer=plain('  ↑↓ Naviguer   Entrée Sélectionner   Espace Pause   R Rejouer   F Plein écran   Q Quitter',cols)
        lines=header+[a+' '+b for a,b in zip(side,main)]+journal+[D+footer+RESET]
        out(ESC+'H'+BLACK+('\r\n'.join(lines)).replace(RESET,RESET+BLACK)+ESC+'J')
    def prompt_path(self):
        termios.tcsetattr(sys.stdin.fileno(),termios.TCSADRAIN,self.old)
        out(ESC+'?25h'+ESC+'2J'+ESC+'H'+M+'ASCII STUDIO / IMPORT VIDÉO'+RESET+'\r\n\r\nGlissez votre vidéo ici ou collez son chemin.\r\nEntrée vide : retour.\r\n\r\n'+C+'❯ '+RESET)
        try: return clean_path(input())
        finally: tty.setcbreak(sys.stdin.fileno()); out(ESC+'?25l'+ESC+'2J')
    def import_video(self,path):
        if not path: return
        if not path.is_file(): raise ValueError('Fichier introuvable : '+str(path))
        self.name=path.name; self.target=None; self.is_demo=False; self.status='CONVERSION'; self.index=0; self.log('Vidéo chargée : '+path.name)
        def update(data,fraction,n):
            self.data=data; self.index=0; self.progress=fraction; self.cache=None; self.draw()
        self.data=convert(path,update); self.log('Encodage du script Python…'); self.progress=1.; self.draw()
        self.target=unique_export(path,self.data); self.progress=None; self.status='PRÊT'; self.log('Conversion terminée ! '+str(self.data[2])+' images.'); self.log('Python : exports/'+self.target.name); self.reset_play()
    def fullscreen(self):
        termios.tcsetattr(sys.stdin.fileno(),termios.TCSADRAIN,self.old)
        out(RESET+ESC+'?25h'+ESC+'?1049l')
        try: play(*self.data,name=self.name)
        finally: tty.setcbreak(sys.stdin.fileno()); out(ESC+'?1049h'+ESC+'?25l'+ESC+'2J'); self.cache=None
    def action(self,i):
        if i==0: self.import_video(self.prompt_path())
        elif i in (1,2): self.files=sorted(EXPORTS.glob('*.py')); self.file_idx=0; self.mode='files'
        elif i==3: self.fullscreen()
        elif i==4: self.mode='about'
        elif i==5: return False
        return True
    def handle(self,k):
        if k in ('q','\x03'): return False
        if self.mode!='main':
            if k=='esc': self.mode='main'
            elif self.mode=='files':
                if k=='up': self.file_idx=max(0,self.file_idx-1)
                elif k=='down': self.file_idx=min(max(0,len(self.files)-1),self.file_idx+1)
                elif k=='enter' and self.files:
                    self.target=self.files[self.file_idx]; self.data=load_export(self.target); self.name=self.target.stem; self.is_demo=False; self.mode='main'; self.reset_play(); self.log('Export chargé : '+self.target.name)
            elif k=='enter': self.mode='main'
            return True
        if k=='up': self.selected=(self.selected-1)%len(MENU)
        elif k=='down': self.selected=(self.selected+1)%len(MENU)
        elif k=='enter': return self.action(self.selected)
        elif k in '123450' and k: return self.action(5 if k=='0' else int(k)-1)
        elif k=='f': self.fullscreen()
        elif k=='r': self.reset_play()
        elif k==' ': 
            self.paused=not self.paused
            if not self.paused: self.started=time.monotonic()-self.index/self.data[3]
        return True
    def run(self,path=None):
        fd=sys.stdin.fileno(); self.old=termios.tcgetattr(fd); tty.setcbreak(fd); out(ESC+'?1049h'+ESC+'?25l'+ESC+'2J'+BLACK)
        try:
            if path: self.import_video(path)
            while True:
                self.draw()
                if select.select([fd],[],[],.045)[0]:
                    raw=os.read(fd,1)
                    if not raw: break
                    if raw==b'\x1b':
                        rest=b''
                        while len(rest)<8 and select.select([fd],[],[],.025)[0]:
                            rest+=os.read(fd,1)
                            if rest in (b'[A',b'[B',b'OA',b'OB'): break
                        k={b'[A':'up',b'[B':'down',b'OA':'up',b'OB':'down'}.get(rest,'esc')
                    else: k='enter' if raw in (b'\r',b'\n') else raw.decode('utf-8','ignore').lower()
                    try:
                        if not self.handle(k): break
                    except (Exception,KeyboardInterrupt) as e:
                        self.status='ERREUR'; self.progress=None; self.log('Erreur : '+(str(e) or 'annulé')); self.reset_play()
        finally: termios.tcsetattr(fd,termios.TCSADRAIN,self.old); out(RESET+ESC+'?25h'+ESC+'?1049l')

if __name__=='__main__':
    if not sys.stdin.isatty() or not sys.stdout.isatty(): sys.exit('Lancez ASCII Studio dans un vrai terminal.')
    try: Studio().run(Path(sys.argv[1]).expanduser() if len(sys.argv)>1 else None)
    except KeyboardInterrupt: pass
