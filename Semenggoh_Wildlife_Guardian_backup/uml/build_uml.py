"""A1 UML drawings based on actual Semenggoh_Wildlife_Guardian Python source."""
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A1, landscape
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from pathlib import Path
from pypdf import PdfReader, PdfWriter
import math
BASE=Path(__file__).resolve().parent
W,H=landscape(A1)
BG='#FAFDF9'; INK='#1C4038'; BLUE='#DDEBFC'; GREEN='#D8F3DF'; GOLD='#FFE5AA'; PINK='#FBE2DC'; MUTED='#58746B'

def fill(c,hex):c.setFillColor(HexColor(hex))
def stroke(c,hex):c.setStrokeColor(HexColor(hex))
def title(c,heading,sub,page):
 fill(c,BG);c.rect(0,0,W,H,fill=1,stroke=0)
 fill(c,'#EAF4E4');c.rect(0,H-130,W,130,fill=1,stroke=0)
 fill(c,INK);c.setFont('Helvetica-Bold',31);c.drawCentredString(W/2,H-65,heading)
 c.setFont('Helvetica',15);c.drawCentredString(W/2,H-92,sub)
 fill(c,'#EEF4EB');c.roundRect(50,34,W-100,47,12,fill=1,stroke=0)
 fill(c,MUTED);c.setFont('Helvetica',13);c.drawString(75,54,'UML: hollow triangle = inheritance  |  filled diamond = composition  |  dashed arrow = dependency  |  solid line = association')
 c.drawRightString(W-70,54,f'Page {page}  |  A1 Landscape  |  Independent teaching demo')

def text(c,x,y,s,size=16,bold=False,color=INK):
 fill(c,color);c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.drawString(x,y,str(s))

def classbox(c,x,y,w,name,attrs,methods,color=BLUE,cap=''):
 size=17;row=28;top=52+(26 if cap else 0);total=top+max(26,len(attrs)*row)+max(28,len(methods)*row)+10
 fill(c,'#FFFFFF');stroke(c,'#748F8A');c.setLineWidth(1.6);c.roundRect(x,y-total,w,total,8,fill=1,stroke=1)
 fill(c,color);c.roundRect(x,y-top,w,top,8,fill=1,stroke=0);c.rect(x,y-top,w,10,fill=1,stroke=0)
 text(c,x+12,y-35,name,22,True)
 if cap:text(c,x+12,y-58,cap,13,color='#426756')
 line=y-top
 stroke(c,'#748F8A');c.line(x,line,x+w,line)
 if attrs:
  for i,a in enumerate(attrs):text(c,x+14,line-23-i*row,a,size)
 line-=max(26,len(attrs)*row)
 c.line(x,line,x+w,line)
 if methods:
  for i,m in enumerate(methods):text(c,x+14,line-23-i*row,m,size)
 return dict(x=x,y=y,bot=y-total,w=w,h=total,center=x+w/2,left=x,right=x+w)

