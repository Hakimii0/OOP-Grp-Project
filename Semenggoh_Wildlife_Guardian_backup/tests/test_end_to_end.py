"""Run: python -m unittest discover -s tests -v
Uses a temporary database and real local HTTP server; no actual payment or park connection.
"""
import sys, io, os, socket, threading, unittest, tempfile, urllib.request, urllib.error, json, re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import app
from storage import Repository
from http.server import ThreadingHTTPServer
from PIL import Image
import cv2,numpy as np

class EndToEnd(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.dir=tempfile.TemporaryDirectory();app.repo=Repository(cls.dir.name)
  app.repo.configure_staff('ranger_demo','long-strong-test-password','staff')
  app.repo.configure_staff('admin_demo','another-strong-test-password','admin')
  cls.server=ThreadingHTTPServer(('127.0.0.1',0),app.Handler)
  cls.port=cls.server.server_address[1];app.HOST_ORIGIN=f'http://127.0.0.1:{cls.port}'
  cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
 @classmethod
 def tearDownClass(cls):cls.server.shutdown();cls.server.server_close();cls.dir.cleanup()
 def get(self,path):
  with urllib.request.urlopen(app.HOST_ORIGIN+path) as r:return r.status,r.read(),r.headers['Content-Type']
 def post(self,path,payload,token=''):
  req=urllib.request.Request(app.HOST_ORIGIN+'/api'+path,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json',**({'Authorization':'Bearer '+token} if token else {})},method='POST')
  try:
   with urllib.request.urlopen(req) as r:return r.status,json.load(r)
  except urllib.error.HTTPError as e:return e.code,json.load(e)
 def make(self,mode='online_demo',day=None,qty=2):
  from datetime import date
  status,r=self.post('/book',{'visitor_name':'Demo Visitor','visit_date':day or date.today().isoformat(),'session':'morning','ticket_type':'local_adult','quantity':qty,'payment_mode':mode})
  self.assertEqual(status,201);return r
 def login(self,who='ranger_demo',pw='long-strong-test-password'):
  status,r=self.post('/staff/login',{'username':who,'password':pw});self.assertEqual(status,200);return r['token']
 def test_01_connection_page(self):
  status,body,mime=self.get('/connect');self.assertEqual(status,200);self.assertIn(b'Phone connected',body)
 def test_02_qr_connection_image(self):
  status,body,mime=self.get('/api/connect-qr.png');self.assertEqual(status,200);self.assertTrue(body.startswith(b'\x89PNG'))
  picture=cv2.imdecode(np.frombuffer(body,np.uint8),cv2.IMREAD_COLOR)
  text,_,_=cv2.QRCodeDetector().detectAndDecode(picture)
  self.assertEqual(text,app.HOST_ORIGIN+'/connect')
 def test_03_guest_booking_email_free(self):
  b=self.make(qty=2);self.assertTrue(b['access']);self.assertTrue(b['reference'].startswith('SWG-'))
  status,body,_=self.get('/api/booking/'+b['access']);q=json.loads(body);self.assertEqual(len(q['tickets']),2)
  self.assertEqual(q['status'],'PENDING_DEMO_ONLINE')
 def test_04_payment_and_mobile_ticket(self):
  b=self.make();status,r=self.post('/pay-demo',{'access':b['access'],'confirm_demo':True});self.assertEqual(status,200)
  status,body,_=self.get('/api/booking/'+b['access']);r=json.loads(body)
  self.assertEqual(r['status'],'PAID_DEMO');self.assertNotEqual(r['tickets'][0]['qr_token'],r['tickets'][1]['qr_token'])
  qr=r['tickets'][0]['qr_token'];status,html,_=self.get('/ticket/'+qr)
  self.assertEqual(status,200);self.assertIn(b['reference'].encode(),html)
  self.assertIn(b'PAID_DEMO',html)
  status,png,_=self.get('/api/qr/'+qr+'.png')
  text,_,_=cv2.QRCodeDetector().detectAndDecode(cv2.imdecode(np.frombuffer(png,np.uint8),cv2.IMREAD_COLOR))
  self.assertEqual(text,app.HOST_ORIGIN+'/ticket/'+qr)
 def test_05_staff_verify_and_redeem_once(self):
  b=self.make(qty=1);self.post('/pay-demo',{'access':b['access'],'confirm_demo':True})
  data=json.loads(self.get('/api/booking/'+b['access'])[1]);url=data['tickets'][0]['qr_url'];token=self.login()
  status,v=self.post('/staff/verify',{'qr':url},token);self.assertEqual(status,200);self.assertEqual(v['validity'],'VALID')
  status,v=self.post('/staff/redeem',{'qr':url},token);self.assertEqual(v['result'],'REDEEMED')
  status,v=self.post('/staff/redeem',{'qr':url},token);self.assertEqual(status,409);self.assertEqual(v['result'],'ALREADY_USED')
  status,v=self.post('/staff/verify',{'qr':url},token);self.assertEqual(v['validity'],'ALREADY_USED')
 def test_06_counter_payment_cannot_redeem_unpaid(self):
  b=self.make(mode='counter',qty=1);url=json.loads(self.get('/api/booking/'+b['access'])[1])['tickets'][0]['qr_url'];token=self.login()
  status,v=self.post('/staff/verify',{'qr':url},token);self.assertEqual(v['validity'],'PAYMENT_REQUIRED')
  status,v=self.post('/staff/redeem',{'qr':url},token);self.assertEqual(status,409);self.assertEqual(v['result'],'UNPAID')
  status,v=self.post('/staff/counter-paid',{'qr':url},token);self.assertEqual(status,200);self.assertEqual(v['result'],'PAID_COUNTER')
  status,v=self.post('/staff/verify',{'qr':url},token);self.assertEqual(v['validity'],'VALID')
  status,v=self.post('/staff/redeem',{'qr':url},token);self.assertEqual(v['result'],'REDEEMED')
 def test_07_future_tickets_not_valid(self):
  from datetime import date,timedelta
  b=self.make(day=(date.today()+timedelta(days=1)).isoformat(),qty=1)
  self.post('/pay-demo',{'access':b['access'],'confirm_demo':True});url=json.loads(self.get('/api/booking/'+b['access'])[1])['tickets'][0]['qr_url']
  status,v=self.post('/staff/verify',{'qr':url},self.login());self.assertEqual(v['validity'],'NOT_YET_VALID')
 def test_08_private_admin(self):
  with self.assertRaises(urllib.error.HTTPError):self.get('/api/dashboard')
  admin=self.login('admin_demo','another-strong-test-password');status,body,_=self.get_auth('/api/dashboard',admin)
  self.assertEqual(status,200);self.assertIn(b'bookings',body)
 def get_auth(self,p,token):
  with urllib.request.urlopen(urllib.request.Request(app.HOST_ORIGIN+p,headers={'Authorization':'Bearer '+token})) as r:return r.status,r.read(),r.headers['Content-Type']
 def test_09_health_record_private(self):
  token=self.login();status,r=self.post('/staff/health',{'animal_id':1,'note':'Fictional check, alert and active'},token)
  self.assertEqual(status,201)
  status,body,_=self.get_auth('/api/records',token);self.assertIn(b'Fictional check',body)
 def test_10_media_and_home(self):
  for path in ['/','/style.css','/app.js','/content.js','/assets/jungle_3d_illustration.png','/assets/payment_tutorial.mp4']:
   status,body,_=self.get(path);self.assertEqual(status,200);self.assertGreater(len(body),100)
 def test_11_invalid_ticket_html(self):
  request=urllib.request.Request(app.HOST_ORIGIN+'/ticket/'+'A'*32)
  with self.assertRaises(urllib.error.HTTPError) as e:urllib.request.urlopen(request)
  self.assertEqual(e.exception.code,404)
 def test_12_wrong_staff_login(self):
  status,r=self.post('/staff/login',{'username':'wrong','password':'wrong'});self.assertEqual(status,401)

if __name__=='__main__':unittest.main()
