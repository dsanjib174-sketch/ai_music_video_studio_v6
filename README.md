# V6 Cartoon AI Music Studio

This version is a Cartoon/Anime music video workflow studio.

It can:
- Upload song and character photos
- Create Hero and Heroine character profiles
- Generate consistent scene prompts for Kling, Hailuo, PixVerse, Runway or Veo
- Build a 4-5 minute storyboard timeline
- Upload generated AI clips
- Prepare final assembly workflow

Important: V6 Option A does not create real AI animation by itself. It creates reusable character profiles, storyboard and prompts so the same character can be used in external AI video tools. Generated clips can then be uploaded back for final assembly in the next version.

Render settings:
Build Command: pip install -r requirements.txt
Start Command: gunicorn app:app --timeout 600 --workers 1 --threads 1
