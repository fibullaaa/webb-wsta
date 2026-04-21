let destinations = [];
let currentFiltered = [];
let featuredIndex = 0;

let favorites = JSON.parse(localStorage.getItem("favorites") || "[]");
let compareList = JSON.parse(localStorage.getItem("compareList") || "[]");

const destinationsGrid = document.getElementById("destinationsGrid");
const destinationSelect = document.getElementById("destination_id");
const compareCount = document.getElementById("compareCount");

document.addEventListener("DOMContentLoaded", async () => {
  await loadDestinations();
  setupReveal();
  setupVibeFilter();
  setupBookingForm();
  renderCompareCount();
  renderGlobalReviews();
  rotateFeatured();
  setInterval(rotateFeatured, 5000);
});


/* =========================
   LOAD DATA
========================= */
async function loadDestinations() {
  const res = await fetch("/api/destinations");
  destinations = await res.json();
  currentFiltered = [...destinations];

  renderDestinations(currentFiltered);
  fillDestinationSelect(destinations);
  updateFeaturedCard(destinations[0]);
}


/* =========================
   RENDER DESTINATIONS
========================= */
function renderDestinations(data) {
  destinationsGrid.innerHTML = "";

  data.forEach(dest => {
    const isFav = favorites.includes(dest.id);
    const isCompared = compareList.includes(dest.id);

    const card = document.createElement("div");
    card.className = "dest-card reveal";
    card.innerHTML = `
      <div class="dest-card-media" onclick="openDestPanel(${dest.id})">
        <img src="${dest.image_url}" alt="${dest.name}">
        <div class="dest-overlay"></div>

        <div class="dest-card-top">
          <div class="vibe-pill">${dest.vibe}</div>
          <div class="dest-actions">
            <button class="icon-btn" onclick="event.stopPropagation(); toggleFavorite(${dest.id})">${isFav ? "❤️" : "🤍"}</button>
            <button class="icon-btn" onclick="event.stopPropagation(); toggleCompare(${dest.id})">${isCompared ? "⚖️" : "➕"}</button>
          </div>
        </div>
      </div>

      <div class="dest-card-body" onclick="openDestPanel(${dest.id})">
        <h3>${dest.name}</h3>
        <p>${dest.short_desc}</p>
        <div class="meta-row">
          <div class="meta-pill">${dest.best_time}</div>
          <div class="meta-pill">${dest.difficulty}</div>
          <div class="meta-pill">${dest.rating}★</div>
        </div>
      </div>
    `;

    destinationsGrid.appendChild(card);
  });

  // Card "Tambah Destinasi" di akhir grid
  const addCard = document.createElement("div");
  addCard.className = "dest-card add-dest-card";
  addCard.onclick = () => openAddDestModal();
  addCard.style.cssText = `
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 280px;
    border: 2px dashed rgba(249,115,22,0.4);
    background: rgba(249,115,22,0.05);
    border-radius: 16px;
    transition: border-color 0.2s, background 0.2s, transform 0.2s;
  `;
  addCard.onmouseenter = () => {
    addCard.style.borderColor = "rgba(249,115,22,0.9)";
    addCard.style.background = "rgba(249,115,22,0.12)";
    addCard.style.transform = "translateY(-4px)";
  };
  addCard.onmouseleave = () => {
    addCard.style.borderColor = "rgba(249,115,22,0.4)";
    addCard.style.background = "rgba(249,115,22,0.05)";
    addCard.style.transform = "translateY(0)";
  };
  addCard.innerHTML = `
    <div style="text-align:center; padding: 2rem; color: #f97316;">
      <div style="
        width: 56px; height: 56px;
        border-radius: 50%;
        border: 2px solid #f97316;
        display: flex; align-items: center; justify-content: center;
        font-size: 1.8rem; font-weight: 700;
        margin: 0 auto 1rem;
      ">+</div>
      <h3 style="color: #f97316; margin-bottom: 0.4rem;">Tambah Destinasi</h3>
      <p style="color: rgba(255,255,255,0.5); font-size: 0.85rem;">Tambahkan spot baru ke daftar</p>
    </div>
  `;
  destinationsGrid.appendChild(addCard);

  setupReveal();
}


