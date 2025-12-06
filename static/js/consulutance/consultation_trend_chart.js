async function renderConsultationTrendChart({ apiUrl, mountId, width, height }) {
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

  const items = payload.items || [];
  if (!items.length) {
    mount.innerHTML = "<p>Chưa có dữ liệu xu hướng tư vấn.</p>";
    return;
  }

  // Parse month strings "YYYY-MM" -> Date (first day of month)
  const parseMonth = d3.timeParse("%Y-%m");
  items.forEach(d => {
    d.date = parseMonth(d.month);
    d.total = +d.total;
  });

  // x domain: extent of items (should already be min->max)
  const svgWidth = width || 700;
  const svgHeight = height || 400;
  const margin = { top: 40, right: 30, bottom: 60, left: 60 };
  const innerWidth = svgWidth - margin.left - margin.right;
  const innerHeight = svgHeight - margin.top - margin.bottom;

  d3.select(`#${mountId}`).select("svg").remove();

  const svg = d3.select(`#${mountId}`)
    .append("svg")
    .attr("width", svgWidth)
    .attr("height", svgHeight)
    .style("background", "#fff");

  const g = svg.append("g").attr("transform", `translate(${margin.left},${margin.top})`);

  const x = d3.scaleTime()
    .domain(d3.extent(items, d => d.date))
    .range([0, innerWidth]);

  const y = d3.scaleLinear()
    .domain([0, d3.max(items, d => d.total) || 1]).nice()
    .range([innerHeight, 0]);

  const color = "#2e8b57";

  const line = d3.line()
    .x(d => x(d.date))
    .y(d => y(d.total))
    .curve(d3.curveMonotoneX);

  // Axes
  g.append("g")
    .attr("transform", `translate(0,${innerHeight})`)
    .call(d3.axisBottom(x).ticks(d3.timeMonth.every(1)).tickFormat(d3.timeFormat("%b %Y")))
    .selectAll("text")
      .attr("transform", "rotate(-45)")
      .style("text-anchor", "end");

  g.append("g").call(d3.axisLeft(y).ticks(6));

  // Area gradient (tuỳ chọn, cho đẹp)
  const defs = svg.append("defs");
  defs.append("linearGradient")
    .attr("id", `${mountId}-grad`)
    .attr("x1", "0%").attr("x2", "0%")
    .attr("y1", "0%").attr("y2", "100%")
    .selectAll("stop")
    .data([
      {offset: "0%", color: color, opacity: 0.12},
      {offset: "100%", color: color, opacity: 0}
    ])
    .enter()
    .append("stop")
    .attr("offset", d => d.offset)
    .attr("stop-color", d => d.color)
    .attr("stop-opacity", d => d.opacity);

  // Area under line
  const area = d3.area()
    .x(d => x(d.date))
    .y0(innerHeight)
    .y1(d => y(d.total))
    .curve(d3.curveMonotoneX);

  g.append("path")
    .datum(items)
    .attr("fill", `url(#${mountId}-grad)`)
    .attr("d", area);

  // Line
  g.append("path")
    .datum(items)
    .attr("fill", "none")
    .attr("stroke", color)
    .attr("stroke-width", 2.5)
    .attr("d", line);

  // Dots + tooltip
  const tooltip = d3.select("body").append("div")
    .attr("class", "d3-tooltip")
    .style("position", "absolute")
    .style("padding", "6px 10px")
    .style("background", "#fff")
    .style("border", "1px solid #ccc")
    .style("border-radius", "6px")
    .style("font-size", "13px")
    .style("opacity", 0)
    .style("pointer-events", "none");

  g.selectAll(".dot")
    .data(items)
    .join("circle")
    .attr("class", "dot")
    .attr("cx", d => x(d.date))
    .attr("cy", d => y(d.total))
    .attr("r", 4)
    .attr("fill", color)
    .attr("stroke", "#fff")
    .attr("stroke-width", 1.2)
    .on("mousemove", (event, d) => {
      tooltip.style("opacity", 1)
        .html(`<b>${d3.timeFormat("%B %Y")(d.date)}</b><br/>${d.total} lượt`)
        .style("left", (event.pageX + 12) + "px")
        .style("top", (event.pageY - 28) + "px");
    })
    .on("mouseout", () => tooltip.style("opacity", 0));

  // Title
  svg.append("text")
    .attr("x", svgWidth / 2)
    .attr("y", margin.top / 2)
    .attr("text-anchor", "middle")
    .style("font-size", "16px")
    .style("font-weight", "600")
    .text("Xu hướng tư vấn theo tháng");
}

window.renderConsultationTrendChart = renderConsultationTrendChart;
