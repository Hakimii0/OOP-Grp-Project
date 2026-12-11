"""Semenggoh Wildlife Guardian - local interactive teaching web server.
For real phone scanning, run on trusted Wi-Fi or deploy with proper HTTPS hosting.
Not an official ticketing service or a payment processor.
"""
import argparse, base64, csv, io, json, mimetypes, os, re, secrets, socket, subprocess, sys, threading, time, urllib.parse, webbrowser
from datetime import date, datetime, timedelta
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from ipaddress import ip_address
from pathlib import Path
from storage import Repository
from models import TicketType, SessionPolicy, DemoOnlinePayment, ValidationError, get_payment_method
import qrcode

ROOT=Path(__file__).resolve().parent
repo=Repository(ROOT)
SESSIONS={}
TICKETS={
 'local_adult':TicketType('local_adult','Local adult',500),
 'local_child':TicketType('local_child','Local child (7-17)',200),
 'visitor_adult':TicketType('visitor_adult','International adult',1000),
 'visitor_child':TicketType('visitor_child','International child (7-17)',500),
 'under_7':TicketType('under_7','Child under 7 (demo free)',0),
}
HOST_ORIGIN=''
RECOMMENDED_LAT=1.400064; RECOMMENDED_LNG=110.324725 # photograph geotag at visitor entrance, not a surveyed facility map

def pick_ip():
    choices=[]
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
            s.connect(('192.0.2.1',80));choices.append(s.getsockname()[0])
    except OSError:pass
    try:choices += [x[4][0] for x in socket.getaddrinfo(socket.gethostname(),None,socket.AF_INET)]
    except OSError:pass
    for x in choices:
        try:
            addr=ip_address(x)
            if addr.is_private and not addr.is_loopback and not addr.is_link_local:return x
        except ValueError:pass
    return None

def qr_image(url):
    q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H,box_size=13,border=4)
    q.add_data(url);q.make(fit=True)
    out=io.BytesIO();q.make_image(fill_color='#102d21',back_color='white').convert('RGB').save(out,'PNG');return out.getvalue()

def public_ticket(r):
    if not r:return None
    return {k:r[k] for k in ('reference','visit_date','session','ticket_type','quantity','amount_sen','payment_mode','status','ranger_requested','ranger_fee_sen','ranger_status')}

def normalize_qr(raw):
    raw=str(raw or '').strip()
    if '/ticket/' in raw:
        try:raw=urllib.parse.urlparse(raw).path.split('/ticket/',1)[1].split('/',1)[0]
        except Exception:return ''
    return raw if re.fullmatch(r'[\w-]{24,100}',raw) else ''

def ticket_validity(r):
    if not r:return 'NOT_FOUND'
    if r['used_at']:return 'ALREADY_USED'
    if r['status'] not in ('PAID_DEMO','PAID_COUNTER'):return 'PAYMENT_REQUIRED'
    if r['visit_date']!=date.today().isoformat():return 'NOT_YET_VALID' if r['visit_date']>date.today().isoformat() else 'EXPIRED'
    return 'VALID'

def safe_html(x):
    import html
    return html.escape(str(x or ''),quote=True)

