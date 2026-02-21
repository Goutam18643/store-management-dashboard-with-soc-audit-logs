const API = window.location.origin;

function $(id) {
  return document.getElementById(id);
}

async function fetchApi(path) {
  const r = await fetch(API + path);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

async function postApi(path, body) {
  const r = await fetch(API + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

async function deleteApi(path) {
  const r = await fetch(API + path, { method: "DELETE" });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

// Navigation
document.querySelectorAll("[data-page]").forEach((el) => {
  if (el.tagName === "A") {
    el.addEventListener("click", (e) => {
      e.preventDefault();
      const page = el.getAttribute("data-page");
      document.querySelectorAll(".page").forEach((p) => p.classList.remove("active"));
      document.querySelectorAll(".nav-section a").forEach((a) => a.classList.remove("active"));
      const target = document.getElementById("page-" + page);
      if (target) target.classList.add("active");
      el.classList.add("active");
      if (page === "dashboard") loadDashboard();
      if (page === "products") loadProducts();
      if (page === "sales") loadSales();
      if (page === "audit") loadAudit();
      if (page === "alerts") loadAlerts();
    });
  }
});

// Dashboard
async function loadDashboard() {
  const container = $("dashboard-cards");
  container.innerHTML = "<span class=\"loading\">Loading…</span>";
  try {
    const s = await fetchApi("/api/soc/dashboard");
    container.innerHTML = `
      <div class="card"><div class="label">Products</div><div class="value">${s.total_products}</div></div>
      <div class="card"><div class="label">Sales count</div><div class="value">${s.total_sales_count}</div></div>
      <div class="card success"><div class="label">Revenue</div><div class="value">$${s.total_revenue.toFixed(2)}</div></div>
      <div class="card ${s.alerts_open ? "danger" : ""}"><div class="label">Open alerts</div><div class="value">${s.alerts_open}</div></div>
      <div class="card"><div class="label">Audit events</div><div class="value">${s.recent_audit_count}</div></div>
    `;
  } catch (e) {
    container.innerHTML = `<span class="error">${e.message}</span>`;
  }
}

// Products
async function loadProducts() {
  const list = $("products-list");
  list.innerHTML = "<span class=\"loading\">Loading…</span>";
  try {
    const products = await fetchApi("/api/products");
    if (!products.length) {
      list.innerHTML = "<span class=\"muted\">No products yet. Add one above.</span>";
      return;
    }
    list.innerHTML = `
      <table>
        <thead><tr><th>ID</th><th>Name</th><th>SKU</th><th>Price</th><th>Qty</th><th>Category</th></tr></thead>
        <tbody>
          ${products.map((p) => `
            <tr>
              <td>${p.id}</td>
              <td>${p.name}</td>
              <td><code>${p.sku}</code></td>
              <td>$${p.price.toFixed(2)}</td>
              <td>${p.quantity}</td>
              <td>${p.category || "—"}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
  } catch (e) {
    list.innerHTML = `<span class="error">${e.message}</span>`;
  }
}

$("btn-add-product")?.addEventListener("click", async () => {
  const err = $("product-form-error");
  err.textContent = "";
  const name = $("p-name").value.trim();
  const sku = $("p-sku").value.trim();
  const price = parseFloat($("p-price").value);
  const qty = parseInt($("p-qty").value, 10) || 0;
  const category = $("p-category").value.trim() || null;
  if (!name || !sku || isNaN(price)) {
    err.textContent = "Name, SKU and Price are required.";
    return;
  }
  try {
    await postApi("/api/products", { name, sku, price, quantity: qty, category });
    $("p-name").value = $("p-sku").value = $("p-price").value = $("p-category").value = "";
    $("p-qty").value = "0";
    loadProducts();
  } catch (e) {
    err.textContent = e.message;
  }
});

// Sales
async function loadSales() {
  const list = $("sales-list");
  const select = $("sale-product");
  list.innerHTML = "<span class=\"loading\">Loading…</span>";
  try {
    const [products, sales] = await Promise.all([
      fetchApi("/api/products"),
      fetchApi("/api/sales"),
    ]);
    select.innerHTML = "<option value=\"\">Select product</option>" +
      products.map((p) => `<option value="${p.id}" data-price="${p.price}" data-qty="${p.quantity}">${p.name} (${p.sku}) — $${p.price.toFixed(2)}</option>`).join("");
    if (!sales.length) {
      list.innerHTML = "<span class=\"muted\">No sales yet.</span>";
      return;
    }
    list.innerHTML = `
      <table>
        <thead><tr><th>ID</th><th>Product ID</th><th>Qty</th><th>Total</th><th>Time</th></tr></thead>
        <tbody>
          ${sales.slice(0, 50).map((s) => `
            <tr>
              <td>${s.id}</td>
              <td>${s.product_id}</td>
              <td>${s.quantity}</td>
              <td>$${s.total.toFixed(2)}</td>
              <td>${new Date(s.sold_at).toLocaleString()}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
  } catch (e) {
    list.innerHTML = `<span class="error">${e.message}</span>`;
  }
}

$("btn-record-sale")?.addEventListener("click", async () => {
  const err = $("sale-form-error");
  err.textContent = "";
  const productId = parseInt($("sale-product").value, 10);
  const qty = parseInt($("sale-qty").value, 10) || 1;
  if (!productId) {
    err.textContent = "Select a product.";
    return;
  }
  try {
    await postApi("/api/sales", { product_id: productId, quantity: qty });
    loadSales();
    loadDashboard();
  } catch (e) {
    err.textContent = e.message;
  }
});

// Audit
async function loadAudit() {
  const list = $("audit-list");
  list.innerHTML = "<span class=\"loading\">Loading…</span>";
  try {
    const logs = await fetchApi("/api/soc/audit?limit=100");
    if (!logs.length) {
      list.innerHTML = "<span class=\"muted\">No audit events yet.</span>";
      return;
    }
    list.innerHTML = `
      <table>
        <thead><tr><th>Time</th><th>Action</th><th>Resource</th><th>ID</th><th>Severity</th><th>Details</th></tr></thead>
        <tbody>
          ${logs.map((l) => `
            <tr>
              <td>${new Date(l.created_at).toLocaleString()}</td>
              <td>${l.action}</td>
              <td>${l.resource}</td>
              <td>${l.resource_id || "—"}</td>
              <td><span class="badge ${l.severity}">${l.severity}</span></td>
              <td>${l.details ? l.details.slice(0, 60) + (l.details.length > 60 ? "…" : "") : "—"}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
  } catch (e) {
    list.innerHTML = `<span class="error">${e.message}</span>`;
  }
}

// Alerts
async function loadAlerts() {
  const list = $("alerts-list");
  list.innerHTML = "<span class=\"loading\">Loading…</span>";
  try {
    const alerts = await fetchApi("/api/soc/alerts?limit=50");
    if (!alerts.length) {
      list.innerHTML = "<span class=\"muted\">No security alerts.</span>";
      return;
    }
    list.innerHTML = `
      <table>
        <thead><tr><th>Time</th><th>Type</th><th>Title</th><th>Severity</th><th>Status</th><th>Source</th></tr></thead>
        <tbody>
          ${alerts.map((a) => `
            <tr>
              <td>${new Date(a.created_at).toLocaleString()}</td>
              <td><code>${a.alert_type}</code></td>
              <td>${a.title}</td>
              <td><span class="badge ${a.severity}">${a.severity}</span></td>
              <td>${a.status}</td>
              <td>${a.source || "—"}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
  } catch (e) {
    list.innerHTML = `<span class="error">${e.message}</span>`;
  }
}

// Initial load
loadDashboard();
