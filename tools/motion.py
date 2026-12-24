"""Render original, abstract field studies for the ten review examples."""
import os
from pathlib import Path
import subprocess

import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont
from case_data import extract
from report_template import summarize


def geometry(index):
    u, v = np.meshgrid(np.arange(100) * np.pi / 50, np.arange(24) * np.pi / 12)
    c, s = np.cos, np.sin
    if index == 0:
        r = 1 + .15 * c(5*u) * s(3*v)
        xyz = r*c(u)*s(v), r*s(u)*s(v), r*c(v)
    elif index == 1:
        r = .44 + .6 * (1+c(v))/2
        xyz = r*c(u), r*s(u), 1.15*c(v)
    elif index == 2:
        x, y = np.meshgrid(np.linspace(-1, 1, 50), np.linspace(-1, 1, 48))
        xyz = x, y, .22*c(10*x)*s(10*y)
    elif index == 3:
        r = .83 + .25*c(v)
        xyz = r*c(u), r*s(u), .35*s(3*u)+.25*s(v)
    elif index == 4:
        r = .7+.34*c(v)
        xyz = r*c(2*u), r*s(2*u), .51*s(3*u)+.25*s(v)
    elif index == 5:
        a = u*2+np.pi*(v>=np.pi)
        xyz = .66*c(a)+.1*c(2*v), .66*s(a)+.1*s(2*v), (u-np.pi)*.34
    elif index == 6:
        r = .62+.43*c(5*u+v)
        xyz = r*c(u), r*s(u), .49*s(v)
    elif index == 7:
        xyz = c(u)*(.72+.26*c(v)), s(u)*(.72+.26*c(v)), .47*c(2*u)+.23*s(v)
    elif index == 8:
        xyz = (u-np.pi)*.36, .76*c(v), .55*s(u*1.5+v)+.22*c(3*v)
    else:
        xyz = .75*s(v)*c(u)+.28*c(2*v), .78*s(v)*s(u), 1.12*c(v)
    return np.array(xyz).reshape(3, -1)


