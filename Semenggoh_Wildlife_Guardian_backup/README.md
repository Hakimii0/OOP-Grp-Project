# Semenggoh Wildlife Guardian

**A completely new, independent educational Python + Jupyter + browser application.** Colourful, illustrated, responsive orangutan conservation learning, with email-optional simulated bookings, QR tickets, one-time staff check-in, counter payment demonstrations, a handbook, realistic photo-source links, ranger training records, and a private admin dashboard.

> **Not an official Sarawak Forestry Corporation service.** None of the payments or QR tickets authorise admission to Semenggoh Nature Reserve. The app has no live booking inventory, official ranger feed, financial gateway, or connection to protected wildlife records. Real park visits require official channels.

## 1. Run the whole interactive system

Requirements: **Python 3.10+**, Google Chrome recommended, internet for externally hosted licensed photographs and third-party wildlife videos.

```bash
python -m pip install -r requirements.txt
python app.py
```

Or on Windows, double-click `START_WINDOWS_CHROME.bat` to prefer Google Chrome automatically. On macOS or Linux, use `./START_MAC_LINUX.sh`. The browser opens the **first home page**. Leave the terminal running. To use Jupyter, open `Semenggoh_Jupyter_Launcher.ipynb`, install packages using the first code cell, and run the launcher cell.

Default port: **8767**. Use `python app.py --port 8770` if already in use.

## 2. QR tickets: make them open on a phone

