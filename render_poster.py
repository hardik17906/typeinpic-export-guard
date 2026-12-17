"""Runnable fixture exporter; validates the complete headline before saving a PNG."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw
from preflight import font

BACKGROUND = Path(__file__).with_name("poster-background.png")
REGION = (40, 268, 1160, 465)
X = 80
MIN_SIZE = 48

def box(text, size, x, y):
    l,t,r,b = font(size).getbbox(text, anchor="ls")
    return x+l,y+t,x+r,y+b

def overflow(lines):
    left, top, right, bottom = REGION
    return max([0]+[max(left-l,top-t,r-right,b-bottom)
                     for text,size,x,y in lines for l,t,r,b in [box(text,size,x,y)]])

def single(text, size):
    return [(text, size, X, 386)]

def wrapped(a, b, size):
    import math
    gap = math.ceil(size*1.17)
    y = 352-math.ceil((gap-62)/2)
    return [(a,size,X,y),(b,size,X,y+gap)]

def layout(text, size=94, repair="none"):
    text = " ".join(text.split())
    if not text:
        raise ValueError("Headline cannot be empty")
    if not MIN_SIZE <= size <= 120:
        raise ValueError("Font size must be between 48 and 120")
    direct = single(text,size)
    if overflow(direct)==0 or repair=="none":
        return direct
    if repair=="fit":
        for s in range(size,MIN_SIZE-1,-1):
            lines=single(text,s)
            if overflow(lines)==0:return lines
    elif repair=="wrap":
        words=text.split()
        for s in range(size,MIN_SIZE-1,-1):
            options=[]
            for i in range(1,len(words)):
                lines=wrapped(" ".join(words[:i])," ".join(words[i:]),s)
                if overflow(lines)==0:
                    widths=[r-l for text,size,x,y in lines for l,t,r,b in [box(text,size,x,y)]]
                    options.append((abs(widths[0]-widths[1]),lines))
            if options:return min(options,key=lambda x:x[0])[1]
    return direct

def export(text, output, size=94, repair="none"):
    lines=layout(text,size,repair)
    excess=overflow(lines)
    if excess:
        raise ValueError(f"Export blocked: {excess}px overflow. Choose fit, wrap or shorter copy.")
    im=Image.open(BACKGROUND).convert("RGB")
    draw=ImageDraw.Draw(im)
    for text,size,x,y in lines:
        draw.text((x,y),text,font=font(size),anchor="ls",fill="#F2B766")
    im.save(output,format="PNG")
    return lines

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text",default="SAVE 35% ON ALL WINTER COLLECTION ITEMS TODAY")
    parser.add_argument("--size",type=int,default=94)
    parser.add_argument("--repair",choices=["none","fit","wrap"],default="none")
    parser.add_argument("--output",type=Path,default=Path("validated-poster.png"))
    args=parser.parse_args()
    try:
        lines=export(args.text,args.output,args.size,args.repair)
    except ValueError as e:
        parser.exit(2,f"{e}\n")
    print(f"PASS: created {args.output}, {len(lines)} line(s) at {lines[0][1]} px")

if __name__=="__main__":
    main()
