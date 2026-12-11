import subprocess,sys,time,os,urllib.request,json
from pathlib import Path
from datetime import date
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
srv=subprocess.Popen([sys.executable,str(root/'app.py'),'--local','--no-browser','--port','8769'],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
try:
 for _ in range(30):
  try:
   urllib.request.urlopen('http://127.0.0.1:8769/api/info',timeout=1);break
  except Exception:time.sleep(.3)
 else:raise RuntimeError('server failed')
 with sync_playwright() as p:
  b=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
  results=[]
  for w,h in [(390,844),(900,740),(1440,900)]:
   page=b.new_page(viewport={'width':w,'height':h});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto('http://127.0.0.1:8769/',wait_until='domcontentloaded');page.wait_for_selector('.hero')
   page.screenshot(path=str(root/'docs'/f'preview_home_{w}.png'),full_page=(w!=390))
   scroll_w=page.evaluate('document.documentElement.scrollWidth');results.append((w,h,scroll_w,errors.copy()))
   if w==390:
    page.locator('[data-page="tickets"]').first.click()
    page.wait_for_selector('#booking-form')
    page.locator('input[name="visitor_name"]').fill('Chrome QA Visitor')
    page.locator('input[name="visit_date"]').fill(date.today().isoformat())
    page.locator('select[name="payment_mode"]').select_option('online_demo')
    page.locator('#booking-form button[type="submit"]').click()
    page.wait_for_selector('.ticket',timeout=5000)
    print('browser booking created')
    page.once('dialog',lambda d:d.accept())
    page.locator('[data-demo-pay]').click()
    page.wait_for_function("document.querySelector('.ticket .status-pill')?.innerText.includes('PAID_DEMO')",timeout=6000)
    print('browser payment success')
    page.screenshot(path=str(root/'docs'/'preview_ticket_mobile.png'),full_page=True)
    link=page.locator('.ticket a[href^="/ticket/"]').first.get_attribute('href')
    assert link
    ticket_page=b.new_page(viewport={'width':390,'height':800});ticket_page.goto('http://127.0.0.1:8769'+link);ticket_page.wait_for_selector('main')
    assert 'Booking reference' in ticket_page.content()
    ticket_page.screenshot(path=str(root/'docs'/'preview_phone_scan_page.png'),full_page=True)
    print('phone QR ticket page opens',link[:25])
   if errors:raise RuntimeError('JS errors '+str(errors))
   page.close()
  print('browser sizes:',results)
  b.close()
finally:
 srv.terminate()
 try:srv.wait(timeout=5)
 except subprocess.TimeoutExpired:srv.kill()
