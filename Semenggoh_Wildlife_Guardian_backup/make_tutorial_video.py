"""Regenerate the payment tutorial with safer, clearer offline narrated audio.
See make_clear_videos.py for source captions, visual layout and speech processing.
"""
from make_clear_videos import generate, PAY
if __name__ == "__main__":
    generate("payment_tutorial.mp4", PAY, "payment")
