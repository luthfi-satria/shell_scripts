// Fungsi untuk menghapus trailing slash dari URL
function normalizeUrl(url) {
  // Memastikan URL adalah string dan memiliki panjang > 1
  if (typeof url !== "string" || url.length <= 1) {
    return url;
  }
  // Hapus slash di akhir jika ada, kecuali jika URL hanya slash
  if (url.endsWith("/") && url !== "/") {
    return url.slice(0, -1);
  }
  return url;
}

// --- Fungsi Utama untuk Mengumpulkan Data SEO ---
async function collectSeoData() {
  // === Masukkan daftar URL Anda di sini ===
  // Pastikan URL sudah diawali dengan protokol (https://)
  const urls = listdata();
  // ===========================================

  if (urls.length === 0) {
    console.error("Daftar URL kosong. Silakan masukkan URL.");
    return;
  }

  const results = [];
  const csvHeader = "URL,Title,Meta Description,Final Status Code\n";

  console.log(`🚀 Mulai memproses ${urls.length} URL...`);

  for (const rawUrl of urls) {
    const url = normalizeUrl(rawUrl); // Normalisasi URL
    let title = "N/A";
    let metaDescription = "N/A";
    let finalStatus = "N/A";

    try {
      console.log(`🔎 Memproses: ${url}`);

      // Permintaan menggunakan fetch() dengan User-Agent
      const response = await fetch(url, {
        method: "GET",
        redirect: "follow", // Fetch API mengikuti redirect secara default
        credentials: "omit",
      });

      finalStatus = response.status;

      if (finalStatus === 200) {
        const htmlText = await response.text();
        const parser = new DOMParser();
        const doc = parser.parseFromString(htmlText, "text/html");

        const titleElement = doc.querySelector("title");
        if (titleElement) {
          title = titleElement.textContent.trim();
        }

        const metaDescriptionElement = doc.querySelector(
          'meta[name="description"]'
        );
        if (metaDescriptionElement) {
          metaDescription = metaDescriptionElement
            .getAttribute("content")
            .trim();
        }
      } else {
        title = `Error ${finalStatus}`;
        metaDescription = `Tidak dapat mengakses URL.`;
      }
    } catch (error) {
      title = `Error: ${error.message}`;
      metaDescription = `Terjadi kesalahan saat meminta URL: ${error.message}`;
      finalStatus = "N/A";
    }

    results.push({ url, title, metaDescription, finalStatus });

    // Jeda 1 detik untuk menghindari rate-limiting
    await new Promise((resolve) => setTimeout(resolve, 1000));
  }

  // Mengunduh file CSV yang dihasilkan
  let csvString = csvHeader;
  results.forEach((row) => {
    // Menggunakan JSON.stringify untuk menangani string dengan koma atau kutipan
    const sanitizedUrl = JSON.stringify(row.url);
    const sanitizedTitle = JSON.stringify(row.title);
    const sanitizedDesc = JSON.stringify(row.metaDescription);

    csvString += `${sanitizedUrl},${sanitizedTitle},${sanitizedDesc},${row.finalStatus}\n`;
  });

  const blob = new Blob([csvString], { type: "text/csv;charset=utf-8;" });
  const link = document.createElement("a");
  if (link.download !== undefined) {
    const url = URL.createObjectURL(blob);
    link.setAttribute("href", url);
    link.setAttribute("download", "seo_results.csv");
    link.style.visibility = "hidden";
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  }

  console.log("✅ Proses selesai. File 'seo_results.csv' akan diunduh.");
}

function listdata() {
  return [
    "https://www.webjet.com.au",
    "https://www.webjet.com.au/flights",
    "https://www.webjet.com.au/flights/sydney/",
    "https://www.webjet.com.au/flights/brazil/",
    "https://www.webjet.com.au/flights/brisbane/sydney/",
    "https://www.webjet.com.au/flights/online-check-in/",
    "https://www.webjet.com.au/flights/international/",
    "https://www.webjet.com.au/flights/europe/",
    "https://www.webjet.com.au/flights/asia/",
    "https://www.webjet.com.au/flights/north-america/",
    "https://www.webjet.com.au/tours",
    "https://www.webjet.com.au/hotels/",
    "https://www.webjet.com.au/hotels/bundle-and-save/",
    "https://www.webjet.com.au/hotels/pay-later/",
    "https://www.webjet.com.au/hotels/bali/",
    "https://www.webjet.com.au/hotels/melbourne/",
    "https://www.webjet.com.au/hotels/gold-coast/",
    "https://www.webjet.com.au/hotels/fiji/",
    "https://www.webjet.com.au/hotels/sydney/",
    "https://www.webjet.com.au/packages/",
    "https://www.webjet.com.au/packages/packages-savings/",
    "https://www.webjet.com.au/packages/australia/adelaide/",
    "https://www.webjet.com.au/specials/domestic/",
    "https://www.webjet.com.au/specials/international/",
    "https://www.webjet.com.au/specials/business-class-airfares/",
    "https://www.webjet.com.au/support/",
    "https://www.webjet.com.au/airlines/domestic/",
    "https://www.webjet.com.au/airlines/international/",
    "https://www.webjet.com.au/deals/black-friday/",
    "https://www.webjet.com.au/deals/boxing-day/",
    "https://www.webjet.com.au/deals/travel-tuesday/",
    "https://www.webjet.com.au/deals/christmas/",
    "https://www.webjet.com.au/sale/expired/",
  ];
}
// Jalankan skrip
collectSeoData();
