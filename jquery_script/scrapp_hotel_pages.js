$(document).ready(function () {
  let allHotelData = [];
  const baseUrl = "https://www.webjet.com.au";

  // 1. Ekstraksi Data dari HTML
  $(".hotel-promos-tile").each(function () {
    const itemContainer = $(this);
    const destinationName = itemContainer
      .find("[data-destination-name]")
      .attr("data-destination-name");
    const hotelAddress = itemContainer.find(".hotel-address").text().trim();
    const promoTag = itemContainer.find(".hotel-promo-tag p").text().trim();

    let imageUrls = [];
    let hotelFeatures = [];

    itemContainer.find(".owl-item .item img").each(function () {
      const imageUrl = $(this).attr("src");
      if (imageUrl) {
        imageUrls.push(baseUrl + imageUrl);
      }
    });

    itemContainer.find(".feature-content").each(function () {
      const content = $(this).text().trim();
      hotelFeatures.push(content);
    });

    if (destinationName) {
      allHotelData.push({
        destination: destinationName,
        address: hotelAddress,
        hotelFeatures: hotelFeatures,
        promoTag: promoTag,
        imageUrls: imageUrls,
      });
    }
  });

  // 2. Ubah Data menjadi String CSV
  // Kolom header yang sudah disesuaikan
  const header = [
    "hotel_name",
    "hotel_location",
    "stars",
    "nights",
    "rating",
    "inclusions",
    "price",
    "label",
    "price_header",
    "price_footer",
    "external_image_urls",
  ].join(",");

  // Baris data untuk CSV
  const rows = allHotelData.map((data) => {
    const imageUrlsString = data.imageUrls.join("|");
    const hotelFeaturesString = data.hotelFeatures.join("|");

    const mapData = [
      `"${data.destination}"`, // Menggunakan data yang benar
      `"${data.address}"`, // Menggunakan data yang benar
      `"5"`, // Masih hardcoded - cari datanya di HTML
      `"1"`, // Masih hardcoded - cari datanya di HTML
      `"10.0 Excellent"`, // Masih hardcoded - cari datanya di HTML
      `"${hotelFeaturesString}"`, // Dibungkus tanda kutip
      `"0"`, // Masih hardcoded - cari datanya di HTML
      `"${data.promoTag}"`, // Dibungkus tanda kutip
      `"price"`, // Masih hardcoded - cari datanya di HTML
      `"Per Person"`, // Masih hardcoded - cari datanya di HTML
      `"${imageUrlsString}"`, // Dibungkus tanda kutip
    ];

    return mapData.join(",");
  });

  // Gabungkan header dan baris data menjadi satu string CSV
  const csvContent = header + "\n" + rows.join("\n");

  // 3. Buat File CSV dan Minta Browser untuk Mengunduhnya
  const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
  const link = document.createElement("a");

  if (link.download !== undefined) {
    const url = URL.createObjectURL(blob);
    link.setAttribute("href", url);
    link.setAttribute("download", "hotel_data.csv");
    link.style.visibility = "hidden";
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  }
});
