# Sistem Prediksi Kualitas Air Kolam Ikan Lele

Proyek ini dibangun menggunakan **Machine Learning** dengan algoritma *Decision Tree Regression* dipadukan dengan **Flask Web Framework**. Sistem ini memprediksi berapa hari lagi air kolam masih layak digunakan sebelum perlu dikuras, berdasarkan parameter TDS (Total Dissolved Solids) dari pengguna dan rekaman pakan dari **Google Sheets API**.

## 📌 Struktur Folder
```text
skripsi/
│
├── dataset/
│   └── data_kolam.csv        # Berisi dataset dummy/contoh untuk training
├── models/
│   └── dt_model.joblib       # Model scikit-learn (.joblib) yang telah dilatih
├── app/
│   ├── static/
│   │   ├── css/style.css     # Desain UI (Vanilla CSS modern)
│   │   └── js/script.js      # Script untuk mengirim AJAX ke Flask
│   ├── templates/
│   │   └── index.html        # Antarmuka Dashboard utama
│   └── app.py                # Server backend Flask
├── train.py                  # Script untuk melatih dan mengekspor model ML
├── requirements.txt          # Daftar package Python
└── README.md                 # Dokumentasi proyek (file ini)
```

## 🚀 Cara Menjalankan Project (Local Development)

### 1. Install Dependencies
Buka Command Prompt atau Terminal di dalam folder `skripsi` (tempat file ini berada) lalu jalankan:
```bash
pip install -r requirements.txt
```

### 2. Melatih Model Machine Learning
Project ini memisahkan file training dan web-server. Sebelum menjalankan web, pastikan model dilatih terlebih dahulu:
```bash
python train.py
```
*Jika berhasil, script akan memuat dataset dan membuat file `.joblib` di dalam folder `models/`.*

### 3. Setup Google Sheets API (Opsional untuk Uji Coba)
Sistem ini menarik data secara real-time dari Google Spreadsheet. Jika Anda baru mencoba di sistem lokal, aplikasi **tetap bisa berjalan menggunakan Mock Data (Data Simulasi)** secara otomatis.

Jika Anda ingin menghubungkannya ke Spreadsheet sungguhan:
1. Pergi ke **Google Cloud Console**, buat Service Account baru.
2. Unduh kredensial dalam bentuk JSON dan simpan tepat di folder utama proyek dengan nama `credentials.json`.
3. Buat file baru di Google Drive dengan nama `Log_Kolam_Lele` (sesuai setting `app/app.py`).
4. Bagikan *sheet* tersebut *(share)* ke email Service Account Anda.

**Format Spreadsheet yang digunakan:**
Terdapat 3 buah Kolom pada Sheet 1.
| Tanggal | Aktivitas | JumlahPakan |
| :--- | :--- | :--- |
| 2026-05-01 | Kuras | 0 |
| 2026-05-02 | Pakan | 2.5 |
| 2026-05-03 | Pakan | 3.0 |

*Keterangan:* `Tanggal` dengan format `YYYY-MM-DD`. `Aktivitas` pilihannya adalah "Kuras" atau "Pakan".

### 4. Menjalankan Flask Server
Jalankan perintah ini:
```bash
python app/app.py
```
Buka web browser dan akses [http://127.0.0.1:5000](http://127.0.0.1:5000). Ketikkan nilai TDS pada form dan klik Prediksi.

## ⚙️ Cara Training Ulang Model
Jika Anda memiliki dataset terbaru, Anda bisa melakukan update model tanpa harus mengubah kode Flask:
1. Buka folder `dataset/` dan *replace* file `data_kolam.csv` dengan dataset yang baru (pastikan susunan kolom `TDS,TotalPakan,HariSejakKuras,SisaHari` tetap sama).
2. Jalankan kembali script training di terminal: `python train.py`
3. File model `dt_model.joblib` yang lama akan terganti otomatis.
4. Restart program flask (`Ctrl+C` lalu `python app/app.py` lagi).

## 💡 Penjelasan Endpoint API
Aplikasi Web berinteraksi dengan Flask via REST API Endpoint POST ke `/predict`.
1. Frontend Javascript (`app/static/js/script.js`) membaca input teks TDS dan membungkusnya dalam format JSON `{tds: 450}`.
2. Form Frontend mengirim JSON tersebut ke server Backend Python (`/predict`) via Fetch API.
3. Server Flask menerima request `tds`, memanggil Google Sheet (membuat TotalPakan & HariSejakKuras), lalu mengumpankan input ini semua ke Model Decision Tree.
4. Terakhir, Flask membalas dengan respon JSON yang telah diparsing dan dirapikan kembali ke Javascript Frontend untuk ditampilkan.
