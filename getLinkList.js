var links = [];
$("table tr:visible").each(function () {
  var link = $(this).find("td:eq(0) a");
  if (link.length && link.attr("href")) {
    links.push(`https://${window.a11_site_live_url}/${link.attr("href")}`);
  }
});

console.log(links);
