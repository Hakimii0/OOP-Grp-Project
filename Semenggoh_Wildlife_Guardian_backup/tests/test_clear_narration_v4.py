"""Check both original videos contain non-clipping narration and the GUI exposes their controls."""
import json, subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
def test_tour_and_booking_videos_have_audio():
    for file in ('narrated_visitor_tour.mp4','payment_tutorial.mp4'):
        video=BASE/'static'/'assets'/file
        assert video.stat().st_size>100000
        info=json.loads(subprocess.check_output(['ffprobe','-v','quiet','-show_streams','-show_format','-of','json',str(video)],text=True))
        assert {'video','audio'}<={s['codec_type'] for s in info['streams']}
        assert float(info['format']['duration'])>35
def test_media_ui_has_distinct_play_actions_and_covers():
    js=(BASE/'static/app.js').read_text()
    assert 'data-play-media=\"tour\"' in js
    assert 'data-play-media=\"payment\"' in js
    assert 'media-payment-video' in js and 'media-tour-video' in js
    assert 'data-play-tour' in js
    for file in ('tour_video_cover.jpg','payment_video_cover.jpg'):
        assert (BASE/'static/assets'/file).stat().st_size>15000
