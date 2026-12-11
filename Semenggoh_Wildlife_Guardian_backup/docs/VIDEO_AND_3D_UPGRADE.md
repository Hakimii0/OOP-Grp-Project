# Semenggoh Wildlife Guardian — 3D / YouTube / Sound Update

## New interactive features

- **Video Theatre**: selectable embedded player with three verified YouTube videos. A dedicated **Watch on YouTube** button opens the source if embedding is blocked, age gated, unavailable or the user's network restricts it. These are third-party videos hosted on YouTube; the application does not download or republish them.
- **Narrated Visitor Tour**: a locally playable MP4 in `static/assets/narrated_visitor_tour.mp4` with H.264 video + AAC sound. This is an illustrated educational overview, not the actual Semenggoh trail footage. Its English narration was synthesized offline; select **Play** and use your device volume control. A browser voice-narration button is also provided for each step (English, Malay or Chinese voices depend on what's installed).
- **3D-style interface**: layered panels, theatre-like video frames, immersive rainforest gradients, tactile controls, subtle animated depth effects and responsive styling. Animations honour the operating system's **Reduce Motion** setting.
- **Original payment tutorial**: kept as a captioned local MP4; use **Narrated payment steps** for interactive voice guidance. Online payment is simulated only.
- **Authentic wildlife audio**: a credited orangutan call remains linked to its scientific source in the external wildlife media section. The locally generated tour voice is NOT a genuine orangutan call.

## How to run

1. Install `pip install -r requirements.txt` once.
2. Run `python main.py` or double-click `START_WINDOWS_CHROME.bat` on Windows. `app.py` remains the application implementation.
3. For phone use, computer and phone must share a reachable trusted Wi-Fi and the server must remain running. Try `/connect` first.
4. Visit **Guided Tour** and click **Play narrated film**. Confirm your device is not muted.
5. Open **Videos** and choose a YouTube clip. Click directly in the embedded player to start; if it says unavailable, choose **Watch with sound on YouTube**.

## YouTube credits

- BBC Earth, *Will Hercules the Orangutan Learn to Climb?*: https://www.youtube.com/watch?v=bMGWle26EN0 — rescued orangutan in Borneo; not Semenggoh.
- Jack Alderton, *Face to Face w/ CROCS & Wild ORANGUTANS in Sarawak!*: https://www.youtube.com/watch?v=v9kPqJ-6P5Q&t=537s — actual Semenggoh portion starts at 8:57; earlier portions visit another attraction.
- Borneo Orangutan Survival, *Orangutan Babies: Hope Begins at Forest School*: https://www.youtube.com/watch?v=HKYfhTrpLAk — not filmed at Semenggoh.

## What testing can and cannot confirm

The existing backend suite checks simulated booking and QR functions. The `tests/test_media_upgrade.py` tests the media markup, URL structure and the MP4's audio/video streams. Live YouTube playback requires the publisher's embed permission and a connected browser and was **not verified** remotely. The automated browser environment may block local navigation; test the actual sound and phone UI on your own devices.

## Where students edit features

- Video playlist and media theatre: `static/app.js` -> `YOUTUBE_LIBRARY`, `cinema()`, `media()`.
- Written tour descriptions: `static/content.js` -> `STEPS`.
- Tour video source: `make_narrated_tour.py` (requires ffmpeg, espeak, Pillow and numpy to regenerate). A ready-made MP4 is already included, so this script is optional.
- 3D-style page layout: `static/field_journal.css` -> `SEMENGGOH VIDEO + DEPTH EDITION`.
- Real orangutan photography credits: `static/content.js` -> `REAL_PHOTOS` and `static/assets/PHOTO_AND_VIDEO_CREDITS.txt`.

No official ticketing or research permission is conferred by this demonstration application.
