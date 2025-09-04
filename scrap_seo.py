import os
import sys
import cloudscraper
import pandas as pd
import time
from bs4 import BeautifulSoup
from urllib.parse import urlparse

def get_seo_data(url):
    scraper = cloudscraper.create_scraper()
    
    page_name = 'N/A'
    page_slug = 'N/A'
    title = 'N/A'
    meta_description = 'N/A'
    canonical_url = 'N/A'
    robots_tag = 'N/A'
    status_code = 'N/A'
    
    try:
        # Ekstrak page slug dari URL
        parsed_url = urlparse(url)
        page_slug = parsed_url.path.strip('/') if parsed_url.path else 'N/A'
        
        # Gunakan allow_redirects=True untuk mengikuti redirect
        response = scraper.get(url, allow_redirects=True, timeout=15)
        status_code = response.status_code
        
        # Hanya proses jika respons sukses (status code 200)
        if status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
                        
            # Page Name (menggunakan Judul Halaman)
            if soup.title and soup.title.string:
                title = soup.title.string.strip()
                page_name = title
            
            # Meta Deskripsi
            meta_tag = soup.find('meta', attrs={'name': 'description'})
            if meta_tag and meta_tag.get('content'):
                meta_description = meta_tag['content'].strip()

            # URL Kanonikal
            canonical_element = soup.find('link', attrs={'rel': 'canonical'})
            if canonical_element and 'href' in canonical_element.attrs:
                canonical_url = canonical_element['href']
            
            # Tag Robots
            robots_element = soup.find('meta', attrs={'name': 'robots'})
            if robots_element and 'content' in robots_element.attrs:
                robots_tag = robots_element['content']
            
        elif status_code == 403:
            title = "Error 403"
            meta_description = "Akses ditolak, kemungkinan karena Cloudflare."
            
        else:
            title = f"Error {status_code}"
            meta_description = "Tidak dapat mengakses URL."
            
    except Exception as e:
        title = f"Error: {str(e)}"
        meta_description = f"Terjadi kesalahan saat meminta URL: {str(e)}"
        status_code = "N/A"

    return {
        "URL": url,
        "Status Code": status_code,
        "Page Name": page_name,
        "Page Slug": page_slug,
        "Title Tag": title,
        "Meta Description": meta_description,
        "Canonical URL": canonical_url,
        "Robots Tag": robots_tag
    }

# --- Main Script ---
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Penggunaan: python seo_scraper.py <input_file.txt>")
        sys.exit(1)

    input_file = sys.argv[1]

    if not os.path.exists(input_file):
        print(f"❌ Error: File '{input_file}' tidak ditemukan.")
        sys.exit(1)

    # Menyiapkan direktori dan nama file output
    output_dir = 'docs/results/'
    os.makedirs(output_dir, exist_ok=True)
    
    base_name = os.path.splitext(os.path.basename(input_file))[0]
    output_filename = f"{base_name}_results.csv"
    output_path = os.path.join(output_dir, output_filename)

    print(f"🚀 Memulai pengambilan data SEO lengkap dari '{input_file}'...")
    
    seo_data_list = []
    
    with open(input_file, 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip()]

    if not urls:
        print("⚠️ Tidak ada URL yang valid untuk diproses.")
        sys.exit(0)

    for index, url in enumerate(urls):
        if not url.startswith(('http://', 'https://')):
            print(f"⚠️ Melewati baris {index + 1}: URL tidak valid: '{url}'")
            continue
            
        print(f"🔎 Memproses URL {index + 1}/{len(urls)}: {url}")
        
        data = get_seo_data(url)
        seo_data_list.append(data)
        
        time.sleep(1) # Jeda untuk menghindari pemblokiran

    # Buat DataFrame dari daftar data dan simpan ke CSV
    if seo_data_list:
        df = pd.DataFrame(seo_data_list)
        df.to_csv(output_path, index=False)
        print(f"\n✅ Proses selesai. Data SEO telah disimpan ke '{output_path}'.")
    else:
        print("⚠️ Tidak ada data yang berhasil diambil.")