**The QR really encodes an HTTP(S) link**, such as `http://192.168.1.20:8767/ticket/<unique-token>`. It is not a text-only QR. A normal phone camera should offer to open the link in a browser. **The operating system chooses the browser** (set Chrome as the phone's default browser if you specifically want Chrome); the QR itself cannot force the phone to launch Chrome.

1. Put the PC and phone on the **same trusted Wi-Fi**, and leave the app running.
2. Open **Tickets → Phone Connection Test** and scan that code with the phone camera, **before** booking. It must show **Phone connected!**
3. If not, verify Wi-Fi (not a guest network), disable VPN temporarily, permit Python through your PC firewall on private networks, and check the selected IP. If the PC has multiple network adapters, run `python app.py --ip YOUR_WIFI_IPV4` (for example `192.168.1.20`).
4. Create a booking without email; pick simulated online or counter payment.
5. **Online demo:** Click Confirm demo payment, then save or screenshot the ticket QR. **Counter:** Staff must sign in and confirm the demo counter payment first; an unpaid QR shows PAYMENT_REQUIRED.
6. Scan the QR on your phone. The `/ticket/<token>` webpage displays the **booking number, category, date, session, payment status, and validity**, not a blank page.
7. Staff sign in, verify the ticket, and click **Redeem entry once**. Scanning it again shows **ALREADY_USED**.

**Crucial:** Any local `192.168.x.x` or `10.x.x.x` server cannot work from arbitrary outside networks. To scan *anywhere* without shared Wi-Fi, deploy the app on a public HTTPS server with appropriate security and configure `--base-url https://YOUR_REAL_HOSTED_SITE`. This switch does not host the app by itself. A screenshot still works because the QR content stays the same.

## 3. Private staff and administrator setup

Stop the running app once, then use:

```bash
python app.py --setup-admin
python app.py --setup-staff
python app.py
```

Choose **your own** username and private password of at least 12 characters. There is no shared default password printed in the GUI. Staff can verify QR, confirm counter payment, redeem, see demo feeding schedules and add **fictional** animal care notes. Admins also have a role-protected bookings dashboard, audit trail and CSV export. Browser session tokens expire after 6 hours; restart requires sign-in.

## 4. What's in the project

| File / Folder | Purpose |
|---|---|
| `app.py` | Python HTTP server, routes, ticket page, LAN URL, Chrome launcher and authentication |
| `storage.py` | SQLite database, password hashes, booking/payment records, atomic redemption and care records |
| `models.py` | OOP: data classes, ABC payment types, inheritance, exception hierarchy, session policies |
| `static/index.html` | Website shell, navigation, header, footer, modal |
| `static/style.css` | Colourful responsive 3D-inspired illustrations, micro-animations and accessible controls |
| `static/content.js` | **REAL_PHOTOS**, wildlife facts, six tour steps, outside video sources and translations |
| `static/app.js` | Every UI route, button handlers, booking, payment tutorial, QR and admin screens |
| `static/assets/jungle_3d_illustration.png` | Original fictional rainforest illustration **not a photograph** |
| `static/assets/payment_tutorial.mp4` | Original silent captioned payment-video walkthrough; browser narration is separate |
| `static/assets/PHOTO_AND_VIDEO_CREDITS.txt` | Photo copyright credits and linked external media |
| `Semenggoh_Jupyter_Launcher.ipynb` | One-notebook launcher |
| `uml/` | A1 class, object, GUI, and payment/QR UML PDFs |
| `slides/` | Editable 40-slide teaching deck, printable PDF and preview montage |
| `tests/` | 12 complete HTTP tests + separately documented browser smoke test |

## 5. Change a real orangutan photo (student exercise)

The real Wikimedia photographs appear through their credited source links. To substitute a properly licensed photo you have saved:

1. Save it as `static/assets/orangutan_student_photo.jpg`.
2. Open `static/content.js` and find `REAL_PHOTOS` and the desired `id`, e.g. `'semenggoh-main'`.
3. Add `local:'orangutan_student_photo.jpg'` to that entry. Update its `author`, `license`, `source`, `title`, and `story` to accurately describe your photo.
4. Refresh Chrome (`Ctrl+Shift+R`). The `photoCard()` function in `static/app.js` automatically prefers a local image if `local` exists. Existing booking logic is unchanged.
5. To replace the **fictional** homepage illustration separately, update `.hero` background in `static/style.css` and keep the dark text overlay for legibility.

Never present an image from Sepilok, a zoo, or an illustration as an actual photograph of an individual at Semenggoh. The remote photo gallery requires internet access; when offline, image cards display a labelled fallback.

## 6. Real wildlife, videos and sound

The Wildlife tab links to actual Semenggoh photographs hosted at Wikimedia Commons, with photographer names and licence attribution. The Videos tab links to **real** Bornean orangutan footage from Danum Valley and Sepilok, with the correct locations labelled. A separate research clip demonstrates a recorded orangutan vocalisation (not claimed as from Semenggoh). The original payment tutorial MP4 is an **animated captioned explanation**, not actual financial processing footage; the interactive narrated walkthrough uses your browser's built-in speech voice.

English, Bahasa Melayu and Chinese navigation is implemented. The scientific paragraphs and many detailed explanations remain English teaching content (not full professionally reviewed three-language translation); this limitation must not be confused with a fully translated government website.

## 7. Wildlife accuracy

Sarawak Forestry Corporation: [Semenggoh Wildlife Centre](https://sfc.sarawak.gov.my/web/subpage/webpage_view/58). The centre dates to 1975, is known for the rehabilitation of orangutans and now focuses heavily on semi-wild orangutans and conservation education. Sightings are **never guaranteed**.

Published session windows: **08:00–10:00** with usual feeding **09:00–10:00**, and **14:00–16:00** with usual feeding **15:00–16:00**. The schedule, access rules and prices can change; verify with officials before visiting. The **demo ticket rates** currently illustrated in Python are not live or guaranteed official rates. Real Semenggoh ticketing is covered on the [Service Sarawak information page](https://service.sarawak.gov.my/web/web/home/sla_view/243/690/).

Google Maps destination is the coordinate geotag for a Wikimedia Commons photograph of the **visitor entrance area (1.400064, 110.324725)**, not a surveyed field boundary or internal wildlife path.

## 8. Tests

```bash
python -m unittest discover -s tests -v
```

Install optional test tools first: `python -m pip install -r requirements-test.txt`. These 12 tests cover actual HTTP booking without email, QR image content (decoded with OpenCV if installed), mobile landing pages, online-demo status, counter-payment approval, password-protected staff access, a future-dated ticket, one-time admission, private admin reporting, and invalid QR handling.

Browser screenshot test: `python tests/browser_smoke.py` (requires Playwright + Chromium). **The model's testing environment blocked Chromium navigation, so this specific browser test did not pass here.** The automated Python tests passed; actual phone Wi-Fi and Chrome rendering must be checked on your own device/network.

## 9. Production limitations / ethics

* Do not deploy without application security review. Real online payments require licensed gateways, HTTPS, encryption, privacy rules and authorised vendor integration.
* Private local network mode is suitable only on trusted Wi-Fi. The prototype lacks production controls for public internet exposure, financial reconciliation and formal visitor ID checks.
* Demo health checks are *fictional*, with no real orangutan profiles, veterinary data, or Ranger personal records.
* A QR screenshot is transferable; one-time redemption reduces duplicate entry but is not equivalent to a production identity-proofed admission system.
* Real wildlife videos/photos are credited; you must meet licence terms before publishing or redistributing derivatives.

## November 2026 — Forest Field Journal visual and workflow update

This edition adds a new forest-field-journal GUI, individual photo-led page layouts, an optional **demo ranger request** in checkout, and a new **Research Hub** with administrative review. It preserves the email-optional QR workflow and one-time redemption.

Read `docs/FOREST_FIELD_JOURNAL_EDITION.md` for complete instructions and accurate feature limitations. All prices and ranger approvals are fictional teaching examples. All actual research must follow the applicable permits and park permission processes. Live wildlife photos require internet access; the illustrated fallback is labelled as artwork.

## NEW · Immersive video + audible tour edition (November 2026)

- The Guided Tour includes a **locally playable narrated MP4** with a real AAC audio stream and six educational stops. The spoken voice is synthetic English narration; the film is an illustrated learning guide, **not footage of the actual site route**.
- The Videos page now has an interactive YouTube theatre featuring Bornean orangutans and a direct **Watch with sound on YouTube** link for videos that cannot be embedded. Some third-party footage is not filmed at Semenggoh; locations are labelled in the interface.
- Refreshed 3D-style visuals include deeper layered forest backdrops, theatrical frames, interactive video selection, responsive cards and reduced-motion support.
- To run using the familiar main file: `python main.py` (or `python main.py --local` if you are only using your computer), or open `START_WINDOWS_CHROME.bat` / `Semenggoh_Jupyter_Launcher.ipynb`. The original implementation remains `app.py`.
- For media instructions, source links and offline regeneration see `docs/VIDEO_AND_3D_UPGRADE.md`.

**Video playback** requires clicking Play, an unmuted device, and (for YouTube) internet access. Actual YouTube embed permissions and phone playback must be tested on your devices; all transactions and QR admissions are simulated.