class Handler(BaseHTTPRequestHandler):
    server_version='WildlifeGuardianDemo/1.0'
    def log_message(self,*args): pass
    def reply(self,status,body,mime='application/json; charset=utf-8'):
        if isinstance(body,(dict,list)):body=json.dumps(body,ensure_ascii=False).encode()
        elif isinstance(body,str):body=body.encode()
        self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(body)))
        self.send_header('X-Content-Type-Options','nosniff');self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','no-referrer');self.send_header('X-Frame-Options','DENY')
        self.end_headers();self.wfile.write(body)
    def bad(self,msg,status=400):self.reply(status,{'error':msg})
    def payload(self):
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<250_000:raise ValueError('Invalid request size')
            data=json.loads(self.rfile.read(size));assert isinstance(data,dict)
            return data
        except Exception:raise ValidationError('Invalid JSON data.')
    def auth(self, roles=('staff','admin')):
        token=self.headers.get('Authorization','').removeprefix('Bearer ').strip()
        val=SESSIONS.get(token)
        if not val or val['expiry']<time.time() or val['role'] not in roles:raise PermissionError('Staff sign-in required.')
        return val
    def do_GET(self):
        u=urllib.parse.urlsplit(self.path);p=urllib.parse.unquote(u.path)
        if p=='/api/info':
            return self.reply(200,{'name':'Semenggoh Wildlife Guardian','demo':True,'origin':HOST_ORIGIN,'test_url':HOST_ORIGIN+'/connect',
              'map_lat':RECOMMENDED_LAT,'map_lng':RECOMMENDED_LNG,'prices':{k:{'label':v.label,'price_sen':v.price_sen} for k,v in TICKETS.items()},
              'ranger_demo_fee_sen':4000,'sessions':SessionPolicy.TIMES,'official_url':'https://sfc.sarawak.gov.my/web/subpage/webpage_view/58'})
        if p=='/connect':
            return self.reply(200,'<!doctype html><html lang="en"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Connected - Wildlife Guardian</title><body style="margin:0;background:#effbea;font:18px Arial;color:#184e32"><main style="max-width:560px;margin:12vh auto;padding:32px;background:white;border-radius:24px;text-align:center"><h1>✅ Phone connected!</h1><p>This device can reach the Semenggoh Wildlife Guardian demo server.</p><a href="/">Open wildlife experience</a></main></body></html>','text/html; charset=utf-8')
        if p=='/api/connect-qr.png':return self.reply(200,qr_image(HOST_ORIGIN+'/connect'),'image/png')
        if p.startswith('/api/qr/') and p.endswith('.png'):
            token=normalize_qr(p.split('/api/qr/',1)[1][:-4]);r=repo.ticket(token)
            if not r:return self.bad('QR ticket not found.',404)
            return self.reply(200,qr_image(HOST_ORIGIN+'/ticket/'+token),'image/png')
        if p.startswith('/ticket/'):
            token=normalize_qr(p.split('/ticket/',1)[1]);r=repo.ticket(token)
            if not r:
                return self.reply(404,'<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ticket not found</title><main style="font-family:Arial;padding:3rem"><h1>Ticket not found</h1><p>The QR ticket is invalid or no longer available.</p><a href="/">Return home</a></main>','text/html; charset=utf-8')
            validity=ticket_validity(r)
            rows=''.join(f'<dt>{safe_html(k)}</dt><dd>{safe_html(v)}</dd>' for k,v in [('Booking reference',r['reference']),('Ticket type',r['ticket_type']),('Session',r['session']),('Visit date',r['visit_date']),('Payment status',r['status']),('Guide request',r['ranger_status']),('Illustrative ranger add-on',f"RM {r['ranger_fee_sen']/100:.2f}"),('Ticket validity',validity)])
            from urllib.parse import quote
            link='/#staff?qr='+quote(token)
            doc=f'''<!doctype html><html lang="en"><meta name="viewport" content="width=device-width,initial-scale=1"><meta charset="utf-8"><title>Semenggoh QR booking {safe_html(r['reference'])}</title><style>body{{font:16px/1.55 system-ui;margin:0;background:linear-gradient(145deg,#d8fae1,#fff2d1);color:#143c30}}main{{max-width:540px;margin:5vh auto;background:white;padding:clamp(20px,5vw,40px);border-radius:30px;box-shadow:0 15px 45px #17483725}}h1{{font-size:29px}}.tag{{background:#e3f7d4;display:inline-block;padding:8px 14px;border-radius:50px;font-weight:800}}dl{{display:grid;grid-template-columns:1fr 1fr;gap:8px;border-top:1px solid #eee;padding-top:16px}}dt{{font-weight:700}}dd{{margin:0}}a{{display:inline-block;margin-top:18px;padding:13px 20px;border-radius:14px;background:#176747;color:white;text-decoration:none}}small{{display:block;margin:20px 0;color:#886439}}</style><main><div style="font-size:52px">🦧 🌴</div><h1>Semenggoh Wildlife Guardian</h1><p>QR ticket booking details</p><p class="tag">{safe_html(validity.replace('_',' '))}</p><dl>{rows}</dl><small>CLASSROOM DEMONSTRATION ONLY. This QR is NOT an official admission ticket and cannot be used at the actual nature reserve.</small><p>Staff must sign in to confirm counter payment or redeem a paid demo ticket. Opening this page never marks a ticket used.</p><a href="{link}">Staff verification / entry</a><p><a href="/" style="background:#e6f3dd;color:#16543a">Explore wildlife</a></p></main></html>'''
            return self.reply(200,doc,'text/html; charset=utf-8')
        if p.startswith('/api/booking/'):
            access=p.split('/api/booking/',1)[1];r=repo.booking(access)
            if not r:return self.bad('Booking not found.',404)
            out=public_ticket(r);out['access']=access;out['tickets']=[{'qr_token':t['qr_token'],'used':bool(t['used_at']),'qr_url':HOST_ORIGIN+'/ticket/'+t['qr_token']} for t in repo.all_tickets(access)]
            return self.reply(200,out)
        if p.startswith('/api/research/status/'):
            lookup=p.rsplit('/',1)[-1]
            if not re.fullmatch(r'[A-Za-z0-9_-]{20,80}',lookup):return self.bad('Invalid research reference.',400)
            result=repo.research_status(lookup)
            if not result:return self.bad('Research request not found.',404)
            return self.reply(200,result)
        if p=='/api/research/admin':
            try:self.auth(('admin',));return self.reply(200,repo.research_dashboard())
            except PermissionError as e:return self.bad(str(e),403)
        if p=='/api/records':
            try:self.auth();return self.reply(200,repo.records())
            except PermissionError as e:return self.bad(str(e),403)
        if p=='/api/dashboard':
            try:self.auth();return self.reply(200,repo.dashboard())
            except PermissionError as e:return self.bad(str(e),403)
        if p=='/api/export.csv':
            try:self.auth(('admin',))
            except PermissionError as e:return self.bad(str(e),403)
            out=io.StringIO();records=repo.dashboard()['bookings'];w=csv.DictWriter(out,fieldnames=['id','reference','visitor_name','visit_date','session','ticket_type','quantity','amount_sen','payment_mode','status']);w.writeheader();w.writerows(records)
            return self.reply(200,out.getvalue(),'text/csv; charset=utf-8')
        # Static paths deliberately confined to static directory
        if p=='/':p='/index.html'
        requested=(ROOT/'static'/p.lstrip('/')).resolve()
        if not requested.is_relative_to((ROOT/'static').resolve()) or not requested.is_file():return self.bad('Page not found.',404)
        mime=mimetypes.guess_type(requested.name)[0] or 'application/octet-stream'
        if requested.suffix=='.js':mime='application/javascript'
        return self.reply(200,requested.read_bytes(),mime)
    def do_POST(self):
        path=urllib.parse.urlsplit(self.path).path
        try:
            data=self.payload()
            if path=='/api/book':
                name=str(data.get('visitor_name','')).strip()
                if not (2<=len(name)<=80) or any(ord(c)<32 for c in name):raise ValidationError('Enter a visitor name (2-80 characters).')
                day=str(data.get('visit_date',''));SessionPolicy.check_day(day)
                session=str(data.get('session',''));SessionPolicy.validate_session(session)
                t=str(data.get('ticket_type',''));quantity=int(data.get('quantity',1));mode=str(data.get('payment_mode',''))
                if t not in TICKETS:raise ValidationError('Choose an available ticket category.')
                if mode not in ('online_demo','counter'):raise ValidationError('Choose online demo or counter payment.')
                ranger_requested=data.get('ranger_requested') is True
                guide_fee=4000 if ranger_requested else 0 # illustrative group add-on ONLY, no actual guide reservation
                amount=TICKETS[t].total(quantity)+guide_fee
                record=repo.make_booking(name,day,session,t,quantity,amount,mode,ranger_requested,guide_fee)
                return self.reply(201,{'access':record['secret'],'reference':record['reference'],'status':record['status'],'next':'Complete simulated online payment, or show the QR at the counter.'})
            if path=='/api/pay-demo':
                if data.get('confirm_demo') is not True:raise ValidationError('Confirm this payment is a demonstration with no real money.')
                secret=str(data.get('access',''));r=repo.booking(secret)
                if not r:return self.bad('Booking not found.',404)
                # R6: same confirm() call, different outcome per PaymentMethod subclass (online -> True, counter -> False/needs staff)
                if not get_payment_method(r['payment_mode']).confirm(r['amount_sen']):return self.bad('Booking is not awaiting online demo payment.',409)
                result=repo.complete_demo_payment(secret)
                if result is False:return self.bad('Booking is not awaiting online demo payment.',409)
                return self.reply(200,{'status':'PAID_DEMO','reference':r['reference'],'message':'Simulated payment completed; QR tickets are ready.'})
            if path=='/api/research/request':
                record={k:str(data.get(k,'')).strip() for k in ('contact_name','email','institution','project_title','topic','summary')}
                if any(len(record[k])<2 for k in ('contact_name','institution','project_title')):raise ValidationError('Enter a name, institution, and project title.')
                if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',record['email']) or len(record['email'])>160:raise ValidationError('Enter a contact email for this research enquiry.')
                if record['topic'] not in ('behaviour','ecology','education','conservation','other'):raise ValidationError('Choose a research field.')
                if not 40<=len(record['summary'])<=1800:raise ValidationError('Provide a summary of 40–1800 characters.')
                if any(len(record[k])>160 for k in ('contact_name','institution','project_title')):raise ValidationError('One of the fields is too long.')
                if data.get('permit_acknowledged') is not True:raise ValidationError('Confirm that this demonstration does not grant research permits or wildlife access.')
                out=repo.research_submit(record)
                return self.reply(201,{**out,'message':'Classroom research enquiry saved. This is NOT submitted to Semenggoh or SORAS.'})
            if path=='/api/admin/research/decide':
                staff=self.auth(('admin',))
                ref=str(data.get('reference',''));status=str(data.get('status',''))
                if not re.fullmatch(r'RES-\d{6}-[0-9A-F]{6}',ref):raise ValidationError('Invalid reference.')
                if not repo.research_decide(ref,status):return self.bad('Research enquiry not found.',404)
                return self.reply(200,{'status':status,'note':'Internal demonstration only. No official research authorization is issued.'})
            if path=='/api/staff/ranger/decide':
                staff=self.auth(('staff','admin'))
                booking_id=int(data.get('booking_id',0));status=str(data.get('status',''))
                if not repo.decide_ranger(booking_id,status,staff['id']):return self.bad('Ranger request is unavailable or already decided.',409)
                return self.reply(200,{'ranger_status':status,'note':'Classroom approval only; not an official ranger allocation.'})
            if path=='/api/staff/login':
                username=str(data.get('username',''));password=str(data.get('password',''))
                staff=repo.authenticate(username,password)
                if not staff:return self.bad('Incorrect staff credentials.',401)
                token=secrets.token_urlsafe(36);SESSIONS[token]={**staff,'expiry':time.time()+6*3600}
                return self.reply(200,{'token':token,'role':staff['role'],'username':staff['username']})
            if path=='/api/staff/logout':
                token=self.headers.get('Authorization','').removeprefix('Bearer ').strip();SESSIONS.pop(token,None)
                return self.reply(200,{'ok':True})
            if path=='/api/staff/verify':
                self.auth();qr=normalize_qr(data.get('qr',''));r=repo.ticket(qr)
                if not r:return self.bad('QR is invalid or ticket not found.',404)
                return self.reply(200,{'booking':public_ticket(r),'visitor_name':r['visitor_name'],'validity':ticket_validity(r),'used_at':r['used_at'],'qr_token':qr})
            if path=='/api/staff/counter-paid':
                staff=self.auth();qr=normalize_qr(data.get('qr',''));result=repo.confirm_counter(qr,staff['id'])
                return self.reply(200 if result in ('PAID_COUNTER','ALREADY_PAID') else 409,{'result':result})
            if path=='/api/staff/redeem':
                staff=self.auth();qr=normalize_qr(data.get('qr',''));result=repo.redeem(qr,staff['id'])
                return self.reply(200 if result=='REDEEMED' else 409,{'result':result})
            if path=='/api/staff/health':
                staff=self.auth();animal_id=int(data.get('animal_id',0));note=str(data.get('note','')).strip()
                if not 2<=len(note)<=600:raise ValidationError('Enter a short demonstration health note.')
                animals=repo.records()['animals']
                if animal_id not in [a['id'] for a in animals]:raise ValidationError('Unknown demo animal.')
                repo.health_add(animal_id,date.today().isoformat(),note,staff['username'])
                return self.reply(201,{'message':'Example health check saved.'})
            return self.bad('Endpoint not found.',404)
        except PermissionError as e:return self.bad(str(e),403)
        except (ValidationError,ValueError,TypeError) as e:return self.bad(str(e))
        except Exception as e:
            print('Request failed:',type(e).__name__,str(e),file=sys.stderr)
            return self.bad('Server could not complete this request.',500)

