"""SQLite repository with atomic one-time ticket redemption."""
import sqlite3, hashlib, secrets, hmac, datetime
from contextlib import contextmanager
from pathlib import Path

SCHEMA = '''
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS staff(id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE, passhash TEXT NOT NULL, salt TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('staff','admin')));
CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY, reference TEXT NOT NULL UNIQUE, secret TEXT NOT NULL UNIQUE, visitor_name TEXT NOT NULL, visit_date TEXT NOT NULL, session TEXT NOT NULL, ticket_type TEXT NOT NULL, quantity INTEGER NOT NULL, amount_sen INTEGER NOT NULL, payment_mode TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('PENDING_DEMO_ONLINE','PENDING_COUNTER','PAID_DEMO','PAID_COUNTER','CANCELLED')), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY, booking_id INTEGER NOT NULL REFERENCES bookings(id), qr_token TEXT NOT NULL UNIQUE, used_at TEXT, redeemed_by INTEGER REFERENCES staff(id));
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, staff_id INTEGER REFERENCES staff(id), booking_id INTEGER REFERENCES bookings(id), event TEXT NOT NULL, timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS animal_records(id INTEGER PRIMARY KEY, nickname TEXT NOT NULL, age_group TEXT NOT NULL, care_note TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS health_checks(id INTEGER PRIMARY KEY, animal_id INTEGER NOT NULL REFERENCES animal_records(id), check_date TEXT NOT NULL, notes TEXT NOT NULL, ranger_name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS schedules(id INTEGER PRIMARY KEY, session TEXT NOT NULL UNIQUE, ranger_note TEXT NOT NULL, display_time TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS research_requests(id INTEGER PRIMARY KEY, reference TEXT UNIQUE NOT NULL, lookup_secret TEXT UNIQUE NOT NULL, contact_name TEXT NOT NULL, email TEXT NOT NULL, institution TEXT NOT NULL, project_title TEXT NOT NULL, topic TEXT NOT NULL, summary TEXT NOT NULL, request_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, status TEXT NOT NULL DEFAULT 'RECEIVED' CHECK(status IN ('RECEIVED','REVIEWING','CLOSED')));

'''

def encode_password(password, salt): return hashlib.pbkdf2_hmac('sha256',password.encode('utf-8'),bytes.fromhex(salt),240_000).hex()

