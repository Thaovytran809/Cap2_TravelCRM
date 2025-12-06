async function renderEmployeeConsultationChart({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  const svgWidth = width || mount.clientWidth || 600;
  const svgHeight = height || 400;

  let payload;
  try {
      const res = await fetch(apiUrl, { credentials: "same-origin" });
      payload = await res.json();
  } catch (e) {
      mount.innerHTML = "<p>Lỗi tải dữ liệu.</p>";
      return;
  }

  const data = (payload.items || []).slice(0,5).map(d => ({
      label: d.emp_name,
      count: +d.count_consultation || 0
  }));

  if (!data.length) {
      d3.select(`#${mountId}`).select("svg").remove();
      mount.innerHTML = "<p>Chưa có dữ liệu nhân viên.</p>";
      return;
  }

  d3.select(`#${mountId}`).select("svg").remove();

  const margin = { top: 50, right: 20, bottom: 40, left: 150 };
  const innerWidth = svgWidth - margin.left - margin.right;
  const innerHeight = svgHeight - margin.top - margin.bottom;

  const svg = d3.select(`#${mountId}`)
      .append("svg")
      .attr("width", svgWidth)
      .attr("height", svgHeight)
      .style("background", "#fff");

  const g = svg.append("g")
      .attr("transform", `translate(${margin.left}, ${margin.top})`);

  // Scales
  const x = d3.scaleLinear()
      .domain([0, d3.max(data, d => d.count)]).nice()
      .range([0, innerWidth]);

  const y = d3.scaleBand()
      .domain(data.map(d => d.label))
      .range([0, innerHeight])
      .padding(0.2);

  // Gradient SVG xanh lá
  const defs = svg.append("defs");
  const gradient = defs.append("linearGradient")
      .attr("id", `gradient-${mountId}`)
      .attr("x1", "0%")
      .attr("x2", "100%")
      .attr("y1", "0%")
      .attr("y2", "0%");
  gradient.append("stop").attr("offset", "0%").attr("stop-color", "#b7e4c7");
  gradient.append("stop").attr("offset", "100%").attr("stop-color", "#1b4332");

  // Tooltip
  let tooltip = d3.select("#tooltip");
  if (tooltip.empty()) {
      tooltip = d3.select("body").append("div")
          .attr("id", "tooltip")
          .style("position", "absolute")
          .style("padding", "6px 10px")
          .style("background", "rgba(0,0,0,0.7)")
          .style("color", "#fff")
          .style("border-radius", "4px")
          .style("font-size", "12px")
          .style("pointer-events", "none")
          .style("opacity", 0);
  }

  // Vẽ bar
  g.selectAll("rect")
      .data(data)
      .join("rect")
      .attr("x", 0)
      .attr("y", d => y(d.label))
      .attr("height", y.bandwidth())
      .attr("width", d => x(d.count))
      .attr("fill", `url(#gradient-${mountId})`)
      .attr("opacity", 0.9)
      .on("mousemove", (event, d) => {
          tooltip.style("opacity", 1)
              .html(`<b>${d.label}</b><br/>${d.count} lượt tư vấn`)
              .style("left", (event.pageX + 10) + "px")
              .style("top", (event.pageY - 25) + "px");
      })
      .on("mouseleave", () => tooltip.style("opacity", 0));

  // Trục X
  g.append("g")
      .attr("transform", `translate(0,${innerHeight})`)
      .call(d3.axisBottom(x).ticks(5).tickSizeOuter(0));

  // Trục Y
  g.append("g")
      .call(d3.axisLeft(y).tickSizeOuter(0));

  // Label trên thanh
  g.selectAll("text.bar-label")
      .data(data)
      .join("text")
      .attr("class", "bar-label")
      .attr("x", d => x(d.count) + 5)
      .attr("y", d => y(d.label) + y.bandwidth() / 2 + 4)
      .text(d => d.count)
      .style("fill", "#333")
      .style("font-size", "12px")
      .style("font-weight", "bold");
}

window.renderEmployeeConsultationChart = renderEmployeeConsultationChart;
