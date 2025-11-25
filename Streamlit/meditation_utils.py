import os, textwrap
from env_loader import load_env

try:
    from openai import OpenAI
except Exception:
    OpenAI = None

load_env()

SCRIPT_5MIN = textwrap.dedent('''
Welcome. Find a comfortable position. Soften your gaze, or gently close your eyes.

We'll begin with grounding breaths. Inhale slowly through the nose, and exhale through the mouth.
Inhale, two, three, exhale, two, three. Keep breathing at your own calm pace.

Notice your body. Feet on the floor. Hips on the chair. Shoulders soft. Release the jaw. Unclench the hands. Let the belly be easy.

Bring attention to your breath. Imagine the air as a gentle tide entering and leaving. On each exhale, allow the body to settle one percent more.

Now scan from head to toe. Forehead smooth, eyes soft, cheeks relaxed, neck long, shoulders dropping, arms heavy, chest open, belly soft, hips grounding, legs relaxed, feet easy. If you meet any tension, greet it kindly and let it melt on the exhale.

If thoughts appear, that's okay. Notice them, and kindly escort your attention back to the breath. Each return is a small win.

Let's practice 4-7-8 breathing. Inhale for 4, hold for 7, exhale for 8.
Inhale, two, three, four, hold, two, three, four, five, six, seven, exhale, two, three, four, five, six, seven, eight.
Repeat at your own gentle rhythm. If you prefer, simply breathe naturally.

Now bring in a simple phrase. Inhale: "here". Exhale: "now". Here. Now. Here. Now.

If you like, place a hand on the chest or belly. Feel the warmth and steady movement beneath your palm. Offer yourself kindness: "May I be calm. May I be safe. May I meet this day with ease."

We'll begin to close. Deepen your next inhale, slow, complete exhale. Wiggle fingers and toes. Roll the shoulders. When you're ready, open your eyes.

Take a moment to notice how you feel. Carry this steadiness into whatever comes next.
''')

def generate_meditation_mp3(path: str = "meditation_5min.mp3", voice: str = "alloy") -> str:
    """Generate a ~5 min guided meditation MP3 using OpenAI TTS and return the file path.
    Requires OPENAI_API_KEY. If SDK isn't available, raises a RuntimeError.
    """
    if OpenAI is None:
        raise RuntimeError("OpenAI SDK not installed. Run: pip install openai>=1.40.0")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not found. Add it to your .env.")

    client = OpenAI()

    # Use plain text with natural pauses for slower pacing
    # The TTS will naturally pause at commas and periods
    resp = client.audio.speech.create(
        model="tts-1",
        voice=voice,
        input=SCRIPT_5MIN,
        response_format="mp3"
    )

    # Save to file
    with open(path, "wb") as f:
        f.write(resp.read())

    return path
