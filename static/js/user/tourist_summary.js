// /static/js/charts/tourist_summary.js

async function renderTouristSummary(apiUrl) {
  try {
    const res = await fetch(apiUrl, { credentials: "same-origin" });
    if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);
    const data = await res.json();

    // Cập nhật các header cards
    d3.select("#card-satisfaction").text(data.avg_satisfaction.toFixed(2));
    d3.select("#card-cost").text(data.avg_travel_budget.toLocaleString());
    d3.select("#card-age").text(data.avg_age.toFixed(1));
  } catch (e) {
    console.error("Không thể tải dữ liệu summary", e);
    // Nếu lỗi, giữ nguyên 0 hoặc hiển thị thông báo
    d3.select("#card-satisfaction").text("0");
    d3.select("#card-cost").text("0");
    d3.select("#card-age").text("0");
  }
}

// Gọi hàm
renderTouristSummary("{% url 'tourist_summary' %}");
