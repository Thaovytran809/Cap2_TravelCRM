async function renderTravelerTypeChart({ apiUrl, mountId }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  let payload;
  try {
    const res = await fetch(apiUrl, { credentials: "same-origin" });
    payload = await res.json();
  } catch (e) {
    mount.innerHTML = "<p>Lỗi tải dữ liệu.</p>";
    return;
  }

  const data = (payload.items || []).map(d => ({
    label: d.label || "(khác)",
    count: +d.count || 0,
    percent: +d.percent || 0
  }));

  if (!data.length) {
    mount.innerHTML = "<p>Chưa có dữ liệu traveler_type.</p>";
    return;
  }

  // D3
  const width = Math.min(960, mount.clientWidth || 960);
  const margin = { top: 12, right: 24, bottom: 40, left: 140 };
  const barH = 28;
  const height = margin.top + margin.bottom + barH * data.length;

  const x = d3.scaleLinear()
    .domain([0, d3.max(data, d => d.count)]).nice()
    .range([margin.left, width - margin.right]);

  const y = d3.scaleBand()
    .domain(data.map(d => d.label))
    .range([margin.top, height - margin.bottom])
    .padding(0.15);

  const svg = d3.select(`#${mountId}`)
    .append("svg")
    .attr("width", width)
    .attr("height", height);

  const tt = d3.select("#tooltip");

  svg.append("g")
    .selectAll("rect")
    .data(data)
    .join("rect")
    .attr("class", "bar")
    .attr("x", x(0))
    .attr("y", d => y(d.label))
    .attr("height", y.bandwidth())
    .attr("width", d => x(d.count) - x(0))
    .on("mousemove", (event, d) => {
      tt.style("opacity", 1)
        .style("left", (event.pageX + 12) + "px")
        .style("top", (event.pageY + 12) + "px")
        .html(`<b>${d.label}</b><br/>${d.count} users (${d.percent}%)`);
    })
    .on("mouseleave", () => tt.style("opacity", 0));

  const xAxis = g => g
    .attr("transform", `translate(0,${height - margin.bottom})`)
    .call(d3.axisBottom(x).ticks(6).tickSizeOuter(0))
    .call(g => g.append("text")
      .attr("x", width - margin.right)
      .attr("y", 32)
      .attr("fill", "currentColor")
      .attr("text-anchor", "end")
      .text("Số lượng người dùng"));

  const yAxis = g => g
    .attr("transform", `translate(${margin.left},0)`)
    .call(d3.axisLeft(y).tickSizeOuter(0));

  svg.append("g").call(xAxis);
  svg.append("g").call(yAxis);

  svg.append("g")
    .selectAll("text.bar-label")
    .data(data)
    .join("text")
    .attr("class", "bar-label")
    .attr("x", d => x(d.count) + 6)
    .attr("y", d => y(d.label) + y.bandwidth() / 2 + 4)
    .text(d => d.count);
}

window.renderTravelerTypeChart = renderTravelerTypeChart;