def arr(c,points,kind='dependency',label=None):
 # dots and triangles terminate at class border; labels on clear path
 color='#405D55';stroke(c,color);c.setLineWidth(2.4 if kind=='inheritance' else 2)
 if kind=='dependency':c.setDash(8,6)
 else:c.setDash()
 path=c.beginPath();path.moveTo(*points[0])
 for p in points[1:]:path.lineTo(*p)
 c.drawPath(path)
 c.setDash()
 (x0,y0),(x1,y1)=points[-2:]
 angle=math.atan2(y1-y0,x1-x0)
 if kind=='inheritance':
  length=21;half=12;coords=[(x1,y1),(x1-length*math.cos(angle)+half*math.sin(angle),y1-length*math.sin(angle)-half*math.cos(angle)),(x1-length*math.cos(angle)-half*math.sin(angle),y1-length*math.sin(angle)+half*math.cos(angle))]
  path=c.beginPath();path.moveTo(*coords[0]);path.lineTo(*coords[1]);path.lineTo(*coords[2]);path.close();fill(c,BG);c.drawPath(path,fill=1,stroke=1)
 elif kind=='composition':
  # diamond on arrow tail, first point
  a,b=points[0];(c1,d1)=points[1];th=math.atan2(d1-b,c1-a);L=16;half=10
  coords=[(a,b),(a+L*math.cos(th)+half*math.sin(th),b+L*math.sin(th)-half*math.cos(th)),(a+L*2*math.cos(th),b+L*2*math.sin(th)),(a+L*math.cos(th)-half*math.sin(th),b+L*math.sin(th)+half*math.cos(th))]
  path=c.beginPath();path.moveTo(*coords[0]);[path.lineTo(*q) for q in coords[1:]];path.close();fill(c,color);c.drawPath(path,fill=1,stroke=0)
 else:
  length=14;half=7;path=c.beginPath();path.moveTo(x1,y1);path.lineTo(x1-length*math.cos(angle)+half*math.sin(angle),y1-length*math.sin(angle)-half*math.cos(angle));path.moveTo(x1,y1);path.lineTo(x1-length*math.cos(angle)-half*math.sin(angle),y1-length*math.sin(angle)+half*math.cos(angle));c.drawPath(path)
 if label:
  xm,ym=points[len(points)//2];fill(c,'#FFFDF7');c.roundRect(xm-7,ym-8,len(label)*7+14,21,4,fill=1,stroke=0);text(c,xm,ym-1,label,12,True)

def page_class(c):
 title(c,'SEMENGGOH WILDLIFE GUARDIAN | CLASS UML','Real Python classes, true connections and clearly labelled SQLite records',1)
 text(c,75,H-170,'APPLICATION • BOOKINGS • WILDLIFE DOMAIN',18,True)
 h=classbox(c,72,H-225,410,'Handler',['+ server_version: str'],['+ do_GET()','+ do_POST()','+ auth()','+ payload()'],BLUE,'Web API / route controller')
 r=classbox(c,595,H-225,415,'Repository',['+ path: Path'],['+ conn()','+ make_booking()','+ redeem()','+ confirm_counter()','+ dashboard()'],GREEN,'SQLite persistence')
 p=classbox(c,1120,H-225,415,'SessionPolicy',['+ TIMES: dict {class}'],['+ check_day(value) {static}','+ validate_session() {class}'],GOLD,'Session validation')
 t=classbox(c,1645,H-225,620,'TicketType',['+ code: str','+ label: str','+ price_sen: int'],['+ total(quantity)'],BLUE,'Dataclass / admission pricing')
 # true code references above top boxes, avoid crossings
 arr(c,[(h['right'],H-277),(r['left'],H-277)],'dependency')
 arr(c,[(h['right'],H-340),(h['right']+55,H-340),(h['right']+55,H-190),(p['left']+80,H-190),(p['left']+80,p['y'])],'dependency')
 # SessionPolicy and TicketType are independently used by Handler; no direct arrow between them.
 text(c,75,H-680,'PAYMENT INTERFACE',18,True)
 pay=classbox(c,75,H-750,625,'<<abstract>> PaymentMethod',[],['+ label() {abstract}','+ confirm(amount_sen) {abstract}'],BLUE)
 online=classbox(c,75,H-1090,635,'DemoOnlinePayment',[],['+ label()','+ confirm(amount_sen)'],GOLD,'Online simulation')
 counter=classbox(c,75,H-1395,635,'CounterPayment',[],['+ label()','+ confirm(amount_sen)'],GOLD,'Requires staff confirmation')
 # subclasses upwards with hollow triangles on base bottom left/right 
 arr(c,[(online['center'],online['y']),(online['center'],pay['bot'])],'inheritance')
 arr(c,[(counter['right'],counter['y']-30),(counter['right']+45,counter['y']-30),(counter['right']+45,pay['bot']+18),(pay['right']-25,pay['bot']+18),(pay['right']-25,pay['bot'])],'inheritance')
 # handler uses online payment dashed no overlap in lower content
 text(c,825,H-680,'CONTENT / PERSISTENCE',18,True)
 fact=classbox(c,810,H-750,585,'OrangutanFact',['+ title: str','+ description: str','+ category: str'],['+ short_label()'],GREEN,'Educational data')
 booking=classbox(c,810,H-1160,585,'<<SQLite>> bookings',['reference, secret, visit_date','status, payment_mode, amount_sen'],[],GREEN,'Database row - not Python class')
 tickets=classbox(c,810,H-1340,585,'<<SQLite>> tickets',['booking_id, qr_token','used_at, redeemed_by'],[],GREEN,'1 booking -> 1..* QR tickets')
 arr(c,[(r['center'],r['bot']),(r['center'],H-1080),(booking['center'],H-1080),(booking['center'],booking['y'])],'dependency')
 arr(c,[(booking['center'],booking['bot']),(tickets['center'],tickets['y'])],'composition')
 text(c,1495,H-680,'EXCEPTION HIERARCHY',18,True)
 error=classbox(c,1540,H-745,700,'GuardianError',[],['+ inherited Exception'],PINK,'Base exception')
 e1=classbox(c,1490,H-1060,720,'ValidationError',[],[],PINK)
 e2=classbox(c,1490,H-1285,720,'PermissionDenied',[],[],PINK)
 e3=classbox(c,1490,H-1400,720,'BookingError',[],[],PINK)
 arr(c,[(e1['center'],e1['y']),(e1['center'],error['bot'])],'inheritance')
 arr(c,[(e2['right'],e2['y']-30),(e2['right']+35,e2['y']-30),(e2['right']+35,error['bot']+18),(error['right']-25,error['bot']+18),(error['right']-25,error['bot'])],'inheritance')
 arr(c,[(e3['left'],e3['y']-30),(e3['left']-35,e3['y']-30),(e3['left']-35,error['bot']+38),(error['left']+25,error['bot']+38),(error['left']+25,error['bot'])],'inheritance')
 c.showPage()

def cards(c,entries,columns=4,y_start=None):
 if y_start is None:y_start=H-228
 gap=19;left=62;available=W-left*2;cw=(available-(columns-1)*gap)/columns;ch=250
 for i,(name,lines,color) in enumerate(entries):
  x=left+(i%columns)*(cw+gap);y=y_start-(i//columns)*(ch+gap)
  fill(c,'#FFFFFF');stroke(c,'#9EB4A8');c.roundRect(x,y-ch,cw,ch,7,fill=1,stroke=1)
  fill(c,color);c.rect(x,y-55,cw,55,fill=1,stroke=0)
  text(c,x+14,y-36,name,19,True)
  for j,line in enumerate(lines):
   text(c,x+17,y-84-j*29,line,15)

def page_objects(c):
 title(c,'SEMENGGOH WILDLIFE GUARDIAN | OBJECT EXAMPLES','Real class instances and representative fictional values; payment and wildlife records are teaching examples',2)
 entries=[
 ('api:Handler',['HTTP controller','handles visitor routes','creates QR responses'],BLUE),
 ('db:Repository',['path = data/guardian.sqlite3','make_booking()','redeem()'],GREEN),
 ('adult:TicketType',['code = local_adult','price_sen = 500','total(2) = 1000'],BLUE),
 ('policy:SessionPolicy',['TIMES contains morning','validate_session()','Class-level utility'],GOLD),
 ('online:DemoOnlinePayment',['confirm(1000) = True','label() is demo online','NO real charge'],GOLD),
 ('counter:CounterPayment',['confirm(1000) = False','staff confirmation required','NO automatic approval'],GOLD),
 ('fact:OrangutanFact',['title = Forest menu','category = Diet','short_label()'],GREEN),
 ('error:GuardianError',['inherits Exception','custom error superclass'],PINK),
 ('bad:ValidationError',['example = invalid session','inherits GuardianError'],PINK),
 ('denied:PermissionDenied',['example = staff login','inherits GuardianError'],PINK),
 ('bookingErr:BookingError',['example = invalid booking','inherits GuardianError'],PINK),
 ('booking#101 <<SQLite>>',['ref = SWG-DEMO-101','status = PAID_DEMO','not a Python class'],GREEN),
 ('ticket#1 <<SQLite>>',['booking_id = 101','used_at = NULL','one ticket QR per visitor'],GREEN),
 ('rangerRecord <<SQLite>>',['nickname = Demo A','FICTIONAL ONLY','not actual animal health data'],GREEN),
 ('qrURL: str',['/ticket/<unique-token>','the QR encodes a web link','not a Python QR class'],GOLD)
 ]
 cards(c,entries,columns=4,y_start=H-236)
 fill(c,'#E8F6EC');c.roundRect(70,141,W-140,90,13,fill=1,stroke=0)
 text(c,95,194,'Object notation',18,True)
 text(c,95,166,'instance_name : ClassName. Abstract PaymentMethod has no direct object. Bookings and tickets are stored as database rows.',16)
 c.showPage()

def flow_box(c,x,y,w,h,header,detail,color=BLUE):
 fill(c,color);stroke(c,'#7C9F93');c.roundRect(x,y,w,h,13,fill=1,stroke=1)
 fill(c,INK);c.setFont('Helvetica-Bold',17);c.drawCentredString(x+w/2,y+h-34,header)
 for i,line in enumerate(detail.split('\n')):
  c.setFont('Helvetica',13);c.drawCentredString(x+w/2,y+h-61-21*i,line)
 return (x,y,w,h)
def link(c,a,b,label=''):
 x1=a[0]+a[2];y1=a[1]+a[3]/2;x2=b[0];y2=b[1]+b[3]/2
 arr(c,[(x1,y1),(x2,y2)],'association')
 if label:text(c,(x1+x2)/2-35,y1+16,label,12,True)

def page_flow(c):
 title(c,'SEMENGGOH WILDLIFE GUARDIAN | GUI FLOW','Visitor • counter staff • ranger workspace • administrator • guidance & accessibility',3)
 w=306;h=124;gap=54;x0=85
 rows=[
  ('VISITOR / TICKET JOURNEY',H-480,BLUE,[('Home','3D wildlife hero'),('Book','date / session'),('Payment','online demo / counter'),('QR Ticket','phone scan URL'),('Verification','staff check'),('Entry','redeem once')]),
  ('WILDLIFE EDUCATION',H-825,GREEN,[('Wildlife','real credited photos'),('Facts','food, habits, nests'),('Videos','real third-party'),('Guided Tour','six stops + speech'),('Handbook','chapters & quiz'),('GPS','Google Maps route')]),
  ('STAFF / RANGERS',H-1170,GOLD,[('Staff Login','private password'),('Verify QR','payment / date'),('Counter Pay','staff confirmation'),('Redeem','atomic one-time'),('Care Notes','fictional records'),('Schedule','public windows')]),
  ('ADMIN & DATA',H-1420,PINK,[('Admin Login','role-protected'),('Dashboard','booking statistics'),('Audit Log','entry timestamps'),('Export CSV','demo reports'),('SQLite','persist records'),('Staff Access','roles')])
 ]
 for section,y,color,data in rows:
  fill(c,color);c.roundRect(65,y-34,W-130,199,18,fill=1,stroke=0)
  text(c,85,y+128,section,19,True)
  boxes=[]
  for i,(name,detail) in enumerate(data):boxes.append(flow_box(c,95+i*(w+gap),y-6,w,h,name,detail,'#FFFFFF'))
  for a,b in zip(boxes,boxes[1:]):link(c,a,b)
 fill(c,'#FFF3D6');c.roundRect(70,117,W-140,83,12,fill=1,stroke=0)
 text(c,97,165,'QR architecture',18,True)
 text(c,97,139,'QR contains full HTTP(S) ticket URL. Local IP works only when phone reaches host; production requires authenticated HTTPS deployment.',15)
 c.showPage()

def page_payment(c):
 title(c,'SEMENGGOH WILDLIFE GUARDIAN | PAYMENT + QR UML','Simulated online payment and pay-at-counter use the same safe booking + one-time admission mechanism',4)
 # top: UML class hierarchy
 text(c,80,H-178,'ABSTRACT PAYMENT MODEL  |  ACTUAL PYTHON CLASSES',18,True)
 pay=classbox(c,750,H-255,650,'<<abstract>> PaymentMethod',[],['+ label() {abstract}','+ confirm(amount_sen) {abstract}'],BLUE)
 online=classbox(c,180,H-545,625,'DemoOnlinePayment',[],['+ confirm(amount_sen) -> True'],GOLD)
 counter=classbox(c,1450,H-545,700,'CounterPayment',[],['+ confirm(amount_sen) -> False'],GOLD)
 arr(c,[(online['center'],online['y']),(online['center'],pay['bot']+25),(pay['left']+60,pay['bot']+25),(pay['left']+60,pay['bot'])],'inheritance')
 arr(c,[(counter['center'],counter['y']),(counter['center'],pay['bot']+25),(pay['right']-60,pay['bot']+25),(pay['right']-60,pay['bot'])],'inheritance')
 text(c,80,H-770,'TICKET LIFECYCLE - BUSINESS FLOW (NOT ADDITIONAL PYTHON CLASSES)',18,True)
 w=416;h=162;gap=37
 steps=[('Visitor Booking','date + session + count\nno compulsory email',BLUE),('SQLite Booking','PENDING_DEMO_ONLINE\nor PENDING_COUNTER',GREEN),('Confirm Payment','DemoOnlinePayment\nor staff counter action',GOLD),('QR Ticket','unique token per ticket\nURL opens details page',BLUE),('Staff Entry','verify status/date\nredeem exactly once',GREEN)]
 boxes=[];y=H-1060
 for i,(name,desc,color) in enumerate(steps):boxes.append(flow_box(c,65+i*(w+gap),y,w,h,name,desc,color))
 for a,b in zip(boxes,boxes[1:]):link(c,a,b)
 fill(c,'#FFF4DE');stroke(c,'#D8B47B');c.roundRect(95,260,1030,320,18,fill=1,stroke=1)
 text(c,128,530,'ONLINE (CLASSROOM DEMO)',21,True)
 for k,line in enumerate(['1. book() saves PENDING_DEMO_ONLINE','2. pay-demo confirms user selected demo','3. Repository changes status to PAID_DEMO','4. QR /ticket/<token> shows booking','5. Staff verify and redeem once']):text(c,131,479-k*43,line,19)
 fill(c,'#E5F5E7');stroke(c,'#AAD1AF');c.roundRect(1220,260,1030,320,18,fill=1,stroke=1)
 text(c,1250,530,'COUNTER PAYMENT (STAFF CONFIRMS)',21,True)
 for k,line in enumerate(['1. book() saves PENDING_COUNTER','2. Booking QR displays PAYMENT REQUIRED','3. Staff confirms counter payment in dashboard','4. Repository changes status to PAID_COUNTER','5. Staff verify and redeem once']):text(c,1252,479-k*43,line,19)
 fill(c,'#FFEEEE');c.roundRect(80,127,W-160,97,10,fill=1,stroke=0)
 text(c,107,190,'IMPORTANT',17,True)
 text(c,107,162,'All payment actions are SIMULATED. A counter reservation is not a paid ticket until staff confirm. Duplicate scans return ALREADY_USED.',16)
 c.showPage()

def run():
 out=BASE/'Semenggoh_A1_UML_Complete_4_Pages.pdf';c=canvas.Canvas(str(out),pagesize=(W,H),pageCompression=1)
 for func in (page_class,page_objects,page_flow,page_payment):func(c)
 c.save()
 from pypdf import PdfReader,PdfWriter
 doc=PdfReader(str(out))
 assert len(doc.pages)==4
 for i,name in enumerate(['Class_UML','Object_Examples','GUI_Flow','Payment_QR_UML']):
  w=PdfWriter();w.add_page(doc.pages[i]);withopen=BASE/f'Semenggoh_A1_{name}.pdf'
  with open(withopen,'wb') as fh:w.write(fh)
 import fitz
 d=fitz.open(str(out))
 for i in range(4):
  pix=d[i].get_pixmap(matrix=fitz.Matrix(.52,.52),alpha=False)
  pix.save(str(BASE/f'preview_page_{i+1}.png'))
 print('A1 UML written',out,'pages',len(doc.pages))
if __name__=='__main__':run()
