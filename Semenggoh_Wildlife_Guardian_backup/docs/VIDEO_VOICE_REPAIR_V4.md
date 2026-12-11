# Video voice repair — Semenggoh Wildlife Guardian V4

The narrated six-stop visitor tour and payment / booking tutorial now BOTH contain original spoken English narration and readable on-video captions.

## Cause of the old problem

The earlier tour was generated using `espeak -a 150` and measured at 0 dB peak, causing clipping and a distorted sound. The earlier payment tutorial had no audio stream and required a separate browser-voice narration button.

## Changes

- Regenerated both videos at 1280×720 with slow animated camera movement and larger, high-contrast step labels.
- Speech uses reduced output gain (`espeak -a 75`), low/high-pass filtering, light compression and a limiter, and is encoded to AAC 48 kHz stereo. Speech remains synthetic; it is not a human recording or an authentic orangutan sound.
- New tour (six steps): entrance, ranger advice, semi-wild animals, observation, photography, handbook. Video is **illustrated**, not real route footage.
- New payment tutorial (five steps): booking, payment choice, confirmation, QR saving, staff entry verification. This is an educational simulation; **no real funds move**.
- Both videos have Play with sound buttons and direct MP4 links. The project pauses other local videos / browser speech to avoid overlapping narration.
- YouTube wildlife theatre remains available; a YouTube publisher may restrict embeds, so the direct video-page link remains the fallback.

## Rebuild the videos

Run `python make_clear_videos.py` from the project root. It requires Pillow, NumPy, `ffmpeg`, and `espeak` to be available. Original source artwork is `static/assets/jungle_3d_illustration.png`. The new videos are stored in `static/assets/`.

## Check audio on a phone / Windows PC

Open Videos → press Play with sound on each embedded player. Check that the browser isn't muted and the device volume is raised. Verify that the payment tutorial speaks using its own track; do not play separate text narration simultaneously. If playback is blocked, choose Open full video.

## Audio levels (automated FFmpeg `volumedetect` check)

- Tour: approximately −6.5 dB maximum peak.
- Payment tutorial: approximately −8.7 dB maximum peak.

These peak results show headroom compared with the previous 0 dB peak, but subjective voice quality still depends on the device and offline synthesiser.
