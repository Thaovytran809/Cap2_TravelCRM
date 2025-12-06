async function renderEmployeeCityChart({ apiUrl, mountId, width, height }) {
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

  const data = payload.items || [];
  if (!data.length) {
      mount.innerHTML = "<p>Chưa có dữ liệu nhân viên theo thành phố.</p>";
      return;
  }

  d3.select(`#${mountId}`).select("svg").remove();

  const svgWidth = width || 800;
  const svgHeight = height || 400;
  const margin = { top: 40, right: 20, bottom: 60, left: 150 };
  const innerWidth = svgWidth - margin.left - margin.right;
  const innerHeight = svgHeight - margin.top - margin.bottom;

  const svg = d3.select(`#${mountId}`)
      .append("svg")
      .attr("width", svgWidth)
      .attr("height", svgHeight)
      .style("background", "#fff");

  const g = svg.append("g").attr("transform", `translate(${margin.left},${margin.top})`);

  const x = d3.scaleLinear()
      .domain([0, d3.max(data, d => d.count)]).nice()
      .range([0, innerWidth]);

  const y = d3.scaleBand()
      .domain(data.map(d => d.city))
      .range([0, innerHeight])
      .padding(0.2);

  const colorScale = d => d3.interpolateGreens(d.count / d3.max(data, d => d.count));

  // Tooltip
  const tooltip = d3.select("#tooltip");

  // Bars
  g.selectAll("rect")
      .data(data)
      .join("rect")
      .attr("x", 0)
      .attr("y", d => y(d.city))
      .attr("height", y.bandwidth())
      .attr("width", d => x(d.count))
      .attr("fill", d => colorScale(d))
      .on("mousemove", (event, d) => {
          tooltip.style("opacity", 1)
              .html(`<b>${d.city}</b><br/>${d.count} nhân viên`)
              .style("left", (event.pageX + 12) + "px")
              .style("top", (event.pageY + 12) + "px");
      })
      .on("mouseleave", () => tooltip.style("opacity", 0));

  // Trục X
  g.append("g")
      .attr("transform", `translate(0,${innerHeight})`)
      .call(d3.axisBottom(x).ticks(5).tickSizeOuter(0));

  // Trục Y
  g.append("g")
      .call(d3.axisLeft(y).tickSizeOuter(0));

  // Title
  svg.append("text")
      .attr("x", svgWidth / 2)
      .attr("y", margin.top / 2)
      .attr("text-anchor", "middle")
      .style("font-size", "16px")
      .style("font-weight", "bold")
}

window.renderEmployeeCityChart = renderEmployeeCityChart;
