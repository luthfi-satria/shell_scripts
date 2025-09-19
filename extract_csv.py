import pandas as pd
import re
import sys
import os

def extract_status_code(file_path):
    """
    Mengekstrak kode status dari URL yang cocok di kolom F dan menyimpannya di kolom baru.
    """
    try:
        # Membaca file CSV
        df = pd.read_csv(file_path)

        # Mengganti nama kolom untuk memudahkan akses
        df.columns = [
            "PAGE URL", "STATUS RETRIEVED FROM BOOST DATABASE", "STATUS OF THE URL", "REDIRECT RETRIEVED FROM BOOST DATABASE",
            "REDIRECT URL RETRIEVED FROM BOOST DATABASE", "ACTUAL REDIRECTION BEHAVIOUR",
            "REMARK", "ACTUAL FINAL STATUS"
        ]

        # Tambahkan kolom baru untuk menyimpan status kode yang diekstrak
        df['STATUS OF THE URL'] = 'N/A'

        # Iterasi setiap baris
        for index, row in df.iterrows():
            redirect_url = str(row['REDIRECT URL RETRIEVED FROM BOOST DATABASE'])
            actual_behaviour = str(row['ACTUAL REDIRECTION BEHAVIOUR'])

            # Periksa apakah URL redirect ada di dalam string behaviour
            if redirect_url != 'nan' and redirect_url in actual_behaviour:
                # Gunakan regex untuk menemukan kode status yang terkait dengan URL tersebut
                # Pola regex mencari URL dan kode status 3 digit yang dikelilingi tanda kurung
                pattern = f"({re.escape(redirect_url)} \\((\\d{{3}})\\))"
                match = re.search(pattern, actual_behaviour)

                if match:
                    # Ambil kode status dari grup kedua
                    status_code = match.group(2)
                    df.loc[index, 'STATUS OF THE URL'] = status_code

        return df

    except FileNotFoundError:
        print(f"Error: File '{file_path}' tidak ditemukan.")
        return None
    except Exception as e:
        print(f"Something error occured: {e}")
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

    # Dapatkan baris yang sudah diperbarui
    updated_df = extract_status_code(input_file)

    if updated_df is not None:
        if not updated_df.empty:
            # Dapatkan direktori input file
            input_dir = os.path.dirname(input_file)
            base_name = os.path.splitext(os.path.basename(input_file))[0]
            output_file_name = f"updated_{base_name}.csv"
            
            # Gabungkan direktori input dengan nama file output
            output_path = os.path.join(input_dir, output_file_name)

            # Simpan hasilnya ke file CSV baru di direktori yang sama
            updated_df.to_csv(output_path, index=False)
            print(f"\n✅ Proses selesai. Data berhasil disimpan ke '{output_path}'.")
            
            # Tampilkan beberapa baris pertama untuk verifikasi
            print("\nBerikut adalah beberapa baris dari data yang diperbarui:")
            print(updated_df[['REDIRECT URL RETRIEVED FROM BOOST DATABASE', 'ACTUAL REDIRECTION BEHAVIOUR', 'STATUS OF THE URL']].head())
        else:
            print("⚠️ Tidak ada baris yang memenuhi kriteria.")