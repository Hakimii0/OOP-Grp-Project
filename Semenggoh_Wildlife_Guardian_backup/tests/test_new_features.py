"""Functional regression tests for optional ranger requests, research enquiries and payment/QR integrity."""
import unittest
from test_end_to_end import EndToEnd

class NewFeatures(EndToEnd):
    def test_ranger_booking_cost_and_demo_approval(self):
        from datetime import date
        status, result=self.post('/book',{'visitor_name':'Guide Visitor','visit_date':date.today().isoformat(),'session':'afternoon','ticket_type':'local_adult','quantity':2,'payment_mode':'online_demo','ranger_requested':True})
        self.assertEqual(status,201)
        booking=__import__('json').loads(self.get('/api/booking/'+result['access'])[1])
        self.assertEqual(booking['amount_sen'],500*2+4000)
        self.assertEqual(booking['ranger_fee_sen'],4000)
        self.assertEqual(booking['ranger_status'],'REQUESTED')
        staff=self.login()
        status,out=self.post('/staff/ranger/decide',{'booking_id':self._booking_id(result),'status':'APPROVED_DEMO'},staff)
        self.assertEqual(status,200)
        booking=__import__('json').loads(self.get('/api/booking/'+result['access'])[1])
        self.assertEqual(booking['ranger_status'],'APPROVED_DEMO')
        status,out=self.post('/staff/ranger/decide',{'booking_id':self._booking_id(result),'status':'DECLINED_DEMO'},staff)
        self.assertEqual(status,409)
    def _booking_id(self, result):
        return self.app_repo_id(result)
    def app_repo_id(self, result):
        import app
        with app.repo.conn() as c:return c.execute('SELECT id FROM bookings WHERE secret=?',(result['access'],)).fetchone()['id']
    def test_self_guided_has_no_ranger_charge(self):
        from datetime import date
        s,r=self.post('/book',{'visitor_name':'Solo Visitor','visit_date':date.today().isoformat(),'session':'morning','ticket_type':'local_adult','quantity':1,'payment_mode':'online_demo','ranger_requested':False})
        self.assertEqual(s,201)
        data=__import__('json').loads(self.get('/api/booking/'+r['access'])[1])
        self.assertEqual(data['amount_sen'],500);self.assertEqual(data['ranger_status'],'NOT_REQUESTED')
    def test_research_request_and_private_status(self):
        payload={'contact_name':'Demo Researcher','email':'researcher@example.edu','institution':'Demo University','project_title':'Non-invasive forest observation','topic':'behaviour','summary':'This proposal observes orangutan activity from permitted visitor areas without contact or collecting biological resources.','permit_acknowledged':True}
        status,r=self.post('/research/request',payload);self.assertEqual(status,201)
        status,body,_=self.get('/api/research/status/'+r['lookup'])
        self.assertEqual(status,200);self.assertIn(r['reference'].encode(),body)
        with self.assertRaises(__import__('urllib').error.HTTPError):self.get('/api/research/admin')
        admin=self.login('admin_demo','another-strong-test-password')
        status,body,_=self.get_auth('/api/research/admin',admin);self.assertEqual(status,200)
        status,out=self.post('/admin/research/decide',{'reference':r['reference'],'status':'REVIEWING'},admin)
        self.assertEqual(status,200)
        status,body,_=self.get('/api/research/status/'+r['lookup']);self.assertIn(b'REVIEWING',body)
    def test_research_disclosure_required(self):
        status,r=self.post('/research/request',{'contact_name':'Researcher','email':'r@example.edu','institution':'Uni','project_title':'Field Study','topic':'behaviour','summary':'A'*50,'permit_acknowledged':False})
        self.assertEqual(status,400)
    def test_research_admin_controls_restricted(self):
        ranger=self.login()
        status,r=self.post('/admin/research/decide',{'reference':'RES-261115-ABCDEF','status':'REVIEWING'},ranger)
        self.assertEqual(status,403)

if __name__=='__main__':unittest.main()
