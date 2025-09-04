#!/bin/bash

# Pastikan FlareSolverr berjalan di port 8191
FLARESOLVERR_URL="http://localhost:8191/v1"

# Periksa apakah nama file diberikan sebagai argumen
if [[ -z "$1" ]]; then
  echo "Penggunaan: $0 <full_path_to_filename.csv>"
  exit 1
fi

FULL_PATH="$1"
INPUT_DIR=$(dirname "$FULL_PATH")
INPUT_FILE_NAME=$(basename "$FULL_PATH")
OUTPUT_FILE="$INPUT_DIR/updated_$INPUT_FILE_NAME"

# Periksa apakah file input ada
if [[ ! -f "$FULL_PATH" ]]; then
  echo "Error: File CSV tidak ditemukan di $FULL_PATH"
  exit 1
fi

# Buat file CSV baru dengan header yang diperbarui
echo "PAGE URL,EXPECTED STATUS,REDIRECT SET UP VIA,EXPECTED REDIRECT URL,ACTUAL STATUS,ACTUAL FINAL URL,REDIRECT BEHAVIOR SOURCE" > "$OUTPUT_FILE"

echo "Memproses $FULL_PATH..."

# Baca file CSV baris demi baris, lewati header
tail -n +2 "$FULL_PATH" | while IFS=, read -r page_url expected_status redirect_setup expected_redirect_url
do
  # Membersihkan spasi di awal/akhir dari variabel
  page_url=$(echo "$page_url" | xargs)
  expected_status=$(echo "$expected_status" | xargs)
  expected_redirect_url=$(echo "$expected_redirect_url" | xargs)

  echo "---------------------------------------------------"
  echo "Mengecek URL: $page_url"

  # Kirim permintaan ke FlareSolverr
  response=$(curl -s -X POST -H "Content-Type: application/json" -d "{\"cmd\": \"request.get\", \"url\": \"$page_url\", \"maxTimeout\": 60000}" "$FLARESOLVERR_URL")
  
  # Ekstrak data menggunakan jq
  http_code=$(echo "$response" | jq -r '.solution.status')
  final_url=$(echo "$response" | jq -r '.solution.url')
  server_header=$(echo "$response" | jq -r '.solution.headers.Server // "N/A"')

  if [[ -z "$server_header" || "$server_header" == "null" ]]; then
    server_header="N/A"
  fi

  echo "Status Aktual: $http_code"
  echo "URL Final Aktual: $final_url"
  echo "Sumber Perilaku Pengalihan: $server_header"

  # Tambahkan data baru ke file CSV output
  echo "\"$page_url\",\"$expected_status\",\"$redirect_setup\",\"$expected_redirect_url\",\"$http_code\",\"$final_url\",\"$server_header\"" >> "$OUTPUT_FILE"

  # Berikan umpan balik langsung di terminal
  if [[ "$http_code" -eq "$expected_status" ]]; then
    echo "Pengecekan Status: ✅ BERHASIL"
  else
    echo "Pengecekan Status: ❌ GAGAL - Diperkirakan $expected_status, didapat $http_code"
  fi

  # Logika tambahan untuk memvalidasi URL
  if [[ -n "$expected_redirect_url" ]]; then
    if [[ "$final_url" == "$expected_redirect_url" ]]; then
      echo "Pengecekan URL Pengalihan: ✅ BERHASIL"
    else
      echo "Pengecekan URL Pengalihan: ❌ GAGAL - Diperkirakan $expected_redirect_url, didapat $final_url"
    fi
  fi
  echo ""
done

echo "Proses selesai. File baru bernama 'updated_$INPUT_FILE_NAME' telah dibuat di direktori yang sama: $INPUT_DIR"