class Repository:
    def __init__(self, root):
        self.path=Path(root)/'data'/'guardian.sqlite3'; self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.conn() as c:
            c.executescript(SCHEMA)
            cols={r['name'] for r in c.execute('PRAGMA table_info(bookings)')}
            if 'ranger_requested' not in cols:c.execute('ALTER TABLE bookings ADD COLUMN ranger_requested INTEGER NOT NULL DEFAULT 0')
            if 'ranger_fee_sen' not in cols:c.execute('ALTER TABLE bookings ADD COLUMN ranger_fee_sen INTEGER NOT NULL DEFAULT 0')
            if 'ranger_status' not in cols:c.execute("ALTER TABLE bookings ADD COLUMN ranger_status TEXT NOT NULL DEFAULT 'NOT_REQUESTED'")
            if not c.execute('SELECT COUNT(*) FROM schedules').fetchone()[0]:
                c.executemany('INSERT INTO schedules(session,display_time,ranger_note) VALUES(?,?,?)',[
                    ('morning','09:00-10:00','Example ranger briefing: maintain quiet and never feed wildlife.'),
                    ('afternoon','15:00-16:00','Example ranger briefing: sightings depend on wild orangutan behaviour.')])
            if not c.execute('SELECT COUNT(*) FROM animal_records').fetchone()[0]:
                c.executemany('INSERT INTO animal_records(nickname,age_group,care_note) VALUES(?,?,?)',[
                    ('Demo Individual A','Adult','FICTIONAL TRAINING RECORD - no real individual data'),
                    ('Demo Individual B','Juvenile','FICTIONAL TRAINING RECORD - use only for OOP exercises')])
    @contextmanager
    def conn(self):
        c=sqlite3.connect(self.path,timeout=15,isolation_level='DEFERRED');c.row_factory=sqlite3.Row;c.execute('PRAGMA foreign_keys=ON')
        try:
            with c: yield c
        finally: c.close()
    def configure_staff(self, username, password, role):
        if role not in ('admin','staff') or not (3<=len(username)<=50) or len(password)<12:raise ValueError('Use a username of 3+ characters and password of at least 12 characters.')
        salt=secrets.token_hex(18);hashed=encode_password(password,salt)
        with self.conn() as c:c.execute('INSERT INTO staff(username,passhash,salt,role) VALUES(?,?,?,?) ON CONFLICT(username) DO UPDATE SET passhash=excluded.passhash,salt=excluded.salt,role=excluded.role',(username,hashed,salt,role))
    def authenticate(self,username,password):
        with self.conn() as c:r=c.execute('SELECT * FROM staff WHERE username=?',(username,)).fetchone()
        if not r:return None
        if not hmac.compare_digest(encode_password(password,r['salt']),r['passhash']):return None
        return {'id':r['id'],'username':r['username'],'role':r['role']}
    def booking(self, token):
        with self.conn() as c:r=c.execute('SELECT * FROM bookings WHERE secret=?',(token,)).fetchone()
        return dict(r) if r else None
    def ticket(self,qr_token):
        with self.conn() as c:r=c.execute('SELECT t.id AS ticket_id,t.used_at,t.redeemed_by,b.* FROM tickets t JOIN bookings b ON b.id=t.booking_id WHERE t.qr_token=?',(qr_token,)).fetchone()
        return dict(r) if r else None
    def all_tickets(self,secret):
        with self.conn() as c:return [dict(x) for x in c.execute('SELECT t.* FROM tickets t JOIN bookings b ON t.booking_id=b.id WHERE b.secret=? ORDER BY t.id',(secret,))]
    def make_booking(self,name,day,session,ticket_type,quantity,price,mode,ranger_requested=False,ranger_fee_sen=0):
        ref='SWG-'+datetime.datetime.now().strftime('%y%m%d')+'-'+secrets.token_hex(3).upper()
        access=secrets.token_urlsafe(30)
        status='PENDING_COUNTER' if mode=='counter' else 'PENDING_DEMO_ONLINE'
        with self.conn() as c:
            r=c.execute('INSERT INTO bookings(reference,secret,visitor_name,visit_date,session,ticket_type,quantity,amount_sen,payment_mode,status,ranger_requested,ranger_fee_sen,ranger_status) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',(ref,access,name,day,session,ticket_type,quantity,price,mode,status,int(ranger_requested),ranger_fee_sen,'REQUESTED' if ranger_requested else 'NOT_REQUESTED'))
            bid=r.lastrowid
            for _ in range(quantity):c.execute('INSERT INTO tickets(booking_id,qr_token) VALUES(?,?)',(bid,secrets.token_urlsafe(30)))
        return self.booking(access)
    def complete_demo_payment(self,secret):
        with self.conn() as c:
            r=c.execute('SELECT id,status FROM bookings WHERE secret=?',(secret,)).fetchone()
            if not r:return None
            if r['status']!='PENDING_DEMO_ONLINE':return False
            c.execute("UPDATE bookings SET status='PAID_DEMO' WHERE id=?",(r['id'],))
            return True
    def confirm_counter(self,qr_token,staff_id):
        with self.conn() as c:
            r=c.execute('SELECT b.id,b.status FROM bookings b JOIN tickets t ON t.booking_id=b.id WHERE t.qr_token=?',(qr_token,)).fetchone()
            if not r:return 'NOT_FOUND'
            if r['status']=='PAID_COUNTER':return 'ALREADY_PAID'
            if r['status']!='PENDING_COUNTER':return 'WRONG_STATUS'
            c.execute("UPDATE bookings SET status='PAID_COUNTER' WHERE id=? AND status='PENDING_COUNTER'",(r['id'],))
            c.execute('INSERT INTO audit(staff_id,booking_id,event) VALUES(?,?,?)',(staff_id,r['id'],'COUNTER_PAYMENT_CONFIRMED_DEMO'))
            return 'PAID_COUNTER'
    def redeem(self, qr_token,staff_id):
        # IMMEDIATE: one writer at a time; WHERE used_at IS NULL prevents duplicate check-in.
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE')
            r=c.execute('SELECT t.id AS tid,t.used_at,b.id AS bid,b.status,b.visit_date FROM tickets t JOIN bookings b ON t.booking_id=b.id WHERE t.qr_token=?',(qr_token,)).fetchone()
            if not r:return 'NOT_FOUND'
            if r['used_at']:return 'ALREADY_USED'
            if r['status'] not in ('PAID_DEMO','PAID_COUNTER'):return 'UNPAID'
            today=datetime.date.today().isoformat()
            if r['visit_date']!=today:return 'NOT_YET_VALID' if r['visit_date']>today else 'EXPIRED'
            changed=c.execute('UPDATE tickets SET used_at=CURRENT_TIMESTAMP,redeemed_by=? WHERE id=? AND used_at IS NULL',(staff_id,r['tid']))
            if changed.rowcount!=1:return 'ALREADY_USED'
            c.execute('INSERT INTO audit(staff_id,booking_id,event) VALUES(?,?,?)',(staff_id,r['bid'],'TICKET_REDEEMED'))
            return 'REDEEMED'
    def decide_ranger(self, booking_id, status, staff_id):
        if status not in ('APPROVED_DEMO','DECLINED_DEMO'):
            raise ValueError('Choose a permitted demo ranger request decision.')
        with self.conn() as c:
            result=c.execute("UPDATE bookings SET ranger_status=? WHERE id=? AND ranger_requested=1 AND ranger_status='REQUESTED'",(status,booking_id))
            if result.rowcount!=1:return False
            c.execute('INSERT INTO audit(staff_id,booking_id,event) VALUES(?,?,?)',(staff_id,booking_id,'RANGER_'+status))
            return True
    def research_submit(self, record):
        reference='RES-'+datetime.datetime.now().strftime('%y%m%d')+'-'+secrets.token_hex(3).upper()
        lookup=secrets.token_urlsafe(22)
        with self.conn() as c:
            c.execute('INSERT INTO research_requests(reference,lookup_secret,contact_name,email,institution,project_title,topic,summary) VALUES(?,?,?,?,?,?,?,?)',(reference,lookup,record['contact_name'],record['email'],record['institution'],record['project_title'],record['topic'],record['summary']))
        return {'reference':reference,'lookup':lookup,'status':'RECEIVED'}
    def research_status(self, lookup):
        with self.conn() as c:r=c.execute('SELECT reference,project_title,request_date,status FROM research_requests WHERE lookup_secret=?',(lookup,)).fetchone()
        return dict(r) if r else None
    def research_dashboard(self):
        with self.conn() as c:return [dict(r) for r in c.execute('SELECT id,reference,contact_name,email,institution,project_title,topic,summary,request_date,status FROM research_requests ORDER BY id DESC LIMIT 100')]
    def research_decide(self, reference, status):
        if status not in ('REVIEWING','CLOSED'):raise ValueError('Invalid demo research status.')
        with self.conn() as c:r=c.execute('UPDATE research_requests SET status=? WHERE reference=?',(status,reference))
        return bool(r.rowcount)
    def health_add(self, animal_id, date, notes, ranger):
        with self.conn() as c:
            c.execute('INSERT INTO health_checks(animal_id,check_date,notes,ranger_name) VALUES(?,?,?,?)',(animal_id,date,notes,ranger))
    def records(self):
        with self.conn() as c:
            animals=[dict(r) for r in c.execute('SELECT * FROM animal_records ORDER BY id')]
            checks=[dict(r) for r in c.execute('SELECT * FROM health_checks ORDER BY id DESC LIMIT 30')]
            schedule=[dict(r) for r in c.execute('SELECT * FROM schedules ORDER BY id')]
        return {'animals':animals,'checks':checks,'schedule':schedule}
    def dashboard(self):
        with self.conn() as c:
            bookings=[dict(x) for x in c.execute('SELECT id,reference,visitor_name,visit_date,session,ticket_type,quantity,amount_sen,payment_mode,status,ranger_requested,ranger_fee_sen,ranger_status FROM bookings ORDER BY id DESC LIMIT 100')]
            audit=[dict(x) for x in c.execute('SELECT * FROM audit ORDER BY id DESC LIMIT 80')]
            count=c.execute('SELECT COUNT(*) FROM tickets WHERE used_at IS NOT NULL').fetchone()[0]
        return {'bookings':bookings,'audit':audit,'admitted':count}
