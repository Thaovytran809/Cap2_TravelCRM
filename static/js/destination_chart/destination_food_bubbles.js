// static/js/charts/destination_food_bubbles.js
async function renderDestinationFoodBubbles({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  const svgWidth = width || mount.clientWidth || 360;
  const svgHeight = height || 360;
  const margin = { top: 10, right: 10, bottom: 10, left: 10 };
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

  const maxCount = d3.max(data, d => d.count) || 1;

  const pack = d3.pack()
    .size([innerWidth, innerHeight])
    .padding(4);

  const root = d3.hierarchy({ children: data })
    .sum(d => d.count || 0);

  const nodes = pack(root).leaves();

  const svg = d3.select(mount)
    .append("svg")
    .attr("width", svgWidth)
    .attr("height", svgHeight)
    .append("g")
    .attr("transform", `translate(${margin.left},${margin.top})`);

  const color = d3.scaleSequential()
    .domain([0, maxCount])
    .interpolator(d3.interpolateOranges);

  const tooltip = d3.select("#tooltip");

  const node = svg.selectAll("g.food-node")
    .data(nodes)
    .join("g")
    .attr("class", "food-node")
    .attr("transform", d => `translate(${d.x},${d.y})`)
    .on("mouseover", function (event, d) {
      const datum = d.data;
      tooltip
        .style("opacity", 1)
        .html(`
          <strong>${datum.label}</strong><br/>
          Số lần xuất hiện: ${datum.count}<br/>
          Quốc gia mẫu: ${datum.country || "N/A"}
        `)
        .style("left", (event.pageX + 12) + "px")
        .style("top", (event.pageY - 28) + "px");
    })
    .on("mousemove", (event, d) => {
      tooltip
        .style("left", (event.pageX + 12) + "px")
        .style("top", (event.pageY - 28) + "px");
    })
    .on("mouseout", () => tooltip.style("opacity", 0));

  node.append("circle")
    .attr("r", 0)
    .attr("fill", d => color(d.data.count))
    .attr("fill-opacity", 0.9)
    .attr("stroke", "#7c2d12")
    .attr("stroke-width", 0.8)
    .transition()
    .duration(600)
    .attr("r", d => d.r);

  node.append("text")
    .attr("text-anchor", "middle")
    .attr("dy", "0.35em")
    .style("font-size", "11px")
    .style("fill", "#450a0a")
    .text(d => d.data.label)
    .call(text => text.each(function (d) {
      const self = d3.select(this);
      const maxWidth = d.r * 1.6;
      let label = d.data.label;
      while (this.getComputedTextLength() > maxWidth && label.length > 3) {
        label = label.slice(0, -1);
        self.text(label + "…");
      }
    }));
}

window.renderDestinationFoodBubbles = renderDestinationFoodBubbles;
