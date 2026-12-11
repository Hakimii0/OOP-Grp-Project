# Complete project structure and requirement map

## Visitor flow
1. Chrome launcher opens the colourful 3D-inspired homepage.
2. Wildlife page presents actual credited orangutan photographs, dietary and behavioural information, browser narration and sources.
3. Tour page offers 6 step-by-step guided learning stops and progress controls.
4. Visitor uses real GPS Google Maps link near Semenggoh visitor entrance.
5. Visitor books with name only (no compulsory email), date, session, ticket type and quantity.
6. Choose simulated online or counter payment. Online demo completes with explicit confirmation. Counter remains pending until approved by staff.
7. Each admission has a unique QR URL, displayable on phone and savable as PNG or screenshot.
8. Staff scans using phone's regular QR app -> ticket info page -> protected staff login and verification.
9. When payment, date and availability are valid, staff redeems ticket once. Repeat shows already used.
10. Handbook includes chapter navigation, narration, conservation quiz and a paid-demo personal booking summary.

## Staff and admin flow
- Protected username/password set up privately via terminal, not publicly printed.
- Staff verify, confirm counter-paid status, redeem, view example feeding windows, add fictional health checks.
- Admin additionally views bookings, audit records and CSV export.

## Scope boundaries
- Official visitor information sourced from Sarawak Forestry Corporation and government ticketing pages.
- No live animal names, real clinical data, official availability or financial gateway connected.
- Real orangutan videos are linked externally and labelled by location. Original animated video explains payment steps.
- Multilingual navigation: English, Malay, Chinese; scientific content principally in English.
- QR opens a real local webpage only when the mobile device can reach the running computer. For arbitrary public phone access, deploy to HTTPS.

## UML
A1 PDF page 1: Python classes and inheritance arrows.
A1 PDF page 2: Object instances and SQLite record examples.
A1 PDF page 3: Visitor, wildlife, staff, admin GUI flow.
A1 PDF page 4: Abstract payments + booking/QR payment paths.

## 40 slides
Slides 1–30: launch, system flow, photos, wildlife, tours, payment, phone scanning, staff/admin and handbook.
Slides 31–40: Python OOP R1–R10 with file paths, examples and student checks.
