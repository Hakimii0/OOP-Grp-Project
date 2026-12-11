# Semenggoh Wildlife Guardian — Forest Field Journal Edition

This is a **new page design and functional enhancement** of the Semenggoh Wildlife Guardian educational app. It is an independent classroom demonstration, not an official Semenggoh website or a real admissions, ranger-allocation, animal-research or payment system.

## Design changes

The homepage is now an editorial field journal rather than a typical dashboard: a real Semenggoh photograph occupies its cover, with a pinned second photo, paper-textured type, forest-colour gradients, stamp-style labels and subtle movement. The wildlife page uses a photo wall plus illustrated fact-sheet compositions. The ranger booking page uses a ticket desk layout; the research page uses a separate green field-science identity. Every interior page includes a credited real photograph in its header, and the guided stops each have their own photograph. Sound narration and earlier functional pages are retained. For reduced-motion users, unnecessary movement is disabled.

**Photographs:** source images load via Wikimedia Commons and require internet access. The photo title, author, license and link remain attached to each item in `static/content.js`. If they cannot load, the page shows a clearly labelled offline artistic fallback. The fallback is *not* a real Semenggoh photograph. No fictional orangutan is presented as an identifiable animal from the centre.

### How students replace a photo

1. Open `static/content.js` and locate the corresponding entry in `REAL_PHOTOS`.
2. Click the actual source page to check the photographer, license and the animal/location caption.
3. If you have permission to redistribute that photograph, save it as a JPG/WebP under `static/assets/` (don't use a file with no reuse permission).
4. In that item's entry, add `local:'your-image.jpg'` while keeping `author`, `license`, `file`, `title` and the original source reference.
5. Reload Chrome with Ctrl+Shift+R. Check the homepage, Wildlife, tour, and interior pages at desktop and phone sizes.

### Optional ranger-guided experience

At **Tickets → New booking**, leave the option unchecked for self-guided admission, or enable **Request a ranger-led experience**. It adds a clearly marked **illustrative RM40 per booking** to the classroom-demo total (not an official guide fee). The new booking stores `ranger_requested`, `ranger_fee_sen`, `ranger_status` and returns these to the ticket page, including the QR ticket details page. The initial status is **REQUESTED** (not confirmed). A configured staff/admin account can use **Admin → Requested ranger-led demos** to accept or decline it as a demo exercise. No actual ranger is allocated and staff must contact the official centre outside this prototype.

### Research Hub

The **Research Hub** page explains non-invasive work, conservation research, permits and ethics. A researcher may fill in their name, institution, email, theme, title and a limited-length project summary. The form creates a *classroom-only* reference and secret lookup token. Researchers can check the status, while only an administrator can read full applications and mark them under review or closed. There is no permit-granting action and no release of animal health or sensitive location information. Applications are stored in a local SQLite file; do not use real confidential research or personal identity data in this prototype.

In actual Sarawak research, official authorizations may be required. See [Sarawak Online Research Application System (SORAS)](https://soras.sarawak.gov.my/soras/welcome), [Sarawak Biodiversity Centre](https://www.sbc.org.my/programmes/biodiversity-governance/sarawak-online-research-application-system-soras) and [Forest Department Sarawak research guidance](https://forestry.sarawak.gov.my/web/subpage/webpage_view/1094). This demo does not submit any application to those agencies.

### QR tickets are unchanged

Every booked admission receives a unique QR that encodes `http://YOUR-SERVER/ticket/<token>` or the configured public HTTPS origin. A phone Camera app opens the responsive booking page. The ticket shows payment, date, session and ranger-request status; the **staff login** is needed for verification and one-time redemption. Staff must explicitly confirm counter payment. To use a phone on Wi-Fi, start the app in LAN mode, keep the server running, open **/connect** on the phone first, and ensure the Windows firewall permits connections. Another network cannot access a local computer unless the project is deployed to a real HTTPS address.

### Launch and test

```bash
python -m pip install -r requirements.txt
python app.py --setup-admin
python app.py --setup-staff
python app.py
```

On Windows, `START_WINDOWS_CHROME.bat` is also provided. Run `python -m pytest -q tests/test_end_to_end.py tests/test_new_features.py` for HTTP/QR and workflow coverage. Run `node tests/render_template_smoke.js` to render each page template without a browser. These automated tests do **not** prove that all external photos and audio work on your particular phone and browser.

## Source and accuracy notes

- Sarawak Forestry Corporation's [Semenggoh Wildlife Centre page](https://sfc.sarawak.gov.my/web/subpage/webpage_view/58) describes its semi-wild orangutans, conservation, research and visitor experience.
- Researcher permissions and official application steps: [SORAS](https://soras.sarawak.gov.my/soras/welcome), [Forest Department Sarawak](https://forestry.sarawak.gov.my/web/subpage/webpage_view/1094).
- Real Semenggoh orangutan photos are credited individually in `static/content.js` and `static/assets/PHOTO_AND_VIDEO_CREDITS.txt`; the app links to their Wikimedia Commons file pages. Please respect photo licenses.
- The old 40-slide workshop and A1 UML PDFs remain bundled for continuity. They describe the **initial project version** and **do not yet cover the two new workflows**; the source and this guide take precedence for ranger/research topics.
