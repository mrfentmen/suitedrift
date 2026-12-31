"""Render 30 seconds of silent, captioned product animation from the verified demo."""
from pathlib import Path
import math, os, subprocess, sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
site = root / "site"
site.mkdir(exist_ok=True)
fps = 24
ink, cyan, violet, muted, amber = "#f4f7ff", "#63ede0", "#a99aff", "#acb8da", "#ffc47a"
background = Image.new("RGB", (320,180))
for y in range(180):
    for x in range(320):
        a = math.exp(-((x-260)**2+(y-35)**2)/6200)
        b = math.exp(-((x-10)**2+(y-180)**2)/5500)
        background.putpixel((x,y),(int(8+34*a), int(12+22*a+26*b), int(29+72*a+32*b)))
background = background.resize((1280,720),Image.Resampling.BICUBIC)

@lru_cache(None)
def font(size, typ):
    choices = (["segoeuib.ttf","consola.ttf","segoeui.ttf"] if os.name=="nt" else
               ["DejaVuSans-Bold.ttf","DejaVuSansMono.ttf","DejaVuSans.ttf"])
    return ImageFont.truetype(choices[typ],size)

scenes = [
    ("A passing test.", "A teammate hands you the code.", "TEST RUN",
     [("$ suitedrift run --suite unit python -B -m unittest", ink), ("Ran 1 test", muted), ("OK",cyan)]),
    ("One more edit.", "The old result is still in the terminal.", "score.py",
     [("  # Update the score", muted), ("- points = 2", "#ff9fbd"), ("+ points = 3", cyan)]),
    ("Does it still pass?", "SuiteDrift compares the files with the last successful run.", "CHECK",
     [("$ suitedrift check --suite unit", ink), ('STALE  ["score.py"]',amber), ("The result predates this edit.",muted)]),
    ("Where do you start?", "Follow the import from the test to the changed file.", "SUGGEST",
     [("$ suitedrift suggest --suite unit",ink), ("Suggested tests to run first",muted), ("test_score.py  ->  score.py",cyan)]),
    ("The rerun caught it.", "The test still expects 2. The code now returns 3.", "RERUN",
     [("$ suitedrift run --suite unit python -B -m unittest",ink), ("AssertionError: 3 != 2",amber), ("FAILED (failures=1)", "#ff9fbd")]),
    ("SuiteDrift", "Know when a passing result goes stale.", "PRIVATE BETA",
     [("Python   /   JavaScript   /   TypeScript",cyan), ("CLI      /   MCP          /   GitHub Actions",muted), ("Try the offline handoff exercise.",ink)])
]

def frame(n):
    t=n/fps
    i=int(t//5)
    u=t%5
    img=background.copy()
    d=ImageDraw.Draw(img)
    def text(x,y,s,size,color=ink,typ=0):
        f=font(size,typ)
        assert x+d.textlength(s,font=f)<1275,s
        d.text((x,y),s,font=f,fill=color,anchor="lt")
    d.line([(86,62),(116,62)],violet,4)
    d.line([(86,62),(92,62),(96,60),(104,44),(108,41),(116,41)],cyan,4)
    for x,y,color in ((86,62,ink),(116,62,violet),(116,41,cyan)):
        d.ellipse((x-5,y-5,x+5,y+5),color)
    text(137,40,"Suite",26)
    text(137+d.textlength("Suite",font=font(26,0)),40,"Drift",26,cyan)
    text(1018,44,"HANDOFF   /   0"+str(i+1),18,violet,1)
    title,sub,label,lines=scenes[i]
    off=int(28*(1-min(1,u/.48))**3)
    text(80,143+off,title,66,cyan if i==5 else ink)
    text(84,238+off,sub,27,muted,2)
    y=320+off
    d.rounded_rectangle((80,y,1200,y+276),22,fill="#0b1124",outline="#3e4b71",width=2)
    for k,c in enumerate((violet,cyan,"#536084")):
        d.ellipse((115+22*k,y+28,125+22*k,y+38),c)
    text(202,y+25,label,18,muted,1)
    d.line((81,y+64,1199,y+64),"#283453",2)
    for j,(s,c) in enumerate(lines):
        progress=max(0,min(1,(u-[.45,1.75,2.5][j])/(1.1 if j==0 else .48)))
        if progress:
            text(118,y+96+j*53,s[:max(1,int(len(s)*progress))],28,c,1)
    for k in range(6):
        x=80+188*k
        d.rounded_rectangle((x,655,x+176,660),2,"#303957")
        if k<=i:
            d.rounded_rectangle((x,655,x+int(176*(1 if k<i else u/5)),660),2,cyan)
    return img

if __name__ == "__main__":
    # The installed CLI pilot smoke test independently verifies this scenario.
    frame(345).save(site/"poster.png")
    if "--proof" in sys.argv:
        sheet=Image.new("RGB",(800,675))
        for i in range(6):
            sheet.paste(frame(95+i*120).resize((400,225)),(400*(i%2),225*(i//2)))
        sheet.save(root.parent/"proof.png")
    else:
        from imageio_ffmpeg import get_ffmpeg_exe
        with subprocess.Popen([get_ffmpeg_exe(),"-loglevel","error","-y","-f","rawvideo",
             "-pix_fmt","rgb24","-s","1280x720","-r",str(fps),"-i","-","-an","-c:v","libx264",
             "-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",
             str(site/"demo.mp4")],stdin=subprocess.PIPE) as proc:
            for n in range(30*fps):
                proc.stdin.write(frame(n).tobytes())
            proc.stdin.close()
            assert proc.wait()==0
        from imageio_ffmpeg import count_frames_and_secs
        total, duration=count_frames_and_secs(str(site/"demo.mp4"))
        assert total==720 and abs(duration-30)<.05,(total,duration)
        print("Video verified",total,duration)