def preferred_chrome():
    import shutil
    candidates=[os.path.join(os.environ.get(x,''),'Google','Chrome','Application','chrome.exe') for x in ('ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA')]
    for x in candidates:
        if Path(x).is_file():return x
    for name in ('google-chrome','chrome','chromium','chromium-browser'):
        result=shutil.which(name)
        if result:return result
    return None

def main():
    global HOST_ORIGIN
    parser=argparse.ArgumentParser(description='Semenggoh Wildlife Guardian classroom web experience')
    parser.add_argument('--port',type=int,default=8767);parser.add_argument('--local',action='store_true');parser.add_argument('--ip',default=None)
    parser.add_argument('--base-url',default=None);parser.add_argument('--no-browser',action='store_true')
    parser.add_argument('--setup-admin',action='store_true');parser.add_argument('--setup-staff',action='store_true')
    args=parser.parse_args()
    if args.setup_admin or args.setup_staff:
        import getpass
        role='admin' if args.setup_admin else 'staff'
        name=input(f'Create private {role} username: ').strip()
        pw=getpass.getpass('Choose password (12+ characters): ')
        if pw!=getpass.getpass('Repeat password: '):raise SystemExit('Passwords did not match.')
        repo.configure_staff(name,pw,role);print(f'{role.title()} account configured. No password is printed or included in the project.');return
    ip=args.ip or pick_ip()
    if not args.local and not ip and not args.base_url:raise SystemExit('No LAN IP found. Run --ip YOUR_COMPUTER_WIFI_IP or --local for computer-only use.')
    if args.ip:
        try:
            ipobj=ip_address(ip)
            if not ipobj.is_private or ipobj.is_loopback:raise ValueError
        except ValueError:raise SystemExit('--ip needs your computer’s private Wi-Fi address.')
    try:srv=ThreadingHTTPServer(('127.0.0.1' if args.local else '0.0.0.0',args.port),Handler)
    except OSError as exc:raise SystemExit(f'Cannot start web server: {exc}')
    actual=srv.server_address[1]
    if args.base_url:
        u=urllib.parse.urlsplit(args.base_url)
        if u.scheme not in ('http','https') or not u.netloc or u.path not in ('','/'):
            raise SystemExit('Use an actual existing public website origin for --base-url.')
        HOST_ORIGIN=args.base_url.rstrip('/')
    else:HOST_ORIGIN=f'http://{ip}:{actual}' if not args.local else f'http://127.0.0.1:{actual}'
    browser_url=f'http://127.0.0.1:{actual}'
    print('\n'+'='*70+'\nSEMENGGOH WILDLIFE GUARDIAN - EDUCATIONAL DEMO\n'+'='*70)
    print('Chrome homepage:   ',browser_url)
    print('Phone website:     ',HOST_ORIGIN)
    print('Phone test page:   ',HOST_ORIGIN+'/connect')
    print('QR booking opens:  ',HOST_ORIGIN+'/ticket/<unique-token>')
    print('\nKeep server running. Phone and PC must use same trusted Wi-Fi.')
    print('If QR says Cannot Reach: test /connect on phone; check correct IP, Wi-Fi isolation and Windows firewall.')
    print('For scanning from ANY network: deploy app to a real HTTPS domain and use --base-url THAT_DOMAIN.')
    print('NO ACTUAL PAYMENT. NOT AN OFFICIAL FORESTRY TICKET.')
    print('First-time admin: python app.py --setup-admin ; staff: python app.py --setup-staff')
    print('='*70+'\n')
    if not args.no_browser:
        try:
            chrome=preferred_chrome()
            if chrome:subprocess.Popen([chrome,'--new-window',browser_url],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            else:webbrowser.open(browser_url,new=2)
        except Exception:print('Open the homepage URL above manually.')
    try:srv.serve_forever()
    except KeyboardInterrupt:pass
    finally:srv.server_close()

if __name__=='__main__':main()
