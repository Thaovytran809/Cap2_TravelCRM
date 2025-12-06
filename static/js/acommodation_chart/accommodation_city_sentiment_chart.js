// static/js/charts/accommodation_city_sentiment_chart.js
async function renderAccommodationCitySentimentChart({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  const svgWidth = width || mount.clientWidth || 600;
  const svgHeight = height || 400;
  const margin = { top: 30, right: 40, bottom: 70, left: 70 };
  const innerWidth = svgWidth - margin.left - margin.right;
  const innerHeight = svgHeight - margin.top - margin.bottom;

  let payload;
  try {
    const res = await fetch(apiUrl, { credentials: "same-origin" });
    payload = await res.json();
  } catch (e) {
    mount.innerHTML = "<p>Lỗi tải dữ liệu.</p>";
    return;
  }

  const data = (payload && payload.items) ? payload.items : [];
  mount.innerHTML = "";
  if (!data.length) {
    mount.innerHTML = "<p class='text-muted'>Không có dữ liệu.</p>";
    return;
  }

  const svg = d3.select(mount)
    .append("svg")
    .attr("width", svgWidth)
    .attr("height", svgHeight);

  const g = svg.append("g")
    .attr("transform", `translate(${margin.left},${margin.top})`);

  const cities = data.map(d => d.city);
  const x = d3.scaleBand()
    .domain(cities)
    .range([0, innerWidth])
    .padding(0.2);

  const y = d3.scaleLinear()
    .domain([0, 1])
    .range([innerHeight, 0]);

  const line = d3.line()
    .x(d => x(d.city) + x.bandwidth() / 2)
    .y(d => y(d.neg_rate));

  const tooltip = d3.select("#tooltip");

  function formatPercent(v) {
    return (v * 100).toFixed(1) + "%";
  }

  function showTooltip(event, d, type) {
    const pos = formatPercent(d.pos_rate);
    const neg = formatPercent(d.neg_rate);
    tooltip
      .style("opacity", 1)
      .html(`
        <strong>${d.city}</strong><br/>
        Tích cực: ${pos}<br/>
        Tiêu cực: ${neg}<br/>
        Tổng review: ${d.total_reviews}
      `)
      .style("left", (event.pageX + 12) + "px")
      .style("top", (event.pageY - 28) + "px");
  }

  function hideTooltip() {
    tooltip.style("opacity", 0);
  }

  // axes
  g.append("g")
    .attr("transform", `translate(0,${innerHeight})`)
    .call(d3.axisBottom(x))
    .selectAll("text")
    .attr("text-anchor", "end")
    .attr("transform", "rotate(-30)")
    .attr("dx", "-0.6em")
    .attr("dy", "0.1em");

  g.append("g")
    .call(d3.axisLeft(y).ticks(5).tickFormat(d3.format(".0%")))
    .append("text")
    .attr("transform", "rotate(-90)")
    .attr("x", -innerHeight / 2)
    .attr("y", -50)
    .attr("fill", "#111")
    .attr("font-weight", "bold")
    .attr("text-anchor", "middle")
    .text("Tỷ lệ đánh giá");

  // bars positive
  g.selectAll("rect.pos-bar")
    .data(data)
    .join("rect")
    .attr("class", "pos-bar")
    .attr("x", d => x(d.city))
    .attr("y", y(0))
    .attr("width", x.bandwidth())
    .attr("height", 0)
    .attr("fill", "#22c55e")
    .attr("fill-opacity", 0.8)
    .on("mouseover", (event, d) => showTooltip(event, d, "pos"))
    .on("mousemove", showTooltip)
    .on("mouseout", hideTooltip)
    .transition()
    .duration(600)
    .attr("y", d => y(d.pos_rate))
    .attr("height", d => innerHeight - y(d.pos_rate));

  // line negative
  g.append("path")
    .datum(data)
    .attr("fill", "none")
    .attr("stroke", "#f97316")
    .attr("stroke-width", 2)
    .attr("d", line)
    .attr("stroke-opacity", 0)
    .transition()
    .duration(600)
    .attr("stroke-opacity", 1);

  // dots for negative
  g.selectAll("circle.neg-dot")
    .data(data)
    .join("circle")
    .attr("class", "neg-dot")
    .attr("cx", d => x(d.city) + x.bandwidth() / 2)
    .attr("cy", d => y(d.neg_rate))
    .attr("r", 0)
    .attr("fill", "#f97316")
    .on("mouseover", (event, d) => showTooltip(event, d, "neg"))
    .on("mousemove", showTooltip)
    .on("mouseout", hideTooltip)
    .transition()
    .duration(600)
    .attr("r", 4);

  // legend
  const legend = svg.append("g")
    .attr("transform", `translate(${margin.left},${margin.top - 10})`);

  const items = [
    { color: "#22c55e", label: "Tỷ lệ tích cực (bar)" },
    { color: "#f97316", label: "Tỷ lệ tiêu cực (line)" }
  ];

  legend.selectAll("g.legend-item")
    .data(items)
    .join("g")
    .attr("class", "legend-item")
    .attr("transform", (d, i) => `translate(${i * 200},0)`)
    .each(function (d) {
      const group = d3.select(this);
      group.append("rect")
        .attr("x", 0)
        .attr("y", -10)
        .attr("width", 14)
        .attr("height", 14)
        .attr("rx", 3)
        .attr("fill", d.color);

      group.append("text")
        .attr("x", 22)
        .attr("y", 2)
        .style("font-size", "12px")
        .text(d.label);
    });
}

window.renderAccommodationCitySentimentChart = renderAccommodationCitySentimentChart;
