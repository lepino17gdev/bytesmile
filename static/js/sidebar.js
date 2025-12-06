$(document).ready(function() {

    setTimeout(function() {
        const currentPath = window.location.pathname;
        $("#sidebarMenu a").each(function() {
            const href = $(this).attr("href");
            if (currentPath.startsWith(href)) {
            $(this).addClass("active");
            } else {
            $(this).removeClass("active");
            }
        });
    }, 500);
  
});