def render(item, index, dest):
    dest.mkdir(exist_ok=True)
    accent = np.array(ImageColor.getrgb(item['accent']))
    y, x = np.ogrid[:720, :1280]
    glow = np.exp(-((x-938)**2+(y-333)**2)/114000)
    base = Image.fromarray((np.array([7,18,32])+glow[...,None]*accent*.23).astype('uint8'))
    d = ImageDraw.Draw(base)
    fonts = Path(os.getenv('WINDIR', 'C:\\Windows')) / 'Fonts'
    def text(x, y, value, size, color='#f2f7fc', face='arial'):
        font = ImageFont.truetype(str(fonts / (face+'.ttf')), size)
        d.text((x,y),value,font=font,fill=color)
    for r in (236,282):
        d.ellipse((935-r,348-r,935+r,348+r),outline='#365061',width=1)
    data=extract(item)
    result=summarize(data)
    amount=f"{data['value']:,}"
    total=f"{data['total']:,}"
    metric=f"{result['percent']:g}%" if "percent" in result else "Below limit"
    text(62,46,f"N V    /    {data['domain'].upper()}                                     {index+1:02}  /  10",21,item['accent'],'arialbd')
    d.line((62,620,1218,620),fill='#415768')
    text(62,648,'Naresh Vallakati    /    Project notes',21,'#cbdae4')
    text(775,648,'Illustrative 3D art    /    Synthetic project',21,'#cbdae4')
    def paragraph(value, y0, size, face='arial', color='#d7e6ef'):
        lines=['']
        font=ImageFont.truetype(str(fonts / (face+'.ttf')),size)
        for word in value.split():
            line=(lines[-1]+' '+word).strip()
            if d.textlength(line,font=font)>595:
                lines.append(word)
            else:
                lines[-1]=line
        for line in lines:
            text(62,y0,line,size,color,face)
            y0+=int(size*1.29)
        if y0>611:
            raise ValueError((data['project'],value,y0))
    slides=[]
    for n,heading in enumerate(['QUESTION','CALCULATION','INTERPRETATION']):
        slide=base.copy()
        d=ImageDraw.Draw(slide)
        text(62,128,f'0{n+1}   /   {heading}',23,item['accent'],'arialbd')
        if n==0:
            paragraph(data['title'],193,53,'georgia','#ffffff')
            paragraph(data['method'],420,29)
        elif n==1:
            text(59,173,metric,78,item['accent'],'georgia')
            for row,(label,value) in enumerate([(data['baseline'],total),(data['observed'],amount)]):
                text(62,314+row*102,label,27)
                text(446,314+row*102,value,28,'#ffffff','arialbd')
            paragraph('Share of total' if 'percent' in result else 'Numerical tolerance check',538,23)
        else:
            paragraph(data['interpretation'],186,32,'georgia','#ffffff')
            paragraph(data['limitation'],462,25,color=item['accent'])
        slides.append(np.asarray(slide))
    points=geometry(index)
    c,s=np.cos,np.sin
    encoder=imageio_ffmpeg.get_ffmpeg_exe()
    path=dest/'showcase.mp4'
    cmd=[encoder,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-an','-vcodec','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for k in range(360):
            t=2*np.pi*k/360
            a=.73+.32*s(t)
            X,Y,Z=points
            x,y=X*c(t)-Y*s(t),X*s(t)+Y*c(t)
            v,z=y*c(a)-Z*s(a),y*s(a)+Z*c(a)
            scale=188/(1-z*.14)
            u,w=(934+x*scale).astype(int),(340+v*scale).astype(int)
            stage=k//120
            step=k%120
            alpha=min(1,step/14)
            image=slides[stage].copy() if alpha==1 or stage==0 else cv2.addWeighted(slides[stage-1],1-alpha,slides[stage],alpha,0)
            for bar in range(3):
                start=62+bar*390
                cv2.line(image,(start,594),(start+371,594),(49,70,86),4)
                progress=max(0,min(1,(k-bar*120)/119))
                cv2.line(image,(start,594),(start+int(371*progress),594),accent.tolist(),4)
            if stage==1:
                for row,fraction in enumerate((1,result.get('percent',100)/100)):
                    if 'percent' not in result:
                        continue
                    yy=369+102*row
                    cv2.line(image,(62,yy),(621,yy),(37,66,82),12)
                    cv2.line(image,(62,yy),(62+round(559*fraction*min(1,step/36)),yy),accent.tolist(),12)
            light=np.clip(.49+.46*z-.14*x,.13,1)
            rgb=(light[:,None]*accent+(light**6)[:,None]*(255-accent)).astype(int).tolist()
            coords=np.column_stack((u,w)).tolist()
            for j in np.argsort(z):
                cv2.circle(image,coords[j],2+int(light[j]*2),rgb[j],-1,cv2.LINE_AA)
            if k==175:
                Image.fromarray(image).save(dest/'showcase-poster.png')
            proc.stdin.write(image.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('Video encoding failed')
    subprocess.run([encoder,'-loglevel','error','-y','-i',str(path),'-filter_complex',
                    'fps=6,scale=768:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer',
                    '-loop','0',str(dest/'review.gif')],check=True)


if __name__ == '__main__':
    import json
    import shutil
    import sys
    site=Path(__file__).resolve().parents[1]
    for i, item in enumerate(json.loads((site/'tools/showcase_catalog.json').read_text())):
        if len(sys.argv)>1 and item['slug'] not in sys.argv[1:]:
            continue
        dest=site.parent/item['slug']/'media'
        render(item,i,dest)
        for name,ext in [('showcase-poster.png','.png'),('showcase.mp4','.mp4')]:
            shutil.copyfile(dest/name,site/'assets/showcase'/(item['slug']+ext))
        if i==1:
            shutil.copyfile(dest/'review.gif',site/'assets/clinical-review.gif')
        print(item['slug'], flush=True)
