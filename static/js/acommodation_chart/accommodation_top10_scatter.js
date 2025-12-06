// static/js/charts/accommodation_top10_scatter.js
async function renderAccommodationTop10Scatter({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  const svgWidth = width || mount.clientWidth || 600;
  const svgHeight = height || 400;
  const margin = { top: 30, right: 20, bottom: 55, left: 70 };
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

  const xMax = d3.max(data, d => d.x) || 0;
  const yMax = d3.max(data, d => d.y) || 10;
  const rMax = d3.max(data, d => d.r) || 1;

  const x = d3.scaleLinear()
    .domain([0, xMax * 1.1])
    .range([0, innerWidth]);

  const y = d3.scaleLinear()
    .domain([0, yMax * 1.1])
    .range([innerHeight, 0]);

  const r = d3.scaleSqrt()
    .domain([0, rMax])
    .range([4, 24]);

  const color = d3.scaleSequential()
    .domain([0, yMax])
    .interpolator(d3.interpolateGreens);

  g.append("g")
    .attr("transform", `translate(0,${innerHeight})`)
    .call(d3.axisBottom(x).ticks(6))
    .append("text")
    .attr("x", innerWidth / 2)
    .attr("y", 40)
    .attr("fill", "#111")
    .attr("text-anchor", "middle")
    .attr("font-weight", "bold")
    .text("Giá trung bình (price_avg)");

  g.append("g")
    .call(d3.axisLeft(y).ticks(6))
    .append("text")
    .attr("transform", "rotate(-90)")
    .attr("x", -innerHeight / 2)
    .attr("y", -45)
    .attr("fill", "#111")
    .attr("text-anchor", "middle")
    .attr("font-weight", "bold")
    .text("Điểm đánh giá (average_score)");

  const tooltip = d3.select("#tooltip");

  function showTooltip(event, d) {
    tooltip
      .style("opacity", 1)
      .html(`
        <strong>${d.hotel_name || "Khách sạn"}</strong><br/>
        ${d.tooltip || ""}<br/>
        Giá: ${d.x?.toLocaleString() || 0}<br/>
        Điểm: ${d.y}<br/>
        Số review: ${d.r}
      `)
      .style("left", (event.pageX + 12) + "px")
      .style("top", (event.pageY - 28) + "px");
  }

  function hideTooltip() {
    tooltip.style("opacity", 0);
  }

  g.selectAll("circle.point")
    .data(data)
    .join("circle")
    .attr("class", "point")
    .attr("cx", d => x(d.x))
    .attr("cy", d => y(d.y))
    .attr("r", 0)
    .attr("fill", d => color(d.y))
    .attr("fill-opacity", 0.8)
    .attr("stroke", "#065f46")
    .attr("stroke-width", 1)
    .on("mouseover", function (event, d) {
      d3.select(this).attr("stroke-width", 2).attr("fill-opacity", 1);
      showTooltip(event, d);
    })
    .on("mousemove", showTooltip)
    .on("mouseout", function (event, d) {
      d3.select(this).attr("stroke-width", 1).attr("fill-opacity", 0.8);
      hideTooltip();
    })
    .transition()
    .duration(600)
    .attr("r", d => r(d.r));

  // legend bubble
  const legend = g.append("g")
    .attr("transform", `translate(${innerWidth - 120}, 0)`);

  [rMax / 5, rMax / 2, rMax].forEach((val, i) => {
    const rr = r(val);
    const yPos = 20 + i * (rr * 2 + 6);
    legend.append("circle")
      .attr("cx", 0)
      .attr("cy", yPos)
      .attr("r", rr)
      .attr("fill", "none")
      .attr("stroke", "#4b5563");

    legend.append("text")
      .attr("x", rr + 8)
      .attr("y", yPos + 4)
      .style("font-size", "11px")
      .text(`${Math.round(val)} reviews`);
  });
}

window.renderAccommodationTop10Scatter = renderAccommodationTop10Scatter;
