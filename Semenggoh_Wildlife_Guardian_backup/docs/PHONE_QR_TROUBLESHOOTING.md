# Phone QR — troubleshooting guide

**What success looks like:** A QR code opened with a normal smartphone camera shows a web page headed **Semenggoh Wildlife Guardian** and the exact booking reference, ticket type, visit date, session, payment status and validity. This is a local classroom system and **cannot admit anyone to the real Semenggoh Nature Reserve**.

## Step A — make sure the computer is serving the app

Run `START_WINDOWS_CHROME.bat` or `python app.py` (the default is LAN mode, port 8767). Keep the terminal open. Use the link printed as **Phone website**. Do not scan a `127.0.0.1` QR from another phone because it refers to that phone itself.

## Step B — test the connection before booking

Open the **Tickets** tab, find **Phone Connection Test**, and scan the QR with your phone camera. The resulting page must say **Phone connected!**. If it does not, the issue is network reachability, not the QR-image generator.

### If the phone says **Cannot Reach**

- Verify computer and phone use the same **trusted Wi-Fi**, not mobile data and not a guest network that blocks devices from seeing each other.
- Keep the Python server running. Do not close the terminal.
- Locate your PC Wi-Fi IPv4 with `ipconfig` on Windows; restart with `python app.py --ip 192.168.x.y` where that is your actual PC IPv4.
- Windows Firewall must permit the Python server on **Private** networks.
- VPNs, school networks, router client isolation and hotspot limitations may block local access.
- Test the printed **Phone website** address by typing it manually in the phone browser. If that address fails, scanning any ticket QR using that same address must also fail.

To make it open on **unrelated networks**, deploy the project on real public HTTPS hosting, then set `--base-url https://your-real-host`. This is not automatic and requires a production security review.

## Step C — issue one admission QR

Use name, date and session; **email is not required**. Pay via online demo, which instantly changes status to `PAID_DEMO`, or select counter payment (`PENDING_COUNTER`). Every admission receives a separate QR code. Download/screenshot the QR image on the phone.

## Step D — staff verification

Staff scan the QR with the phone’s default Camera application; a ticket web page appears. They select **Staff verification / entry**, sign in, and press **Verify ticket** to see the complete booking details. They may record demo counter payment, and then press **Redeem entry once**. A second redemption returns `ALREADY_USED`.

## Why the QR may be invalid

| Display | Meaning | Correction |
|---|---|---|
| Cannot Reach | Phone cannot reach server | Complete connection-test steps |
| NOT_FOUND | QR token is not in the database | Use newly issued ticket QR from this project |
| PAYMENT_REQUIRED | Online demo not paid, or counter not confirmed | Follow appropriate payment workflow |
| NOT_YET_VALID | Visit date is in the future | Use ticket on matching visit date |
| EXPIRED | Visit date has passed | Do not use old ticket |
| ALREADY_USED | Entry already redeemed | A second check-in must be blocked |
| VALID | Paid and correct visit date | Staff can redeem once |

**Phone browser:** A QR code is a website link. Your operating system selects the browser; it cannot be forced to Chrome by the QR itself. Chrome-first launching is implemented for the host computer.