/* =========================
   HERO FEATURED
========================= */
function updateFeaturedCard(dest) {
  if (!dest) return;

  document.getElementById("featuredImage").src = dest.image_url;
  document.getElementById("featuredName").textContent = dest.name;
  document.getElementById("featuredDesc").textContent = dest.short_desc;
  document.getElementById("featuredVibe").textContent = dest.vibe;
  document.getElementById("featuredOpenBtn").onclick = () => openDestPanel(dest.id);
}

function rotateFeatured() {
  if (!destinations.length) return;
  featuredIndex = (featuredIndex + 1) % destinations.length;
  updateFeaturedCard(destinations[featuredIndex]);
}


/* =========================
   DESTINATION PANEL
========================= */
async function openDestPanel(id) {
  const res = await fetch(`/api/destination/${id}`);
  const dest = await res.json();

  const panel = document.getElementById("destPanel");
  const content = document.getElementById("destPanelContent");

  const extras = dest.extras || {};
  const gallery = dest.gallery || [];
  const packages = dest.packages || [];
  const reviews = dest.reviews || [];

  content.innerHTML = `
    <div class="dest-detail-hero">
      <img src="${dest.image_url}" alt="${dest.name}">
      <div class="dest-detail-overlay">
        <div class="vibe-pill">${dest.vibe}</div>
        <h2>${dest.name}</h2>
        <p>${extras.subtitle || dest.short_desc}</p>
      </div>
    </div>

    <div class="dest-content">
      <div class="quick-grid">
        <div class="quick-card"><span>Best Time</span><strong>${dest.best_time}</strong></div>
        <div class="quick-card"><span>Difficulty</span><strong>${dest.difficulty}</strong></div>
        <div class="quick-card"><span>Rating</span><strong>${dest.rating}★</strong></div>
        <div class="quick-card"><span>Altitude</span><strong>${dest.altitude}</strong></div>
        <div class="quick-card"><span>Crowd Level</span><strong>${dest.crowd_level}</strong></div>
        <div class="quick-card"><span>Temperature</span><strong>${dest.temp}</strong></div>
      </div>

      <h3 class="dest-section-title">Tentang destinasi ini</h3>
      <div class="info-grid">
        <div class="info-card">
          <h3>Kenapa wajib dikunjungi?</h3>
          <p>${extras.why_visit || dest.description}</p>
          <p><strong>Best photo spot:</strong> ${extras.best_photo_spot || "-"}</p>
          <p><strong>Best moment:</strong> ${extras.best_moment || "-"}</p>
          <p><strong>What makes it special:</strong> ${extras.special || "-"}</p>
        </div>

        <div class="info-card">
          <h3>What to bring</h3>
          <div class="list-block">
            ${(extras.bring || []).map(item => `<div class="list-pill">${item}</div>`).join("")}
          </div>
        </div>
      </div>

      <h3 class="dest-section-title">Timeline kunjungan</h3>
      <div class="timeline">
        ${(extras.timeline || []).map(item => `<div class="timeline-item">${item}</div>`).join("")}
      </div>

      <h3 class="dest-section-title" style="margin-top:30px;">Traveler tips</h3>
      <div class="list-block">
        ${(extras.tips || []).map(item => `<div class="list-pill">${item}</div>`).join("")}
      </div>

      <h3 class="dest-section-title" style="margin-top:34px;">Mini gallery</h3>
      <div class="gallery-grid">
        ${gallery.map(g => `
          <div class="gallery-item">
            <img src="${g.image_url}" alt="${g.caption}">
            <div class="gallery-caption">${g.caption}</div>
          </div>
        `).join("")}
      </div>

      <h3 class="dest-section-title" style="margin-top:34px;">Paket tersedia</h3>
      <div class="package-grid">
        ${packages.map(p => `
          <div class="package-card">
            <h3>${p.name}</h3>
            <p><strong>Harga:</strong> ${p.price}</p>
            <p><strong>Durasi:</strong> ${p.duration}</p>
            <p>${p.description}</p>
          </div>
        `).join("")}
      </div>

      <h3 class="dest-section-title" style="margin-top:34px;">Review traveler</h3>
      <div class="review-list">
        ${reviews.length ? reviews.map(r => `
          <div class="review-mini">
            <p>${"★".repeat(r.rating)}${"☆".repeat(5-r.rating)}</p>
            <p>${r.comment}</p>
            <strong>— ${r.name}</strong>
          </div>
        `).join("") : `<div class="review-mini"><p>Belum ada review.</p></div>`}
      </div>

      <h3 class="dest-section-title" style="margin-top:34px;">Tulis review</h3>
      <div class="booking-form" style="padding:22px;">
        <div class="field-row">
          <div class="field">
            <label>Nama</label>
            <input type="text" id="review_name_${dest.id}" placeholder="Nama kamu">
          </div>
          <div class="field">
            <label>Rating</label>
            <select id="review_rating_${dest.id}">
              <option value="5">5 - Sangat puas</option>
              <option value="4">4 - Bagus</option>
              <option value="3">3 - Lumayan</option>
              <option value="2">2 - Kurang</option>
              <option value="1">1 - Buruk</option>
            </select>
          </div>
        </div>
        <div class="field">
          <label>Komentar</label>
          <textarea id="review_comment_${dest.id}" rows="4" placeholder="Tulis pengalaman kamu..."></textarea>
        </div>
        <button class="primary-btn" onclick="submitReview(${dest.id})">Kirim Review</button>
      </div>
    </div>

    <div class="panel-sticky-actions">
      <button class="ghost-btn" onclick="toggleFavorite(${dest.id})">${favorites.includes(dest.id) ? "❤️ Tersimpan" : "🤍 Simpan"}</button>
      <button class="ghost-btn" onclick="toggleCompare(${dest.id})">${compareList.includes(dest.id) ? "⚖️ Sudah dibandingkan" : "➕ Compare"}</button>
      <button class="primary-btn" onclick="fillBookingFromDestination(${dest.id}); closeDestPanel(); scrollToSection('booking')">Pesan Sekarang</button>
    </div>
  `;

  panel.classList.add("active");
}

