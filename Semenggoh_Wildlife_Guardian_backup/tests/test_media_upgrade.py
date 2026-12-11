"""Media and narrated video regression checks — does not assert third-party video can embed."""
import json, subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]

def test_local_tour_mp4_has_audio_and_video():
    f=BASE/'static/assets/narrated_visitor_tour.mp4'
    assert f.exists() and f.stat().st_size>100000
    p=subprocess.run(['ffprobe','-v','quiet','-print_format','json','-show_streams',str(f)],capture_output=True,text=True,check=True)
    codecs={x.get('codec_type') for x in json.loads(p.stdout)['streams']}
    assert {'audio','video'}<=codecs

def test_youtube_player_has_real_links_and_fallback():
    js=(BASE/'static/app.js').read_text()
    for id in ('bMGWle26EN0','v9kPqJ-6P5Q','HKYfhTrpLAk'):
        assert id in js
    assert 'youtube-nocookie.com/embed/' in js
    assert 'Watch with sound on YouTube' in js
    assert 'data-video-select=' in js

def test_tour_video_and_responsive_3d_are_wired():
    js=(BASE/'static/app.js').read_text()
    css=(BASE/'static/field_journal.css').read_text()
    assert 'narrated_visitor_tour.mp4' in js
    assert 'id=\"tour-video\"' in js
    assert 'data-play-tour' in js
    assert '.cinema-stage' in css and '.tour-cinema-player' in css
    assert 'prefers-reduced-motion:reduce' in css

def test_new_mainfile_launch():
    assert (BASE/'main.py').exists()
    assert 'main.py' in (BASE/'START_WINDOWS_CHROME.bat').read_text()
