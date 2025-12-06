// static/js/charts/destination_language_treemap.js
async function renderDestinationLanguageTreemap({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  const svgWidth = width || mount.clientWidth || 360;
  const svgHeight = height || 360;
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
    name: "languages",
    children: data.map(d => ({ name: d.label || "N/A", value: d.count || 0 }))
  }).sum(d => d.value);

  d3.treemap()
    .size([innerWidth, innerHeight])
    .paddingInner(3)(root);

  const svg = d3.select(mount)
    .append("svg")
    .attr("width", svgWidth)
    .attr("height", svgHeight);

  const g = svg.append("g")
    .attr("transform", `translate(${margin.left},${margin.top})`);

  const color = d3.scaleOrdinal()
    .domain(root.leaves().map(d => d.data.name))
    .range(["#0ea5e9", "#22c55e", "#a855f7", "#f97316", "#06b6d4", "#facc15", "#34d399"]);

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
        .attr("fill-opacity", 0.9)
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
        .attr("x", 6)
        .attr("y", 16)
        .style("font-size", "11px")
        .style("font-weight", "600")
        .style("fill", "#0f172a")
        .text(d.data.name)
        .call(text => text.each(function () {
          const self = d3.select(this);
          const rectWidth = d.x1 - d.x0;
          const textLength = this.getComputedTextLength();
          if (textLength > rectWidth - 10) {
            self.text(self.text().slice(0, Math.floor(rectWidth / 7)) + "…");
          }
        }));

      node.append("text")
        .attr("x", 6)
        .attr("y", 32)
        .style("font-size", "10px")
        .style("fill", "#1e293b")
        .text(d.data.value);
    });
}

window.renderDestinationLanguageTreemap = renderDestinationLanguageTreemap;
