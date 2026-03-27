const apiBase = "http://localhost:8000/api/admin";
let adminKey = localStorage.getItem("adminKey") || "";

const adminKeyInput = document.getElementById("adminKey");
const saveKeyBtn = document.getElementById("saveKey");
adminKeyInput.value = adminKey;

saveKeyBtn.addEventListener("click", () => {
  adminKey = adminKeyInput.value.trim();
  localStorage.setItem("adminKey", adminKey);
  loadAll();
});

const tabs = document.querySelectorAll(".tab");
const panels = {
  categories: document.getElementById("panel-categories"),
  services: document.getElementById("panel-services"),
  requests: document.getElementById("panel-requests"),
};

tabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    tabs.forEach((t) => t.classList.remove("active"));
    tab.classList.add("active");
    Object.values(panels).forEach((p) => p.classList.add("hidden"));
    panels[tab.dataset.tab].classList.remove("hidden");
  });
});

async function api(path, options = {}) {
  const res = await fetch(`${apiBase}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "X-Admin-Key": adminKey,
      ...(options.headers || {}),
    },
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

function renderList(container, items, renderer) {
  container.innerHTML = "";
  items.forEach((item) => container.appendChild(renderer(item)));
}

function badge(status) {
  const span = document.createElement("span");
  span.className = `badge ${status}`;
  span.textContent = status;
  return span;
}

async function loadCategories() {
  const data = await api("/categories");
  document.querySelector("#statsCategories span").textContent = data.categories.length;
  const list = document.getElementById("categoriesList");
  renderList(list, data.categories, (c) => {
    const el = document.createElement("div");
    el.className = "item";
    el.textContent = `${c.id}. ${c.name_uz}`;
    return el;
  });
}

async function loadServices() {
  const data = await api("/services");
  document.querySelector("#statsServices span").textContent = data.services.length;
  const list = document.getElementById("servicesList");
  renderList(list, data.services, (s) => {
    const el = document.createElement("div");
    el.className = "item";
    el.textContent = `${s.id}. ${s.name_uz}`;
    return el;
  });
}

async function loadRequests() {
  const data = await api("/service-requests");
  document.querySelector("#statsRequests span").textContent = data.requests.length;
  const list = document.getElementById("requestsList");
  renderList(list, data.requests, (r) => {
    const el = document.createElement("div");
    el.className = "item";

    const title = document.createElement("div");
    title.textContent = `#${r.id} - ${r.service_name}`;

    const right = document.createElement("div");
    right.className = "actions";
    right.appendChild(badge(r.status));

    const approveBtn = document.createElement("button");
    approveBtn.className = "approve";
    approveBtn.textContent = "Approve";
    approveBtn.onclick = async () => {
      await api(`/service-requests/${r.id}/approve`, { method: "POST" });
      loadRequests();
    };

    const rejectBtn = document.createElement("button");
    rejectBtn.className = "reject";
    rejectBtn.textContent = "Reject";
    rejectBtn.onclick = async () => {
      await api(`/service-requests/${r.id}/reject`, { method: "POST" });
      loadRequests();
    };

    right.appendChild(approveBtn);
    right.appendChild(rejectBtn);

    el.appendChild(title);
    el.appendChild(right);
    return el;
  });
}

async function loadAll() {
  if (!adminKey) return;
  await Promise.all([loadCategories(), loadServices(), loadRequests()]);
}

// Buttons
document.getElementById("refreshCategories").onclick = loadCategories;
document.getElementById("refreshServices").onclick = loadServices;
document.getElementById("refreshRequests").onclick = loadRequests;

loadAll();
