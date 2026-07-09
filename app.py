import os
import uuid
from flask import Flask, request, jsonify, render_template
from supabase import create_client, Client

app = Flask(__name__)

# ── CONFIG (diambil dari Environment Variables) ──
SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_KEY"]      # pakai service_role key (server-side only!)
BUCKET_NAME  = os.environ.get("SUPABASE_BUCKET", "car-images")
TABLE_NAME   = "cars"

ALLOWED_EXT    = {'jpg', 'jpeg', 'png', 'webp', 'gif'}
MAX_FILE_BYTES = 10 * 1024 * 1024   # 10 MB

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# ── HELPERS ──
def allowed(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXT

def save_image(file_obj):
    """Upload gambar ke Supabase Storage, return public URL atau None."""
    if not file_obj or not file_obj.filename:
        return None
    if not allowed(file_obj.filename):
        return None

    ext      = file_obj.filename.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    content  = file_obj.read()

    if len(content) > MAX_FILE_BYTES:
        return None

    mime_map = {'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'png': 'image/png',
                'webp': 'image/webp', 'gif': 'image/gif'}

    supabase.storage.from_(BUCKET_NAME).upload(
        filename,
        content,
        {"content-type": mime_map.get(ext, "application/octet-stream")}
    )
    return supabase.storage.from_(BUCKET_NAME).get_public_url(filename)

def delete_image(img_url):
    """Hapus file lama dari Supabase Storage kalau ada."""
    if not img_url:
        return
    filename = img_url.rstrip('/').split('/')[-1]
    try:
        supabase.storage.from_(BUCKET_NAME).remove([filename])
    except Exception:
        pass  # gak apa-apa kalau filenya udah gak ada / gagal hapus

# ── ROUTES ──
@app.route('/')
def index():
    return render_template('index.html')

# GET all cars
@app.route('/api/cars', methods=['GET'])
def get_cars():
    res = supabase.table(TABLE_NAME).select("*").order("id", desc=True).execute()
    return jsonify(res.data)

# POST new car
@app.route('/api/cars', methods=['POST'])
def add_car():
    img_url = save_image(request.files.get('image'))

    try:
        year  = int(request.form.get('year',  0))
        price = int(request.form.get('price', 0))
        km    = int(request.form.get('km',    0))
    except (ValueError, TypeError):
        return jsonify({'error': 'year/price/km harus angka'}), 400

    car = {
        'name':   request.form.get('name',   '').strip(),
        'year':   year,
        'price':  price,
        'km':     km,
        'status': request.form.get('status', 'ready'),
        'color':  request.form.get('color',  '').strip(),
        'trans':  request.form.get('trans',  'Matik'),
        'img':    img_url or '',
    }
    res = supabase.table(TABLE_NAME).insert(car).execute()
    return jsonify(res.data[0]), 201

# PUT update car
@app.route('/api/cars/<int:car_id>', methods=['PUT'])
def update_car(car_id):
    existing = supabase.table(TABLE_NAME).select("*").eq("id", car_id).execute()
    if not existing.data:
        return jsonify({'error': 'Tidak ditemukan'}), 404
    car = existing.data[0]

    new_img = save_image(request.files.get('image'))
    if new_img:
        delete_image(car['img'])
        car['img'] = new_img

    try:
        car['year']  = int(request.form.get('year',  car['year']))
        car['price'] = int(request.form.get('price', car['price']))
        car['km']    = int(request.form.get('km',    car['km']))
    except (ValueError, TypeError):
        return jsonify({'error': 'year/price/km harus angka'}), 400

    car['name']   = request.form.get('name',   car['name']).strip()
    car['status'] = request.form.get('status', car['status'])
    car['color']  = request.form.get('color',  car['color']).strip()
    car['trans']  = request.form.get('trans',  car['trans'])

    update_payload = {k: v for k, v in car.items() if k != 'id'}
    res = supabase.table(TABLE_NAME).update(update_payload).eq("id", car_id).execute()
    return jsonify(res.data[0])

# DELETE car
@app.route('/api/cars/<int:car_id>', methods=['DELETE'])
def delete_car(car_id):
    existing = supabase.table(TABLE_NAME).select("*").eq("id", car_id).execute()
    if not existing.data:
        return jsonify({'error': 'Tidak ditemukan'}), 404

    delete_image(existing.data[0]['img'])
    supabase.table(TABLE_NAME).delete().eq("id", car_id).execute()
    return jsonify({'ok': True})

# ── RUN ──
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host='0.0.0.0', port=port)
