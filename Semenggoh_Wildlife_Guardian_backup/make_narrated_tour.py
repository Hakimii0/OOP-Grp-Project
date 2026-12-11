"""Regenerate the tour with safer, clearer offline narrated audio.
See make_clear_videos.py for source captions, visual layout and speech processing.
"""
from make_clear_videos import generate, TOUR
if __name__ == "__main__":
    generate("narrated_visitor_tour.mp4", TOUR, "tour")
