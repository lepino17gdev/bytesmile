$(document).ready(function () {
  let allAccess = [];
  let currentPage = 1;
  const perPage = 10;

  // Fetch all access records
  function loadAccess() {
    $.getJSON("/api/access_matrix/", function (data) {
      allAccess = data;
      renderAccess();
    }).fail(function () {
      alert("❌ Failed to load Access Matrix.");
    });
  }

  // Render the access table with filters
  function renderAccess() {
    const filterSubject = $("#filterSubject").val();
    const filterModule = $("#filterModule").val().toLowerCase();
    const filterPermission = $("#filterPermission").val();
    const search = $("#filterSearch").val().toLowerCase();

    let filtered = allAccess.filter((r) => {
      const subjectType = r.role_id ? "role" : "user";
      const subject = r.role_id ? `Role #${r.role_id}` : `User #${r.user_id}`;
      const matchesSubject =
        filterSubject === "all" ||
        (filterSubject === "role" && r.role_id) ||
        (filterSubject === "user" && r.user_id);
      const matchesModule =
        !filterModule || r.module.toLowerCase().includes(filterModule);
      const matchesPerm =
        filterPermission === "all" ||
        r.permission.toLowerCase() === filterPermission;
      const matchesSearch =
        !search ||
        subject.toLowerCase().includes(search) ||
        r.module.toLowerCase().includes(search) ||
        r.permission.toLowerCase().includes(search);
      return matchesSubject && matchesModule && matchesPerm && matchesSearch;
    });

    const totalPages = Math.max(1, Math.ceil(filtered.length / perPage));
    currentPage = Math.min(currentPage, totalPages);
    const start = (currentPage - 1) * perPage;
    const pageData = filtered.slice(start, start + perPage);

    const $tbody = $("#accessRows");
    $tbody.empty();

    if (pageData.length === 0) {
      $tbody.append(
        `<tr><td colspan="5" class="text-center text-muted py-3">No records found.</td></tr>`
      );
    } else {
      pageData.forEach((r) => {
        const subject = r.role_id
          ? `Role #${r.role_id}`
          : `User #${r.user_id}`;
        const subjectType = r.role_id ? "Role" : "User";
        $tbody.append(`
          <tr>
            <td>${subject}</td>
            <td>${subjectType}</td>
            <td>${r.module}</td>
            <td>${r.permission}</td>
            <td class="text-end">
              <button class="btn btn-sm btn-outline-danger delete-btn" data-id="${r.id}">
                <i class="bi bi-trash"></i>
              </button>
            </td>
          </tr>
        `);
      });
    }

    $("#accessCount").text(`${filtered.length} items`);
    $("#pageInfo").text(`Page ${currentPage} / ${totalPages}`);
  }

  // Pagination controls
  $("#nextPage").on("click", function () {
    const totalPages = Math.ceil(allAccess.length / perPage);
    if (currentPage < totalPages) {
      currentPage++;
      renderAccess();
    }
  });

  $("#prevPage").on("click", function () {
    if (currentPage > 1) {
      currentPage--;
      renderAccess();
    }
  });

  // Filters
  $("#filterSubject, #filterPermission").on("change", renderAccess);
  $("#filterModule, #filterSearch").on("input", renderAccess);

  // Delete record
  $(document).on("click", ".delete-btn", function () {
    const id = $(this).data("id");
    if (!confirm("Delete this permission rule?")) return;
    $.ajax({
      url: `/api/access_matrix/${id}`,
      method: "DELETE",
      success: function () {
        alert("🗑️ Permission removed.");
        loadAccess();
      },
      error: function () {
        alert("❌ Failed to delete rule.");
      },
    });
  });

  // Grant new permission (submit modal)
  $("#grantForm").on("submit", function (e) {
    e.preventDefault();
    const subjectType = $("#subjectType").val();
    const subjectValue = $("#subjectValue").val();
    const moduleSlug = $("#moduleSlug").val();
    const permission = $("#permission").val();

    if (!subjectValue || !moduleSlug) {
      alert("Please fill out all fields.");
      return;
    }

    // For simplicity, directly send subject as raw IDs for now.
    const payload = {
      role_id: subjectType === "role" ? parseInt(subjectValue) || null : null,
      user_id: subjectType === "user" ? parseInt(subjectValue) || null : null,
      module: moduleSlug,
      permission: permission,
    };

    $.ajax({
      url: "/api/access_matrix/add",
      method: "POST",
      contentType: "application/json",
      data: JSON.stringify(payload),
      success: function () {
        $("#grantModal").modal("hide");
        $("#grantForm")[0].reset();
        alert("✅ Permission granted!");
        loadAccess();
      },
      error: function (xhr) {
        alert("❌ Failed to add: " + xhr.responseJSON?.detail || "Unknown error");
      },
    });
  });

  // Initial load
  loadAccess();
});
