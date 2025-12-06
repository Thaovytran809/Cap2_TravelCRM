async function renderTravelerAgeChart({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  const svgWidth = width || mount.clientWidth || 400;
  const svgHeight = height || 300;

  let payload;
  try {
    const res = await fetch(apiUrl, { credentials: "same-origin" });
    payload = await res.json();
  } catch (e) {
    mount.innerHTML = "<p>Lỗi tải dữ liệu.</p>";
    return;
  }

  const bins = payload.bins || [];
  if (!bins.length) {
    d3.select(`#${mountId}`).select("svg").remove();
    mount.innerHTML = "<p>Không có dữ liệu độ tuổi.</p>";
    return;
  }

  d3.select(`#${mountId}`).select("svg").remove();

  const margin = { top: 30, right: 30, bottom: 50, left: 60 };
  const innerWidth = svgWidth - margin.left - margin.right;
  const innerHeight = svgHeight - margin.top - margin.bottom;

  const x = d3.scaleLinear()
    .domain([d3.min(bins, d => d.x0), d3.max(bins, d => d.x1)])
    .range([0, innerWidth]);

  const y = d3.scaleLinear()
    .domain([0, d3.max(bins, d => d.count) * 1.1])
    .range([innerHeight, 0]);

  const svg = d3.select(`#${mountId}`)
    .append("svg")
    .attr("width", svgWidth)
    .attr("height", svgHeight);

  const g = svg.append("g")
    .attr("transform", `translate(${margin.left}, ${margin.top})`);

  // Tooltip
  let tt = d3.select("#tooltip");
  if (tt.empty()) {
    tt = d3.select("body").append("div")
      .attr("id", "tooltip")
      .style("position", "absolute")
      .style("background", "rgba(0,0,0,0.7)")
      .style("color", "#fff")
      .style("padding", "5px 8px")
      .style("border-radius", "4px")
      .style("pointer-events", "none")
      .style("opacity", 0)
      .style("font-size", "12px");
  }

  const maxCount = d3.max(bins, d => d.count) || 1;
  const barWidth = x(bins[0].x1) - x(bins[0].x0);

  g.selectAll("rect")
    .data(bins)
    .join("rect")
    .attr("x", d => x(d.x0) + 2)
    .attr("y", d => y(d.count))
    .attr("width", barWidth - 4)
    .attr("height", d => innerHeight - y(d.count))
    .attr("fill", d => {
      // Chuyển giá trị 0 -> 0.1 để tránh trắng nhạt
      const t = d.count / maxCount;
      return d3.interpolateGreens(t < 0.1 ? 0.1 : t);
    })
    .on("mousemove", (event, d) => {
      tt.style("opacity", 1)
        .html(`<b>${d.x0} - ${d.x1}</b><br/>${d.count} khách`)
        .style("left", (event.pageX + 12) + "px")
        .style("top", (event.pageY + 12) + "px");
    })
    .on("mouseleave", () => tt.style("opacity", 0));

  // Trục X
  g.append("g")
    .attr("transform", `translate(0,${innerHeight})`)
    .call(d3.axisBottom(x).ticks(10));

  g.append("text")
    .attr("x", innerWidth)
    .attr("y", innerHeight + margin.bottom - 10)
    .attr("fill", "#000")
    .attr("text-anchor", "end")
    .text("Độ tuổi khách du lịch");

  // Trục Y
  g.append("g")
    .call(d3.axisLeft(y));

  g.append("text")
    .attr("transform", "rotate(-90)")
    .attr("x", -margin.top)
    .attr("y", -margin.left + 15)
    .attr("dy", "0.5em")
    .attr("fill", "#fff")
    .attr("text-anchor", "end")
    .text("Số lượng khách hàng");

  // Title chart
  svg.append("text")
    .attr("x", svgWidth / 2)
    .attr("y", margin.top / 2)
    .attr("text-anchor", "middle")
    .style("font-size", "16px")
    .style("font-weight", "bold")
    .text("Phân bố tuổi khách du lịch");
}

window.renderTravelerAgeChart = renderTravelerAgeChart;
