import os
import json
import datetime
from flask import Flask, render_template, request, jsonify
import joblib
import pandas as pd

app = Flask(__name__)

# Menentukan path absolut untuk mencari model (naik 1 level dari app, masuk ke models)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'models', 'dt_model.joblib')
HISTORY_PATH = os.path.join(BASE_DIR, 'models', 'history.json')
MAX_HISTORY = 3  # Simpan maksimal 3 rekomendasi terakhir

# Inisialisasi model secara global agar tidak me-load ulang setiap kali ada request
try:
    model = joblib.load(MODEL_PATH)
    print("Model Machine Learning berhasil diload.")
except Exception as e:
    print(f"Error memuat model: {e}. Pastikan Anda telah menjalankan train.py")
    model = None

def get_google_sheet_data():
    """
    Fungsi ini membaca data "Tanggal Kuras" langsung dari URL Google Sheets (Public) Anda 
    menggunakan Pandas, tanpa perlu ribet setting credentials.json!
    """
    try:
        # Link export CSV langsung dari sheet "Management AIr"
        url = "https://docs.google.com/spreadsheets/d/12-L2Fy9LrWEV2ADKRiRazia0cMHckjUD77IrqllmVGk/gviz/tq?tqx=out:csv&sheet=Management%20AIr"
        df = pd.read_csv(url)
        
        # Bersihkan data (buang baris kosong)
        df = df.dropna(subset=['Tanggal Kuras'])
        
        # Filter (Opsional): Ambil baris khusus Ikan Lele, jika kosong ambil saja data paling bawah
        df_lele = df[df['Ikan'].str.contains('Lele', case=False, na=False)]
        if not df_lele.empty:
            last_row = df_lele.iloc[-1]
        else:
            last_row = df.iloc[-1]

        # Mengambil nilai format string pada sel Tanggal Kuras
        tgl_kuras_str = last_row['Tanggal Kuras']
        
        # Konversi string format Hari/Bulan/Tahun (DD/MM/YYYY) menjadi format Tanggal Python
        kuras_date = datetime.datetime.strptime(tgl_kuras_str, "%d/%m/%Y").date()
        hari_ini = datetime.date.today()
        
        # RUMUS: Hari ini - Tanggal Kuras
        hari_sejak_kuras = (hari_ini - kuras_date).days
        
        return {
            # Kita gunakan max(0, X) agar jika secara aneh data di masa depan (mines), akan dialiaskan ke 0
            "HariSejakKuras": max(0, hari_sejak_kuras) 
        }
        
    except Exception as e:
        print("Error mengakses Google Sheets:", e)
        # Fallback (Data Aman) jika PC tidak ada koneksi internet
        return {"HariSejakKuras": 0}

def load_history():
    """Membaca data histori prediksi dari file JSON."""
    try:
        if os.path.exists(HISTORY_PATH):
            with open(HISTORY_PATH, 'r') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error membaca histori: {e}")
    return []

def save_history(entry):
    """Menyimpan 1 entri prediksi baru ke histori (maksimal 3 terakhir)."""
    history = load_history()
    history.insert(0, entry)        # Sisipkan di posisi paling atas
    history = history[:MAX_HISTORY]  # Potong agar maksimal 3
    try:
        with open(HISTORY_PATH, 'w') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Error menyimpan histori: {e}")


# ============ ROUTES ============

@app.route('/')
def home():
    """Halaman Beranda — Landing page utama."""
    return render_template('index.html')

@app.route('/tentang')
def tentang():
    """Halaman Tentang Sistem — Latar belakang, tujuan, metodologi."""
    return render_template('tentang.html')

@app.route('/alat')
def alat():
    """Halaman Alat & Parameter — Penjelasan TDS Meter dan parameter kualitas air."""
    return render_template('alat.html')

@app.route('/prediksi')
def prediksi():
    """Halaman Prediksi — Form input dan hasil prediksi kualitas air."""
    return render_template('prediksi.html')

@app.route('/predict', methods=['POST'])
def predict():
    """Endpoint REST API yang dipanggil dari frontend menggunakan AJAX Fetch."""
    # Handle apabila model belum ditraining
    if not model:
        return jsonify({"error": "Model Machine Learning belum diload. Silakan jalankan 'python train.py' terlebih dahulu."}), 500

    try:
        # Mengambil input JSON dari request frontend
        data = request.get_json()
        tds_input = float(data.get('tds', 0))
        pakan_input = float(data.get('pakan', 0))
        
        # Mengekstrak data dinamis dari Google Sheets (durasi kuras)
        sheet_data = get_google_sheet_data()
        hari_sejak_kuras = int(sheet_data['HariSejakKuras'])

        # Penting: Urutan fitur array harus sama percis saat model ditraining
        # Fitur Input: [TDS, PemberianPakan, HariSejakKuras]
        features = pd.DataFrame(
            [[tds_input, pakan_input, hari_sejak_kuras]], 
            columns=['TDS', 'PemberianPakan', 'HariSejakKuras']
        )
        
        # Menjalankan algoritma cerdas (Decision Tree Regression) untuk memprediksi
        prediction = model.predict(features)[0]
        
        # Parsing logika: jika hasil prediksi negatif, ubah ke 0 hari. Dibulatkan ke integer terdekat.
        prediction_rounded = max(0, int(round(prediction))) 
        
        # Output Akhir Sesuai Kebutuhan User
        pesan_akhir = f"Air diperkirakan masih layak selama {prediction_rounded} hari lagi sebelum perlu dilakukan pengurasan."
        
        # Simpan ke histori rekomendasi
        entry = {
            "tanggal": datetime.date.today().strftime("%d/%m/%Y"),
            "tds": tds_input,
            "pakan": pakan_input,
            "hari_sejak_kuras": hari_sejak_kuras,
            "prediksi_hari": prediction_rounded,
            "pesan": pesan_akhir
        }
        save_history(entry)
        
        # Kirim respons ke frontend dengan data yang rapi
        return jsonify({
            "tds": tds_input,
            "pemberian_pakan": pakan_input,
            "hari_sejak_kuras": hari_sejak_kuras,
            "prediksi_hari": prediction_rounded,
            "pesan": pesan_akhir
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/history', methods=['GET'])
def get_history():
    """Endpoint untuk mengambil data histori rekomendasi terakhir."""
    history = load_history()
    return jsonify(history)

if __name__ == '__main__':
    # Memulai server (Development Server).
    app.run(debug=True, port=5000)
