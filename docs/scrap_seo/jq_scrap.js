content += `\r\n var data = <?php echo json_encode(array_column(array_values($result['map_data']),'SOURCE'));?>`;
content += `\r\n data.map((items) => {
        const PagePath = (new URL(items)).pathname;
        var fileName = PagePath.replace(/\\/+$/,'');
        fileName = fileName.substring(1, fileName.length);
        fileName = fileName.replaceAll(/\\//g,'_');
        $.ajax({
          type: "GET",
          url: items,
          success: function(data){
            var content = new Blob([data], {type: 'text/html'});
            if (textFile !== null) {
              window.URL.revokeObjectURL(textFile);
            }
            textFile = window.URL.createObjectURL(content);
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = textFile;
            a.download = fileName+'.html';
            document.body.appendChild(a);
            a.click();
          }
        });
});`;

function downloadHtml() {
  var data = listUrl();
  data.map((items) => {
    const PagePath = new URL(items).pathname;
    var fileName = PagePath.replace(/\/+$/, "");
    fileName = fileName.substring(1, fileName.length);
    fileName = fileName.replaceAll(/\//g, "_");
    $.ajax({
      type: "GET",
      url: items,
      success: function (data) {
        var content = new Blob([data], { type: "text/html" });
        if (textFile !== null) {
          window.URL.revokeObjectURL(textFile);
        }
        textFile = window.URL.createObjectURL(content);
        const a = document.createElement("a");
        a.style.display = "none";
        a.href = textFile;
        a.download = fileName + ".html";
        document.body.appendChild(a);
        a.click();
      },
    });
  });
}

function listUrl() {
  return ["https://www.webjet.com.au"];
}

downloadHtml();
