async function renderDestinationPreferencesChart({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  // Lấy kích thước
  const svgWidth = width || mount.clientWidth || 400;
  const svgHeight = height || 300;

  // Fetch dữ liệu
  let payload;
  try {
    const res = await fetch(apiUrl, { credentials: "same-origin" });
    payload = await res.json();
  } catch (e) {
    mount.innerHTML = "<p>Lỗi tải dữ liệu.</p>";
    return;
  }

  const data = payload.destinations || [];
  if (!data.length) {
    d3.select(`#${mountId}`).select("svg").remove();
    mount.innerHTML = "<p>Chưa có dữ liệu.</p>";
    return;
  }

  // Xóa SVG cũ
  d3.select(`#${mountId}`).select("svg").remove();

  // --- Margin & innerWidth/Height ---
  const margin = { top: 20, right: 20, bottom: 80, left: 50 };
  const innerWidth = svgWidth - margin.left - margin.right;
  const innerHeight = svgHeight - margin.top - margin.bottom;

  // --- SVG & background ---
  const svg = d3.select(`#${mountId}`)
    .append("svg")
    .attr("width", svgWidth)
    .attr("height", svgHeight)
    .style("background-color", "white"); // background trắng

  const g = svg.append("g")
    .attr("transform", `translate(${margin.left},${margin.top})`);

  const tooltip = d3.select("#tooltip");

  // --- Scales ---
  const x = d3.scaleBand()
    .domain(data.map(d => d.type))
    .range([0, innerWidth])
    .padding(0.3);

  const y = d3.scaleLinear()
    .domain([0, d3.max(data, d => d.count) * 1.1])
    .range([innerHeight, 0]);

  const colorScale = d3.scaleSequential(d3.interpolateGreens)
                       .domain([0, d3.max(data, d => d.count)]);

  // --- Bars ---
  g.selectAll("rect")
    .data(data)
    .enter()
    .append("rect")
    .attr("x", d => x(d.type))
    .attr("y", d => y(d.count))
    .attr("width", x.bandwidth())
    .attr("height", d => innerHeight - y(d.count))
    .attr("fill", d => colorScale(d.count))
    .on("mousemove", (event, d) => {
      tooltip.style("opacity", 1)
        .html(`<b>${d.type}</b><br>${d.count} khách chọn`)
        .style("left", event.pageX + 10 + "px")
        .style("top", event.pageY - 30 + "px");
    })
    .on("mouseout", () => tooltip.style("opacity", 0));

  // --- X Axis ---
  g.append("g")
    .attr("transform", `translate(0,${innerHeight})`)
    .call(d3.axisBottom(x))
    .selectAll("text")
    .attr("transform", "rotate(-45)")
    .style("text-anchor", "end");

  // --- Y Axis ---
  g.append("g")
    .call(d3.axisLeft(y));

  // --- Labels trên thanh ---
  g.selectAll("text.bar-label")
    .data(data)
    .enter()
    .append("text")
    .attr("class", "bar-label")
    .attr("x", d => x(d.type) + x.bandwidth() / 2)
    .attr("y", d => y(d.count) - 5)
    .attr("text-anchor", "middle")
    .style("fill", "#333")
    .style("font-size", "12px")
    .style("font-weight", "bold")
    .text(d => d.count);
}

window.renderDestinationPreferencesChart = renderDestinationPreferencesChart;
