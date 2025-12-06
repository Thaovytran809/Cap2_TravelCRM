// static/js/charts/destination_budget_treemap.js
async function renderDestinationBudgetTreemap({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  const svgWidth = width || mount.clientWidth || 600;
  const svgHeight = height || 400;
  const margin = { top: 20, right: 10, bottom: 10, left: 10 };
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

  const root = d3.hierarchy({
    name: "budget",
    children: data.map(d => ({ name: d.label || d.budget_level || "N/A", value: d.count || 0 }))
  }).sum(d => d.value);

  d3.treemap()
    .size([innerWidth, innerHeight])
    .paddingInner(4)(root);

  const svg = d3.select(mount)
    .append("svg")
    .attr("width", svgWidth)
    .attr("height", svgHeight);

  const g = svg.append("g")
    .attr("transform", `translate(${margin.left},${margin.top})`);

  const color = d3.scaleOrdinal()
    .domain(root.leaves().map(d => d.data.name))
    .range(["#22c55e", "#86efac", "#0f766e", "#bbf7d0", "#4ade80", "#15803d"]);

  const tooltip = d3.select("#tooltip");

  g.selectAll("g.node")
    .data(root.leaves())
    .join("g")
    .attr("class", "node")
    .attr("transform", d => `translate(${d.x0},${d.y0})`)
    .each(function (d) {
      const node = d3.select(this);
      node.append("rect")
        .attr("width", Math.max(0, d.x1 - d.x0))
        .attr("height", Math.max(0, d.y1 - d.y0))
        .attr("rx", 6)
        .attr("fill", color(d.data.name))
        .attr("fill-opacity", 0.85)
        .attr("stroke", "#ffffff")
        .on("mouseover", (event) => {
          tooltip
            .style("opacity", 1)
            .html(`
              <strong>${d.data.name}</strong><br/>
              Số điểm đến: ${d.data.value}
            `)
            .style("left", (event.pageX + 12) + "px")
            .style("top", (event.pageY - 28) + "px");
        })
        .on("mousemove", (event) => {
          tooltip
            .style("left", (event.pageX + 12) + "px")
            .style("top", (event.pageY - 28) + "px");
        })
        .on("mouseout", () => tooltip.style("opacity", 0));

      node.append("text")
        .attr("x", 8)
        .attr("y", 18)
        .style("font-size", "12px")
        .style("font-weight", "600")
        .style("fill", "#052e16")
        .text(d.data.name);

      node.append("text")
        .attr("x", 8)
        .attr("y", 34)
        .style("font-size", "11px")
        .style("fill", "#064e3b")
        .text(d.data.value);
    });
}

window.renderDestinationBudgetTreemap = renderDestinationBudgetTreemap;