function closeDestPanel() {
  document.getElementById("destPanel").classList.remove("active");
}


/* =========================
   FAVORITES
========================= */
function toggleFavorite(id) {
  if (favorites.includes(id)) {
    favorites = favorites.filter(x => x !== id);
    showToast("Dihapus dari favorites");
  } else {
    favorites.push(id);
    showToast("Ditambahkan ke favorites");
  }

  localStorage.setItem("favorites", JSON.stringify(favorites));
  renderDestinations(currentFiltered);
}

function showFavoritesOnly() {
  const filtered = destinations.filter(d => favorites.includes(d.id));
  currentFiltered = filtered;
  renderDestinations(filtered);
  showToast("Menampilkan favorites");
}

function showAllDestinations() {
  currentFiltered = [...destinations];
  renderDestinations(currentFiltered);
  document.querySelectorAll(".vibe-card").forEach(btn => btn.classList.remove("active"));
  document.querySelector('[data-vibe="all"]').classList.add("active");
}


/* =========================
   COMPARE
========================= */
function toggleCompare(id) {
  if (compareList.includes(id)) {
    compareList = compareList.filter(x => x !== id);
    showToast("Dihapus dari compare");
  } else {
    if (compareList.length >= 3) {
      showToast("Maksimal compare 3 destinasi");
      return;
    }
    compareList.push(id);
    showToast("Ditambahkan ke compare");
  }

  localStorage.setItem("compareList", JSON.stringify(compareList));
  renderCompareCount();
  renderDestinations(currentFiltered);
}

function renderCompareCount() {
  compareCount.textContent = compareList.length;
}

