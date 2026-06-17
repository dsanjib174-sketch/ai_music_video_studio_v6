import os, json, uuid
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, 'uploads')
CHAR_DIR = os.path.join(BASE_DIR, 'characters')
STORY_DIR = os.path.join(BASE_DIR, 'storyboards')
CLIP_DIR = os.path.join(BASE_DIR, 'clips')
for d in [UPLOAD_DIR, CHAR_DIR, STORY_DIR, CLIP_DIR]: os.makedirs(d, exist_ok=True)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 300 * 1024 * 1024

LOCATIONS = ['New York Times Square','Paris Eiffel Tower','Swiss Alps','Venice Gondola','Dubai Burj Khalifa','Maldives Sunset Beach']

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/create-project', methods=['POST'])
def create_project():
    project_id = 'MV-' + datetime.now().strftime('%Y%m%d') + '-' + uuid.uuid4().hex[:5].upper()
    song = request.files.get('song')
    photos = request.files.getlist('photos')
    style = request.form.get('style','3D Cartoon')
    heroine = request.form.get('heroine','Bengali Romantic Heroine')
    duration = request.form.get('duration','04:30')

    project_dir = os.path.join(UPLOAD_DIR, project_id)
    os.makedirs(project_dir, exist_ok=True)
    song_name = ''
    if song:
        song_name = secure_filename(song.filename)
        song.save(os.path.join(project_dir, song_name))
    saved_photos = []
    for p in photos:
        if p and p.filename:
            fn = secure_filename(p.filename)
            p.save(os.path.join(project_dir, fn))
            saved_photos.append(fn)

    hero_id = 'SANJIB_001'
    heroine_id = 'OGO_SUNDORI_001'
    character_profile = {
        'project_id': project_id,
        'hero_id': hero_id,
        'hero_description': 'Same 3D cartoon male lead based on uploaded reference photos. Keep face shape, hairstyle, eyes, smile, age and body type consistent in every scene.',
        'heroine_id': heroine_id,
        'heroine_description': heroine + ', graceful, romantic, expressive, same face and outfit style throughout all scenes.',
        'style': style,
        'photos': saved_photos,
        'created_at': datetime.now().isoformat()
    }
    with open(os.path.join(CHAR_DIR, project_id + '_characters.json'), 'w') as f:
        json.dump(character_profile, f, indent=2)

    storyboard = make_storyboard(project_id, style, hero_id, heroine_id, duration)
    with open(os.path.join(STORY_DIR, project_id + '_storyboard.json'), 'w') as f:
        json.dump(storyboard, f, indent=2)

    return jsonify({'success': True, 'project_id': project_id, 'characters': character_profile, 'storyboard': storyboard})

def make_storyboard(project_id, style, hero_id, heroine_id, duration):
    blocks = [
        ('00:00','00:20','Sunset Beach Intro','Hero walks alone, song starts, emotional close-up.'),
        ('00:20','01:00','New York Times Square','Hero sees heroine in neon lights, eye contact, romantic slow motion.'),
        ('01:00','01:40','Paris Eiffel Tower','Couple walks at golden hour, singing and soft romance.'),
        ('01:40','02:20','Swiss Alps','Mountain dance, train view, emotional connection.'),
        ('02:20','03:00','Venice Gondola','Gondola ride, romantic duet and close-up expressions.'),
        ('03:00','03:50','Dubai Burj Khalifa','Luxury city night, fountain dance, dream montage.'),
        ('03:50','04:30','Maldives Sunset Beach','Final romantic confession, ocean sunset, fade out.')
    ]
    scenes=[]
    for i,(start,end,loc,action) in enumerate(blocks,1):
        prompt = f"""Create a {style} cinematic music video clip. Use the exact same characters in every scene. Hero character ID: {hero_id}. Heroine character ID: {heroine_id}. Keep both characters consistent: same face, hairstyle, body, age, outfit color theme and expressions. Location: {loc}. Action: {action} Romantic Bengali music video mood, smooth camera movement, cinematic lighting, high quality animation, 16:9, no text, no watermark."""
        scenes.append({'scene_no':i,'start':start,'end':end,'location':loc,'action':action,'prompt':prompt})
    return {'project_id': project_id, 'target_duration': duration, 'scenes': scenes}

@app.route('/download-storyboard/<project_id>')
def download_storyboard(project_id):
    return send_from_directory(STORY_DIR, project_id + '_storyboard.json', as_attachment=True)

@app.route('/download-characters/<project_id>')
def download_characters(project_id):
    return send_from_directory(CHAR_DIR, project_id + '_characters.json', as_attachment=True)

@app.route('/upload-clips', methods=['POST'])
def upload_clips():
    project_id = request.form.get('project_id','NO_PROJECT')
    files = request.files.getlist('clips')
    project_clip_dir = os.path.join(CLIP_DIR, project_id)
    os.makedirs(project_clip_dir, exist_ok=True)
    saved=[]
    for f in files:
        if f and f.filename:
            fn=secure_filename(f.filename)
            f.save(os.path.join(project_clip_dir, fn))
            saved.append(fn)
    return jsonify({'success': True, 'saved_clips': saved, 'message': 'Clips uploaded. Final FFmpeg assembly can be added in V6.1.'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT',5000)), debug=True)
