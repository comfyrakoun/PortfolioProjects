"""Draw an original, reproducible portrait visualization of a pinned CSV aggregate.

Requirements: Python 3, Pillow, ffmpeg. No external images; optional original
mascot file is not necessary to reproduce the data visualization.
"""
import argparse, math, subprocess
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from analysis import read_groups, cumulative

W,H=1080,1920
FPS=24
DURATION=24
BG="#0b1427"
INK="#f4ede0"
MUTED="#a1b2cb"
COLORS={"Transit":"#6edbc8","Radial Velocity":"#ffbb71","Microlensing":"#d7a7fa","Imaging":"#88b9ff","Other":"#c4cbd7"}
DISPLAY={"Transit":"Transit","Radial Velocity":"Radial velocity","Microlensing":"Microlensing","Imaging":"Direct imaging","Other":"Other methods"}

def category(method):
    return method if method in COLORS else "Other"

@lru_cache(None)
def font(n,bold=False):
    name="DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(name,n)

def make_timeline(counts):
    return dict(cumulative(counts))

def year_sequence(t):
    # Fixed story beats: actual year-end counts, no interpolated synthetic data.
    if t < 3.0: return 1992
    if t < 7.0: return min(2008,1993+int((t-3)/4*16))
    if t < 10.0: return min(2013,2009+int((t-7)/3*5))
    if t < 14.0: return min(2016,2014+int((t-10)/4*3))
    if t < 19.0: return min(2026,2017+int((t-14)/5*10))
    return 2026

def overlay_label(year,t):
    if t < 3: return "The first two in this catalog."
    if year <= 2008: return "Wobbling stars revealed hidden planets."
    if year <= 2013: return "Watch the green dots multiply."
    if year <= 2016: return "Transit discoveries surge."
    if t < 19: return "More observing methods join the search."
    return "A catalog of discoveries, not all planets."

def group_by_category(counts):
    grouped={k:0 for k in COLORS}
    for m,v in counts.items():grouped[category(m)]+=v
    return grouped

def build_frames_data(counts):
    timeline=make_timeline(counts)
    points=[]
    slices={}
    for year in sorted(timeline):
        for method in sorted(m for y,m in counts if y==year):
            points.extend([category(method)] * counts[(year,method)])
        slices[year]=len(points)
    return timeline,points,slices

def create_frame(t, timeline,points,slices, mascot=None):
    year=year_sequence(t)
    counts=timeline[year]
    total=slices[year]
    groups=group_by_category(counts)
    assert sum(groups.values()) == total
    im=Image.new("RGB",(W,H),BG)
    d=ImageDraw.Draw(im)
    d.text((70,93),"DATA IN MOTION",font=font(30,True),fill="#91cbbb")
    d.text((70,147),"How we found",font=font(68,True),fill=INK)
    d.text((70,222),"other worlds",font=font(68,True),fill=INK)
    d.text((74,340),str(year),font=font(60,True),fill="#b3c4dd")
    d.text((880,310),f"{total:,}",font=font(91,True),fill=INK,anchor="ra")
    d.text((880,400),"catalog planets discovered by year-end",font=font(28),fill=MUTED,anchor="ra")
    # Static frame of reference with a data-only grid, not a sky map.
    d.rounded_rectangle((69,448,902,1245),radius=24,fill="#111e34",outline="#273950",width=2)
    if t < 3.0:
        # Transition two actual data marks from a close-up to their fixed grid slots.
        u=max(0,min(1,(t-1.9)/1.1))
        u=u*u*(3-2*u)
        for i in range(2):
            x=(300+i*355)*(1-u)+(92+i*9.8)*u
            y=810*(1-u)+476*u
            r=61*(1-u)+3.5*u
            d.ellipse((x-r,y-r,x+r,y+r),fill=COLORS["Other"])
        if t<2.1:
            d.text((485,929),"2 confirmed planets • 1992",font=font(39,True),fill=INK,anchor="mm")
            d.text((485,981),"Pulsar timing",font=font(32),fill=MUTED,anchor="mm")
        else:
            d.text((485,1020),"One dot = one planet",font=font(34,True),fill=MUTED,anchor="mm")
    else:
        cols=80; pitchx=9.8; pitchy=8.9; r=3.5
        for i,method in enumerate(points[:total]):
            x=92+(i%cols)*pitchx
            y=476+(i//cols)*pitchy
            d.ellipse((x-r,y-r,x+r,y+r),fill=COLORS[method])
        if total<500:
            d.text((485,1020),"One dot = one planet",font=font(34,True),fill=MUTED,anchor="mm")
        d.text((95,1210),"One dot = one cataloged planet. Not a sky map.",font=font(25),fill=MUTED)
    d.text((74,1281),overlay_label(year,t),font=font(32,True),fill=INK)
    # Five mutually exclusive groups; show exact current cumulative counts.
    for i,(label,value) in enumerate(groups.items()):
        y=1332+i*47
        d.ellipse((76,y+6,97,y+27),fill=COLORS[label])
        d.text((113,y),DISPLAY[label],font=font(30),fill=INK)
        d.text((880,y),f"{value:,}",font=font(30,True),fill=COLORS[label],anchor="ra")
    # At the end the data itself supplies the payoff, not a speculative claim.
    if t>=19:
        d.text((74,1586),f"{groups['Transit']/total:.0%} found via brightness dips (transits)",font=font(26,True),fill=COLORS["Transit"])
    else:
        d.text((74,1586),"Colors show the first discovery method.",font=font(25),fill=MUTED)
    d.text((74,1630),"NASA Exoplanet Archive • retrieved Jan 2, 2027 UTC",font=font(23),fill=MUTED)
    d.text((74,1660),"Current catalog by discovery year; subject to revision.",font=font(22),fill=MUTED)
    # Brand mascot is optional and sits in heading space, never obscures the plot.
    if mascot:
        expr="normal" if t<5 else ("reluctant" if t<9 else "happy")
        kind="wave" if t<2.45 else ("observe" if t<10 else "cheer" if t>=19 else "point")
        mascot(im,736,90,158,kind,int(t*4)%4,-1,expr)
    return im

def render(counts, output, mascot=None, stills=False):
    timeline,points,slices=build_frames_data(counts)
    assert len(points)==sum(counts.values())
    assert slices[2026]==6488
    if stills:
        for t in (0,4,7,12,18,22):
            create_frame(t,timeline,points,slices,mascot).save(Path(output).parent/f"preview-{t:02}.png")
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-video_size",f"{W}x{H}","-framerate",str(FPS),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-crf","19","-movflags","+faststart",str(output)]
    process=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        # Hold frames in pairs for tactile 12fps character motion; the video is 24fps.
        for i in range(DURATION*FPS//2):
            data=create_frame(i*2/FPS,timeline,points,slices,mascot).tobytes()
            process.stdin.write(data);process.stdin.write(data)
    finally:
        process.stdin.close()
    if process.wait(): raise RuntimeError("ffmpeg did not complete")
    print(f"Rendered {DURATION*FPS} frames, {len(points)} exact data points")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",default="discoveries_by_year_method.csv")
    p.add_argument("--output",default="data-in-motion-exoplanets.mp4")
    p.add_argument("--stills",action="store_true")
    args=p.parse_args()
    render(read_groups(args.csv),args.output,stills=args.stills)

if __name__=="__main__":main()
