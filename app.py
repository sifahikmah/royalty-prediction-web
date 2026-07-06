# Impor library Flask 
# Modul render_template berfungsi untuk menampilkan halaman HTML, sedangkan request digunakan untuk menerima data yang dikirimkan  melalui formulir dari pengguna
from flask import Flask, render_template, request

import joblib
import pandas as pd
import re

# Membusat aplikasi Flask
# Objek ini berfungsi sebagai inti dari aplikasi yang akan menangani proses routing pengelolaan permintaan (request), serta pengiriman repons (response) kepada pengguna.
# Parameter __name__ digunakan agar Flask mengenali lokasi aplikasi sehingga proses pemanggilan HTML, file CSS, gambar, serta aset statis lainnya daapat dilakukan secara otomatis.
app = Flask(__name__)

# Memuat model RF
model = joblib.load("model_rf_final.pkl")

# Route halaman utama
@app.route('/', methods=['GET', 'POST'])
# Fungsi yang dijalankan ketika route tsb diakses
def home(): 

    # Variabel untuk menyimpan input dan hasil prediksi
    title = ""
    asset_type = ""
    prediction = None
    title_length=0
    word_count=0
    unique_word_count=0
    error_message = None

    # Jika tombol prediksi ditekan
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        asset_type = request.form.get("asset_type")

        # VALIDASI INPUT
        # 1. Judul tidak boleh kosong
        if not title:
            error_message = "Judul aset tidak boleh kosong."

        # 2. Tipe aset harus dipilih
        elif not asset_type:
            error_message = "Silakan pilih tipe aset terlebih dahulu."

        # 3. Judul harus mengandung huruf
        elif not re.search(r"[A-Za-z]", title):
            error_message = (
                "Judul tidak valid. Judul harus mengandung minimal satu huruf."
            )

        # 4. Menolak judul yang hanya terdiri dari satu huruf
        elif re.fullmatch(r"[A-Za-z]", title):
            error_message = (
                "Judul terlalu pendek. Masukkan judul aset yang lebih representatif."
            )

        # 5. Membatasi panjang input agar tetap wajar
        elif len(title) > 500:
            error_message = (
                "Judul terlalu panjang. Maksimal 500 karakter."
            )

        # 6. Menolak satu karakter yang diulang terus-menerus
        elif re.fullmatch(r"([A-Za-z])\1{4,}", title):
            error_message = (
                "Judul tidak valid. Hindari penggunaan satu karakter yang diulang secara berlebihan."
            )

        # PROSES PREDIKSI
        else:

            # Feature Engineering
            title_length = len(title)
            word_count = len(title.split())
            unique_word_count = len(set(title.split()))

            # Membentuk DataFrame sesuai format data pelatihan
            input_data = pd.DataFrame({
                "Judul": [title],
                "Tipe": [asset_type],
                "Title_Length": [title_length],
                "Word_Count": [word_count],
                "Unique_Word_Count": [unique_word_count]
            })

            try:
                pred = model.predict(input_data)
                prediction = round(float(pred[0]), 3)

            except Exception:
                error_message = (
                    "Gagal memproses prediksi. Silakan coba kembali."
                )

    # Mengirim data ke HTML
    return render_template(
        'index.html',
        title=title,
        asset_type=asset_type,
        prediction=prediction,
        title_length=title_length,
        word_count=word_count,
        unique_word_count=unique_word_count,
        error_message=error_message
    )

# Menjalankan aplikasi hanya jika file ini dieksekusi langsung
if __name__ == '__main__':
    # Menjalankan server Flask dalam mode pengembangan (debug)
    # host="0.0.0.0" agar aplikasi dapat diakses dari luar localhost
    # port=5000 merupakan port default saat pengujian lokal
    # debug=True digunakan selama tahap pengembangan
    app.run(host="0.0.0.0", port=5000, debug=True)