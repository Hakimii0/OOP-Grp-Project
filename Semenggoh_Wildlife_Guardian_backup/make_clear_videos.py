"""Rebuild ORIGINAL illustrated teaching videos with clear, non-clipping speech.
Offline only: uses espeak, ffmpeg and original project illustration/screenshots.
The clips are classroom demos, not actual Semenggoh forest-route footage or payment gateways.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import tempfile, wave, subprocess, math, textwrap, json
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'static'/'assets'; BG=ASSETS/'jungle_3d_illustration.png'
PHOTO=ROOT/'docs'/'tickets_desktop_layout_preview.png'
W,H=1280,720; FPS=18
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
REG='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_LG=ImageFont.truetype(BOLD,53)
FONT_MD=ImageFont.truetype(BOLD,28)
FONT_SM=ImageFont.truetype(REG,25)
FONT_TINY=ImageFont.truetype(BOLD,18)
FONT_CAP=ImageFont.truetype(REG,18)
TOUR=[
 ('ARRIVE & PREPARE','Welcome to the forest','Welcome to Semenggoh. Begin at the entrance, check your ticket, and read the visitor notices.', 'Tickets ready / Watch for official signs'),
 ('FOLLOW THE RANGERS','Respect the visitor paths','Follow signposted visitor paths and listen to ranger instructions. Never approach an orangutan for a photograph.', 'Follow signs / Keep a safe distance'),
 ('MEET THE FOREST','Semi-wild, not performers','Orangutans are semi wild. They explore the forest freely, and sightings cannot be guaranteed.', 'Wildlife decides when to appear'),
 ('OBSERVE RESPONSIBLY','Feeding observation','If an orangutan visits a feeding platform, stay quiet and watch from the permitted area. Never feed wildlife.', 'Observe quietly / Never offer food'),
 ('PHOTOGRAPH WITH CARE','Wildlife comes first','Photograph from a safe distance. Give mothers and youngsters extra space, and respect photography restrictions.', 'No blocking paths / Respect wildlife'),
 ('LEARN AND PROTECT','Your journey continues','Finish your journey with the digital handbook. Learn about forest foods, nests, families, and habitat protection.', 'Explore the handbook / Protect habitats')]
PAY=[
 ('CHOOSE YOUR TICKET','Set up your visit','Choose your visit date, session, ticket categories and quantities. An email address is optional in this classroom demo.', 'Visit date  /  session  /  visitors'),
 ('REVIEW & SELECT','Choose how to pay','Review your simulated total. Choose either online demo payment or pay at the visitor counter.', 'ONLINE DEMO   OR   COUNTER'),
 ('CONFIRM PAYMENT','When payment is recorded','Online demo payment confirms immediately. Counter reservations remain pending until an authorised staff member records payment.', 'No real money is collected'),
 ('SAVE YOUR QR','A ticket for each visitor','After confirmation, save each unique QR ticket to your phone. The code opens your booking details page.', 'Screenshot or save QR to phone'),
 ('ARRIVE & VERIFY','One ticket, one entry','At entry, staff verify the ticket, visit date and payment. Each ticket can be redeemed only once.', 'Staff only  /  secure validation')]

def fit_crop(im,w=W,h=H):
    rate=max(w/im.width,h/im.height);img=im.resize((math.ceil(im.width*rate),math.ceil(im.height*rate)),Image.Resampling.LANCZOS)
    x=(img.width-w)//2;y=(img.height-h)//2
    return img.crop((x,y,x+w,y+h))

def multiline(d,text,font,maxwidth):
    words=text.split();lines=[];line=''
    for word in words:
        attempt=(line+' '+word).strip()
        if line and d.textbbox((0,0),attempt,font=font)[2]>maxwidth:
            lines.append(line);line=word
        else:line=attempt
    if line:lines.append(line)
    return lines

def draw_frame(data,index,count,kind):
    chapter,title,script,tag=data
    # Start with the project's ORIGINAL illustrated rainforest; make different focal and surface compositions.
    base=fit_crop(Image.open(BG).convert('RGB'))
    base=ImageEnhance.Color(base).enhance(.83 if kind=='tour' else .68)
    dark=Image.new('RGBA',(W,H),(0,0,0,0));dd=ImageDraw.Draw(dark)
    dd.rectangle((0,0,W,H),fill=(6,29,30,76))
    base=Image.alpha_composite(base.convert('RGBA'),dark)
    d=ImageDraw.Draw(base)
    if kind=='tour':
        x,y=38,66;cw=794;fill=(3,43,39,238);accent='#FFD18C';subtitle='SEMENGGOH / VISITOR LEARNING FILM'
    else:
        x,y=38,66;cw=830;fill=(19,34,48,243);accent='#8EE9DA';subtitle='SEMENGGOH / BOOKING WALKTHROUGH'
    d.rounded_rectangle((x,y,x+cw,H-60),radius=35,fill=fill,outline=(217,231,210,100),width=2)
    d.rounded_rectangle((x+30,y+28,x+400,y+70),radius=20,fill=(252,230,187,250) if kind=='tour' else (141,244,221,240))
    d.text((x+48,y+40), 'EDUCATIONAL DEMO · SOUND ON', font=ImageFont.truetype(BOLD,16),fill=(14,55,52))
    d.text((x+32,y+108),f'{index+1:02d} / {count:02d}   {chapter}',font=FONT_TINY,fill=accent)
    yhead=y+166
    for ln in multiline(d,title,FONT_LG,cw-65):
        d.text((x+30,yhead),ln,font=FONT_LG,fill='#FFFAEF');yhead+=69
    ytext=max(y+265,yhead+25)
    for ln in multiline(d,script,FONT_SM,cw-67):
        d.text((x+32,ytext),ln,font=FONT_SM,fill='#E6F2EE');ytext+=40
    # clear foot band and numbered progress markers
    footer=H-159
    d.rounded_rectangle((x+29,footer,x+cw-29,footer+64),radius=17,fill=(24,87,77,255),outline=(255,255,255,85),width=1)
    footer_f=ImageFont.truetype(BOLD,19)
    for j,line in enumerate(multiline(d,tag,footer_f,cw-99)):
        d.text((x+48,footer+20+j*23),line,font=footer_f,fill=accent)
    for k in range(count):
        sx=x+31+k*min(103,(cw-65)//count)
        d.rounded_rectangle((sx,H-86,sx+86,H-76),radius=5,fill='#F9BE69' if k<=index else '#557972')
    # right-side paper/map with simple original icon graphic and cue (not an inaccurate real Semenggoh route)
    xp=895
    d.rounded_rectangle((xp,225,1230,580),radius=29,fill=(255,249,227,239),outline=(255,255,255,175),width=3)
    d.ellipse((974,253,1155,433),fill=(249,187,94,255) if kind=='tour' else (139,228,208,255),outline=(10,58,58,190),width=4)
    num_font=ImageFont.truetype(BOLD,87)
    number=f'{index+1:02d}'
    bb=d.textbbox((0,0),number,font=num_font)
    d.text((1064-(bb[2]-bb[0])/2,295),number,font=num_font,fill='#173E3D')
    label='FOREST STOP' if kind=='tour' else 'BOOKING STEP'
    bb=d.textbbox((0,0),label,font=FONT_TINY)
    d.text((1065-(bb[2]-bb[0])/2,461),label,font=FONT_TINY,fill='#34544C')
    d.rounded_rectangle((946,516,1180,540),radius=9,fill=(64,121,102,190))
    d.text((964,517),'NOT AN OFFICIAL SERVICE',font=ImageFont.truetype(BOLD,12),fill='#FFFFFF')
    # bottom info and explicit illustration disclosure
    d.rounded_rectangle((890,616,1253,673),radius=13,fill=(4,31,29,216))
    d.text((909,631),'ILLUSTRATED GUIDE  ·  NOT ACTUAL ROUTE' if kind=='tour' else 'DEMO PAYMENT  ·  NO REAL CHARGE',font=ImageFont.truetype(BOLD,13),fill='#FFE6B5')
    return base.convert('RGB')

def generate(stem,steps,kind):
    with tempfile.TemporaryDirectory(prefix='swg_clean_video_') as tmp:
        temp=Path(tmp)
        segments=[];lengths=[]
        for i,item in enumerate(steps):
            frame=temp/f'{kind}_{i}.png'; draw_frame(item,i,len(steps),kind).save(frame)
            raw=temp/f'{kind}_{i}.wav'
            # Lower amplitude avoids the hard clipping in the old -a 150 voice recording.
            subprocess.run(['espeak','-v','en-us','-s','136','-p','46','-a','75','-w',str(raw),item[2]],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            with wave.open(str(raw),'rb') as f:duration=f.getnframes()/f.getframerate()
            runtime=max(7.0,duration+1.85);lengths.append(runtime)
            seg=temp/f'segment_{i:02d}.mp4';segments.append(seg)
            # Animate the scene with a gentle Ken Burns zoom; normalize speech to safe peaks.
            vf=f'zoompan=z=\'min(zoom+0.00028,1.065)\':x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':d={int(runtime*FPS)}:s={W}x{H}:fps={FPS},format=yuv420p'
            af=(f'adelay=520|520,highpass=f=110,lowpass=f=6500,'
                'acompressor=threshold=-19dB:ratio=2.0:attack=10:release=180:makeup=1.25,'
                'alimiter=limit=0.88,aresample=48000,'
                f'apad=pad_dur=2,atrim=duration={runtime:.3f},afade=t=in:st=0:d=0.18')
            args=['ffmpeg','-hide_banner','-loglevel','error','-y','-loop','1','-framerate',str(FPS),'-i',str(frame),'-i',str(raw),
                  '-filter_complex',f'[0:v]{vf}[v];[1:a]{af}[a]','-map','[v]','-map','[a]','-t',f'{runtime:.3f}',
                  '-c:v','libx264','-preset','veryfast','-crf','28','-pix_fmt','yuv420p',
                  '-c:a','aac','-b:a','144k','-ar','48000','-ac','2','-movflags','+faststart',str(seg)]
            subprocess.run(args,check=True,timeout=140)
        playlist=temp/'segments.txt';playlist.write_text(''.join(f"file '{path.as_posix()}'\n" for path in segments))
        output=ASSETS/stem
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(playlist),'-c','copy','-movflags','+faststart',str(output)],check=True,timeout=60)
        print(output.name,'seconds',round(sum(lengths),1),'size_mb',round(output.stat().st_size/1e6,2))
        return str(output)

if __name__=='__main__':
    generate('narrated_visitor_tour.mp4',TOUR,'tour')
    generate('payment_tutorial.mp4',PAY,'payment')
