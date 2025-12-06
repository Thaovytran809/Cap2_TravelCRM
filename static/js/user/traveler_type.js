async function renderTravelerTypeChart({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  const svgWidth = width || mount.clientWidth || 600;
  const svgHeight = height || 350;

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
    d3.select(`#${mountId}`).select("svg").remove();
    mount.innerHTML = "<p>Chưa có dữ liệu traveler_type.</p>";
    return;
  }

  // Xóa SVG cũ
  d3.select(`#${mountId}`).select("svg").remove();

  // --- 1. MARGIN & INNER SIZE ---
  const margin = { top: 20, right: 20, bottom: 40, left: 150 };
  const innerWidth = svgWidth - margin.left - margin.right;
  const innerHeight = svgHeight - margin.top - margin.bottom;

  // --- 2. SCALE ---
  const x = d3.scaleLinear()
    .domain([0, d3.max(data, d => d.count)]).nice()
    .range([0, innerWidth]);

  const y = d3.scaleBand()
    .domain(data.map(d => d.label))
    .range([0, innerHeight])
    .padding(0.15);

  // --- 3. COLOR SCALE ---
  const maxCount = d3.max(data, d => d.count) || 1;
  const colorScale = d3.scaleSequential()
                       .domain([0, maxCount])
                       .interpolator(d3.interpolateGreens);

  // --- 4. CREATE SVG & GROUP ---
  const svg = d3.select(`#${mountId}`)
    .append("svg")
    .attr("width", svgWidth)
    .attr("height", svgHeight)
    .style("background", "#fff");

  const g = svg.append("g")
    .attr("transform", `translate(${margin.left}, ${margin.top})`);

  const tt = d3.select("#tooltip");

  // --- 5. DRAW BARS ---
  g.selectAll("rect")
    .data(data)
    .join("rect")
    .attr("x", x(0))
    .attr("y", d => y(d.label))
    .attr("height", y.bandwidth())
    .attr("width", d => x(d.count))
    .attr("fill", d => colorScale(d.count))
    .on("mousemove", (event, d) => {
      tt.style("opacity", 1)
        .style("left", (event.pageX + 12) + "px")
        .style("top", (event.pageY + 12) + "px")
        .html(`<b>${d.label}</b><br/>${d.count} users (${d.percent}%)`);
    })
    .on("mouseleave", () => tt.style("opacity", 0));

  // --- 6. AXES ---
  g.append("g")
    .attr("transform", `translate(0,${innerHeight})`)
    .call(d3.axisBottom(x).ticks(6).tickSizeOuter(0))
    .call(g => g.select(".domain").remove())
    .call(g => g.selectAll(".tick line").remove());

  g.append("g")
    .call(d3.axisLeft(y).tickSizeOuter(0))
    .call(g => g.select(".domain").remove())
    .call(g => g.selectAll(".tick line").remove());

  // X-axis label
  g.append("text")
    .attr("x", innerWidth)
    .attr("y", innerHeight + margin.bottom - 10)
    .attr("text-anchor", "end")
    .attr("fill", "#333")
    .style("font-size", "12px")
    .text("Số lượng người dùng");

  // --- 7. LABELS ON BARS ---
  g.selectAll("text.bar-label")
    .data(data)
    .join("text")
    .attr("class", "bar-label")
    .attr("x", d => x(d.count) + 6)
    .attr("y", d => y(d.label) + y.bandwidth() / 2 + 4)
    .text(d => d.count)
    .style("fill", "#333")
    .style("font-size", "12px")
    .style("font-weight", "bold");
}

window.renderTravelerTypeChart = renderTravelerTypeChart;
