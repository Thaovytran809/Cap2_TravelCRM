async function renderAccommodationKPIs(options) {
  const apiUrl = options.apiUrl;

  try {
    const res = await fetch(apiUrl, { credentials: "same-origin" });
    if (!res.ok) throw new Error("HTTP " + res.status);
    const data = await res.json();

    // tìm các element trong dashboard để đổ số
    const avgPriceEl = document.getElementById("acc-avg-price");
    const posRateEl = document.getElementById("acc-pos-rate");
    const avgScoreEl = document.getElementById("acc-avg-score");
    const totalAllEl = document.getElementById("acc-total-all");
    const totalPosEl = document.getElementById("acc-total-pos");
    const totalNegEl = document.getElementById("acc-total-neg");

    if (avgPriceEl) avgPriceEl.textContent = Math.round(data.avg_price || 0).toLocaleString();
    if (posRateEl) posRateEl.textContent = (data.positive_rate_percent || 0).toFixed(2) + " %";
    if (avgScoreEl) avgScoreEl.textContent = (data.avg_score || 0).toFixed(2);

    if (totalAllEl) totalAllEl.textContent = (data.totals?.all || 0).toLocaleString();
    if (totalPosEl) totalPosEl.textContent = (data.totals?.positive || 0).toLocaleString();
    if (totalNegEl) totalNegEl.textContent = (data.totals?.negative || 0).toLocaleString();

  } catch (err) {
    console.error("Lỗi load accommodation KPIs:", err);
  }
}