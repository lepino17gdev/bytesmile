async function loadSidebar() {
  try {
    const res = await fetch("/api/sidebar/");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();

    const sidebar = document.querySelector(".sidebar .menu");
    if (!sidebar) return;

    // Clear sidebar
    sidebar.innerHTML = "";
    console.log("✅ Sidebar cleared successfully")
    // ✅ Append backend-provided HTML if available
    if (data.sidebars_html && data.sidebars_html.trim() !== "") {
      sidebar.insertAdjacentHTML("beforeend", data.sidebars_html);
    }

    // ✅ Append fallback simple links (core modules without sidebar template)
    if (Array.isArray(data.modules)) {
      console.log("✅ Adding modules to sidebar");

      // 🏠 Add Dashboard/Home at the top
      const dashboardHTML = `
        <li class="mb-1">
          <a href="/dashboard" title="Dashboard"
            class="btn d-flex align-items-center text-white text-decoration-none py-2 px-3 rounded">
            <i class="bi bi-house-door me-2"></i>
            <span>Dashboard</span>
          </a>
        </li>
      `;

      // Insert Dashboard before any modules
      sidebar.insertAdjacentHTML("afterbegin", dashboardHTML);

      // ➕ Add other modules dynamically
      data.modules.forEach(m => {
        // Avoid duplicates — skip if already included in sidebars_html
        const alreadyExists = sidebar.querySelector(`[href="${m.path}"]`);
        if (alreadyExists) return;

        sidebar.insertAdjacentHTML("beforeend", `
          <li class="mb-1">
            <a href="${m.path}" title="${m.name}"
              class="btn d-flex align-items-center text-white text-decoration-none py-2 px-3 rounded">
              <i class="${m.icon} me-2"></i>
              <span>${m.name}</span>
            </a>
          </li>
        `);
      });
    }


    // ✅ Update app name
    const appNameEl = document.querySelector(".app_name");
    if (appNameEl) appNameEl.textContent = data.app_name || "ByteSmile";

    // ✅ Add collapse behavior (when clicking submenus while sidebar is collapsed)
    sidebar.querySelectorAll("[data-bs-toggle='collapse']").forEach(el => {
      el.addEventListener("click", () => {
        const sidebarElem = document.querySelector(".sidebar");
        if (sidebarElem && !sidebarElem.classList.contains("expanded")) {
          const toggleBtn = document.querySelector("#toggleSidebar");
          if (toggleBtn) toggleBtn.click();
        }
      });
    });

    console.log("✅ Sidebar loaded successfully");

  } catch (err) {
    console.error("❌ Failed to load sidebar:", err);
  }
}


$("#toggleSidebar").on("click", function () {
  $(".sidebar .collapse.show").removeClass("show");
});

$(".sidebar").on("click", ".btn-toggle", function () { 
  const sidebar = $(".sidebar");
  console.log(sidebar);
  if (sidebar.length && !sidebar.hasClass("expanded")) {
    console.log("Expanding sidebar")
    $("#toggleSidebar").click(); // Expand sidebar if collapsed
  }
})