async function renderDestinationKPIs(options) {
  const apiUrl = options.apiUrl;

  try {
    const res = await fetch(apiUrl, { credentials: "same-origin" });
    if (!res.ok) throw new Error("HTTP " + res.status);
    const data = await res.json();

    const countriesEl = document.getElementById("dest-countries-count");
    const regionsEl = document.getElementById("dest-regions-count");
    const safeRateEl = document.getElementById("dest-safe-rate");
    const totalEl = document.getElementById("dest-total");

    if (countriesEl) countriesEl.textContent = data.countries_count || 0;
    if (regionsEl) regionsEl.textContent = data.regions_count || 0;
    if (safeRateEl) safeRateEl.textContent = (data.safe_rate_percent || 0).toFixed(2) + " %";
    if (totalEl) totalEl.textContent = data.total_destinations || 0;

  } catch (err) {
    console.error("Lỗi load destination KPIs:", err);
  }
}