// static/js/charts/accommodation_city_avgs_chart.js
async function renderAccommodationCityAvgsChart({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  const svgWidth = width || mount.clientWidth || 600;
  const svgHeight = height || 400;
  const margin = { top: 30, right: 50, bottom: 70, left: 70 };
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
  const x0 = d3.scaleBand()
    .domain(cities)
    .range([0, innerWidth])
    .paddingInner(0.2);

  const subGroups = ["avg_price", "avg_score"];
  const x1 = d3.scaleBand()
    .domain(subGroups)
    .range([0, x0.bandwidth()])
    .padding(0.1);

  const maxPrice = d3.max(data, d => d.avg_price) || 0;
  const yLeft = d3.scaleLinear()
    .domain([0, maxPrice * 1.1])
    .range([innerHeight, 0]);

  const yRight = d3.scaleLinear()
    .domain([0, 10])
    .range([innerHeight, 0]);

  const color = d3.scaleOrdinal()
    .domain(subGroups)
    .range(["#22c55e", "#0f766e"]);

  // axes
  g.append("g")
    .attr("transform", `translate(0,${innerHeight})`)
    .call(d3.axisBottom(x0))
    .selectAll("text")
    .attr("text-anchor", "end")
    .attr("transform", "rotate(-30)")
    .attr("dx", "-0.6em")
    .attr("dy", "0.1em");

  g.append("g")
    .call(d3.axisLeft(yLeft).ticks(6))
    .append("text")
    .attr("transform", "rotate(-90)")
    .attr("x", -innerHeight / 2)
    .attr("y", -50)
    .attr("fill", "#111")
    .attr("font-weight", "bold")
    .attr("text-anchor", "middle")
    .text("Giá trung bình");

  g.append("g")
    .attr("transform", `translate(${innerWidth},0)`)
    .call(d3.axisRight(yRight).ticks(5))
    .append("text")
    .attr("transform", "rotate(-90)")
    .attr("x", -innerHeight / 2)
    .attr("y", 40)
    .attr("fill", "#111")
    .attr("font-weight", "bold")
    .attr("text-anchor", "middle")
    .text("Điểm trung bình");

  const tooltip = d3.select("#tooltip");

  function showTooltip(event, d, key) {
    const title = key === "avg_price" ? "Giá trung bình" : "Điểm trung bình";
    const val = key === "avg_price" ? d.avg_price : d.avg_score;
    tooltip
      .style("opacity", 1)
      .html(`
        <strong>${d.city}</strong><br/>
        ${title}: ${val.toFixed(2)}<br/>
        Số khách sạn: ${d.n}
      `)
      .style("left", (event.pageX + 12) + "px")
      .style("top", (event.pageY - 28) + "px");
  }

  function hideTooltip() {
    tooltip.style("opacity", 0);
  }

  // bars for avg_price
  g.selectAll("g.city-group")
    .data(data)
    .join("g")
    .attr("class", "city-group")
    .attr("transform", d => `translate(${x0(d.city)},0)`)
    .each(function (d) {
      const group = d3.select(this);

      // avg_price bar
      group.append("rect")
        .attr("x", x1("avg_price"))
        .attr("y", yLeft(0))
        .attr("width", x1.bandwidth())
        .attr("height", 0)
        .attr("fill", color("avg_price"))
        .on("mouseover", (event) => showTooltip(event, d, "avg_price"))
        .on("mousemove", (event) => showTooltip(event, d, "avg_price"))
        .on("mouseout", hideTooltip)
        .transition()
        .duration(600)
        .attr("y", yLeft(d.avg_price))
        .attr("height", innerHeight - yLeft(d.avg_price));

      // avg_score line marker (small bar)
      group.append("rect")
        .attr("x", x1("avg_score"))
        .attr("y", yRight(0))
        .attr("width", x1.bandwidth())
        .attr("height", 0)
        .attr("fill", color("avg_score"))
        .on("mouseover", (event) => showTooltip(event, d, "avg_score"))
        .on("mousemove", (event) => showTooltip(event, d, "avg_score"))
        .on("mouseout", hideTooltip)
        .transition()
        .duration(600)
        .attr("y", yRight(d.avg_score))
        .attr("height", innerHeight - yRight(d.avg_score));
    });

  // legend
  const legend = svg.append("g")
    .attr("transform", `translate(${margin.left},${margin.top - 10})`);

  const keys = [
    { key: "avg_price", label: "Giá trung bình" },
    { key: "avg_score", label: "Điểm trung bình" }
  ];

  legend.selectAll("g.legend-item")
    .data(keys)
    .join("g")
    .attr("class", "legend-item")
    .attr("transform", (d, i) => `translate(${i * 160},0)`)
    .each(function (d) {
      const lg = d3.select(this);
      lg.append("rect")
        .attr("x", 0)
        .attr("y", -10)
        .attr("width", 14)
        .attr("height", 14)
        .attr("rx", 3)
        .attr("fill", color(d.key));

      lg.append("text")
        .attr("x", 22)
        .attr("y", 2)
        .style("font-size", "12px")
        .text(d.label);
    });
}

window.renderAccommodationCityAvgsChart = renderAccommodationCityAvgsChart;
