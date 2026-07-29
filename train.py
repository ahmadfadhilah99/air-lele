import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import os

# Menentukan path absolut agar tidak terjadi error saat script dijalankan dari direktori berbeda
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, 'dataset', 'data_mayfarm.csv')
MODEL_DIR = os.path.join(BASE_DIR, 'models')
MODEL_PATH = os.path.join(MODEL_DIR, 'dt_model.joblib')

def train_model():
    print("Membaca dataset...")
    try:
        df = pd.read_csv(DATASET_PATH)
    except FileNotFoundError:
        print(f"Error: Dataset tidak ditemukan di {DATASET_PATH}")
        return

    print(f"Total data: {len(df)} baris\n")

    # Memisahkan fitur (X) dan target (Y)
    # Fitur: TDS, PemberianPakan, HariSejakKuras
    X = df[['TDS', 'PemberianPakan', 'HariSejakKuras']]
    
    # Target: SisaHari
    y = df['SisaHari']

    # Membagi dataset menjadi data latih (80%) dan data uji (20%)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"Data Latih : {len(X_train)} baris")
    print(f"Data Uji   : {len(X_test)} baris\n")

    print("Melatih model Decision Tree Regressor...")
    # Inisialisasi model Decision Tree
    # random_state digunakan agar hasil training bisa direproduksi
    model = DecisionTreeRegressor(max_depth=5, random_state=42)
    
    # Melatih model dengan data latih
    model.fit(X_train, y_train)

    # ============ EVALUASI MODEL ============
    # Melakukan prediksi pada data uji
    y_pred = model.predict(X_test)

    # Menghitung metrik evaluasi regresi
    mae = mean_absolute_error(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, y_pred)

    print("=" * 45)
    print("       HASIL EVALUASI MODEL")
    print("=" * 45)
    print(f"  Mean Absolute Error  (MAE)  : {mae:.4f}")
    print(f"  Mean Squared Error   (MSE)  : {mse:.4f}")
    print(f"  Root Mean Squared Error (RMSE): {rmse:.4f}")
    print(f"  R-Squared Score      (R²)   : {r2:.4f}")
    print("=" * 45)
    # Melatih ulang model dengan SELURUH data agar model final lebih optimal
    print("\nMelatih ulang model dengan seluruh dataset untuk model final...")
    model.fit(X, y)

    # Memastikan direktori target model tersedia
    if not os.path.exists(MODEL_DIR):
        os.makedirs(MODEL_DIR)

    # Menyimpan model final
    print(f"Menyimpan model ke {MODEL_PATH}...")
    joblib.dump(model, MODEL_PATH)
    print("Proses training selesai! Model berhasil disimpan.")

if __name__ == "__main__":
    train_model()

