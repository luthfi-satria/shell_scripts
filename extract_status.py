import pandas as pd
import re
import sys
import os
from urllib.parse import urlparse

def normalize_url(url):
    """
    Menormalisasi URL untuk perbandingan (menghapus skema, www, dan garis miring akhir).
    """
    url = url.replace("https://", "").replace("http://", "").replace("www.", "")
    if url.endswith('/'):
        url = url[:-1]
    return url

def extract_target_status(file_path):
    """
    Mengekstrak status kode dari URL target di dalam kolom 'ACTUAL REDIRECTION BEHAVIOUR'.
    """
    try:
        df = pd.read_csv(file_path)

        # Tambahkan kolom baru untuk menyimpan status kode
        df['TARGET URL STATUS'] = 'N/A'

        # Iterasi setiap baris
        for index, row in df.iterrows():
            source_url = str(row['PAGE URL RETRIEVED FROM BOOST DATABASE'])
            redirection_behaviour = str(row['ACTUAL REDIRECTION BEHAVIOUR'])

            # Lewati jika data tidak valid
            if pd.isna(source_url) or pd.isna(redirection_behaviour):
                continue
            
            # Pola regex untuk menemukan semua URL dan kode status
            # Menggunakan non-greedy '.*?' untuk mencocokkan URL
            matches = re.findall(r"(?:Redirect \d+: (.*?)\s\((\d{3})\)|Final URL: (.*?)\s\((\d{3})\))", redirection_behaviour)
            
            # Normalisasi URL sumber untuk perbandingan
            normalized_source_url = normalize_url(source_url)
            
            found_status = 'N/A'
            
            # Iterasi setiap kecocokan regex untuk menemukan URL target
            for match in matches:
                # Grup 1 atau 3 adalah URL, Grup 2 atau 4 adalah status code
                current_url = match[0] if match[0] else match[2]
                current_status = match[1] if match[1] else match[3]
                
                normalized_current_url = normalize_url(current_url)
                
                # Periksa apakah URL yang ditemukan cocok dengan URL sumber
                if normalized_current_url == normalized_source_url:
                    found_status = current_status
            
            # Simpan status kode terakhir yang cocok ke kolom baru
            df.loc[index, 'TARGET URL STATUS'] = found_status

        return df

    except FileNotFoundError:
        print(f"❌ Error: File '{file_path}' tidak ditemukan.")
        return None
    except Exception as e:
        print(f"Terjadi kesalahan: {e}")
        return None

# --- Main Program ---
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Penggunaan: python <nama_script.py> <input_file.csv>")
        sys.exit(1)

    input_file = sys.argv[1]

    if not os.path.exists(input_file):
        print(f"❌ Error: File '{input_file}' tidak ditemukan.")
        sys.exit(1)
    
    print(f"🚀 Memulai ekstraksi dari '{input_file}'...")

    updated_df = extract_target_status(input_file)

    if updated_df is not None:
        if not updated_df.empty:
            input_dir = os.path.dirname(input_file)
            base_name = os.path.splitext(os.path.basename(input_file))[0]
            output_file_name = f"updated_{base_name}.csv"
            output_path = os.path.join(input_dir, output_file_name)
            
            updated_df.to_csv(output_path, index=False)
            print(f"\n✅ Proses selesai. Data berhasil disimpan ke '{output_path}'.")
            
            print("\nBerikut adalah beberapa baris dari data yang diperbarui:")
            print(updated_df[['PAGE URL RETRIEVED FROM BOOST DATABASE', 'ACTUAL REDIRECTION BEHAVIOUR', 'TARGET URL STATUS']].head())
        else:
            print("⚠️ Tidak ada data yang memenuhi kriteria.")