async function openComparePanel() {
  if (!compareList.length) {
    showToast("Pilih dulu minimal 1 destinasi");
    return;
  }

  const res = await fetch(`/api/compare?ids=${compareList.join(",")}`);
  const data = await res.json();

  const compareContent = document.getElementById("compareContent");
  compareContent.innerHTML = `
    <div class="compare-grid">
      ${data.map(d => `
        <div class="compare-card">
          <div class="vibe-pill">${d.vibe}</div>
          <h3>${d.name}</h3>
          <p>${d.short_desc}</p>

          <div class="compare-row">
            <div class="compare-item"><span class="compare-label">Best Time</span><strong>${d.best_time}</strong></div>
            <div class="compare-item"><span class="compare-label">Difficulty</span><strong>${d.difficulty}</strong></div>
            <div class="compare-item"><span class="compare-label">Altitude</span><strong>${d.altitude}</strong></div>
            <div class="compare-item"><span class="compare-label">Crowd</span><strong>${d.crowd_level}</strong></div>
            <div class="compare-item"><span class="compare-label">Temp</span><strong>${d.temp}</strong></div>
            <div class="compare-item"><span class="compare-label">Rating</span><strong>${d.rating}★</strong></div>
          </div>
        </div>
      `).join("")}
    </div>
  `;

  document.getElementById("comparePanel").classList.add("active");
}

function closeComparePanel() {
  document.getElementById("comparePanel").classList.remove("active");
}


/* =========================
   VIBE FILTER
========================= */
function setupVibeFilter() {
  document.querySelectorAll(".vibe-card").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".vibe-card").forEach(x => x.classList.remove("active"));
      btn.classList.add("active");

      const vibe = btn.dataset.vibe;
      if (vibe === "all") {
        currentFiltered = [...destinations];
      } else {
        currentFiltered = destinations.filter(d => d.vibe === vibe);
      }

      renderDestinations(currentFiltered);
    });
  });
}


/* =========================
   BOOKING
========================= */
function fillDestinationSelect(data) {
  destinationSelect.innerHTML = `<option value="">-- Pilih destinasi --</option>`;
  data.forEach(d => {
    const opt = document.createElement("option");
    opt.value = d.id;
    opt.textContent = d.name;
    destinationSelect.appendChild(opt);
  });
}

function fillBookingFromDestination(id) {
  destinationSelect.value = id;
}

function setupBookingForm() {
  const form = document.getElementById("bookingForm");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const payload = {
      full_name: document.getElementById("full_name").value,
      phone: document.getElementById("phone").value,
      destination_id: document.getElementById("destination_id").value,
      package_name: document.getElementById("package_name").value,
      travel_date: document.getElementById("travel_date").value,
      people: document.getElementById("people").value,
      notes: document.getElementById("notes").value
    };

    const res = await fetch("/api/book", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const data = await res.json();

    if (res.ok) {
      showToast(data.message || "Booking berhasil");
      form.reset();
    } else {
      showToast(data.error || "Booking gagal");
    }
  });
}


/* =========================
   REVIEWS
========================= */
async function submitReview(destId) {
  const name = document.getElementById(`review_name_${destId}`).value;
  const rating = document.getElementById(`review_rating_${destId}`).value;
  const comment = document.getElementById(`review_comment_${destId}`).value;

  const res = await fetch("/api/reviews", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      destination_id: destId,
      name,
      rating,
      comment
    })
  });

  const data = await res.json();

  if (res.ok) {
    showToast("Review berhasil dikirim");
    openDestPanel(destId);
    renderGlobalReviews();
  } else {
    showToast(data.error || "Gagal kirim review");
  }
}

async function renderGlobalReviews() {
  const showcase = document.getElementById("globalReviewShowcase");
  if (!destinations.length) return;

  const randomDest = destinations.slice(0, 3);
  let cards = [];

  for (const d of randomDest) {
    const res = await fetch(`/api/destination/${d.id}`);
    const detail = await res.json();
    if (detail.reviews && detail.reviews.length) {
      const first = detail.reviews[0];
      cards.push(`
        <div class="review-card">
          <div class="stars">${"★".repeat(first.rating)}${"☆".repeat(5-first.rating)}</div>
          <p>“${first.comment}”</p>
          <strong>${first.name} • ${d.name}</strong>
        </div>
      `);
    }
  }

  showcase.innerHTML = cards.join("");
}


/* =========================
   HELPERS
========================= */
function scrollToSection(id) {
  document.getElementById(id).scrollIntoView({ behavior: "smooth" });
}

function showToast(message) {
  const toast = document.getElementById("toast");
  toast.textContent = message;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), 2400);
}

function setupReveal() {
  const items = document.querySelectorAll(".reveal");

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) entry.target.classList.add("visible");
    });
  }, { threshold: 0.12 });

  items.forEach(item => observer.observe(item));
}