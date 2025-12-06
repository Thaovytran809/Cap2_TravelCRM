// static/js/charts/destination_best_season_donut.js
async function renderDestinationBestSeasonDonut({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  const svgWidth = width || mount.clientWidth || 360;
  const svgHeight = height || 360;
  const radius = Math.min(svgWidth, svgHeight) / 2 - 10;

  let payload;
  try {
    const res = await fetch(apiUrl, { credentials: "same-origin" });
    payload = await res.json();
  } catch (e) {
    mount.innerHTML = "<p>Lỗi tải dữ liệu.</p>";
    return;
  }

  const data = (payload && payload.items) ? payload.items : [];
  const total = payload && payload.total ? payload.total : d3.sum(data, d => d.count || 0);

  mount.innerHTML = "";
  if (!data.length) {
    mount.innerHTML = "<p class='text-muted'>Không có dữ liệu.</p>";
    return;
  }

  const svg = d3.select(mount)
    .append("svg")
    .attr("width", svgWidth)
    .attr("height", svgHeight)
    .append("g")
    .attr("transform", `translate(${svgWidth / 2},${svgHeight / 2})`);

  const color = d3.scaleOrdinal()
    .domain(data.map(d => d.label))
    .range(["#22c55e", "#4ade80", "#bbf7d0", "#0f766e", "#166534", "#86efac"]);

  const pie = d3.pie()
    .sort(null)
    .value(d => d.count || 0);

  const arc = d3.arc()
    .innerRadius(radius * 0.55)
    .outerRadius(radius);

  const tooltip = d3.select("#tooltip");

  const arcs = svg.selectAll("path.slice")
    .data(pie(data))
    .join("path")
    .attr("class", "slice")
    .attr("fill", d => color(d.data.label))
    .attr("stroke", "#ffffff")
    .attr("stroke-width", 1)
    .each(function (d) { this._current = d; })
    .on("mouseover", function (event, d) {
      const pct = total ? ((d.data.count / total) * 100).toFixed(1) : "0";
      tooltip
        .style("opacity", 1)
        .html(`
          <strong>${d.data.label}</strong><br/>
          Số điểm đến: ${d.data.count}<br/>
          Tỷ lệ: ${pct}%
        `)
        .style("left", (event.pageX + 12) + "px")
        .style("top", (event.pageY - 28) + "px");
    })
    .on("mousemove", (event, d) => {
      tooltip
        .style("left", (event.pageX + 12) + "px")
        .style("top", (event.pageY - 28) + "px");
    })
    .on("mouseout", () => tooltip.style("opacity", 0))
    .transition()
    .duration(600)
    .attrTween("d", function (d) {
      const i = d3.interpolate(this._current, d);
      this._current = i(0);
      return t => arc(i(t));
    });

  // labels
  const labelArc = d3.arc()
    .innerRadius(radius * 0.8)
    .outerRadius(radius * 0.9);

  svg.selectAll("text.label")
    .data(pie(data))
    .join("text")
    .attr("class", "label")
    .attr("transform", d => `translate(${labelArc.centroid(d)})`)
    .attr("text-anchor", "middle")
    .style("font-size", "11px")
    .text(d => d.data.label);

  // inner text
  svg.append("text")
    .attr("text-anchor", "middle")
    .attr("y", 4)
    .style("font-size", "14px")
    .style("font-weight", "bold")
    .text("Best season");
}

window.renderDestinationBestSeasonDonut = renderDestinationBestSeasonDonut;
