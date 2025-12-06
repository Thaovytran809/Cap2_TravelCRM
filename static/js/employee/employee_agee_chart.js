window.renderEmployeeAgeChart = async function({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  const svgWidth = width || mount.clientWidth || 900;
  const svgHeight = height || 500;

  let payload;
  try {
      const res = await fetch(apiUrl, { credentials: "same-origin" });
      payload = await res.json();
  } catch(e) {
      mount.innerHTML = "<p>Lỗi tải dữ liệu tuổi nhân viên.</p>";
      return;
  }

  const data = (payload.items || []).map(d => ({
      age_group: d.age_group,
      count: +d.count
  }));

  if (!data.length) {
      mount.innerHTML = "<p>Chưa có dữ liệu tuổi nhân viên.</p>";
      return;
  }

  // 🧹 Xóa SVG cũ
  d3.select(`#${mountId}`).select("svg").remove();

  const margin = { top: 30, right: 20, bottom: 80, left: 60 };
  const innerWidth = svgWidth - margin.left - margin.right;
  const innerHeight = svgHeight - margin.top - margin.bottom;

  const x = d3.scaleBand()
      .domain(data.map(d => d.age_group))
      .range([0, innerWidth])
      .padding(0.2);

  const y = d3.scaleLinear()
      .domain([0, d3.max(data, d => d.count)]).nice()
      .range([innerHeight, 0]);

  const svg = d3.select(`#${mountId}`)
      .append("svg")
      .attr("width", svgWidth)
      .attr("height", svgHeight)
      .style("background", "#fff");

  const g = svg.append("g")
      .attr("transform", `translate(${margin.left},${margin.top})`);

  // 🌿 Gradient xanh lá cây
  const defs = svg.append("defs");
  const gradient = defs.append("linearGradient")
      .attr("id", "greenGradient")
      .attr("x1", "0%")
      .attr("y1", "0%")
      .attr("x2", "0%")
      .attr("y2", "100%");

  gradient.append("stop").attr("offset", "0%").attr("stop-color", "#4ade80"); // xanh nhạt
  gradient.append("stop").attr("offset", "100%").attr("stop-color", "#15803d"); // xanh đậm

  const tooltip = d3.select("body").append("div")
      .attr("id", "tooltip")
      .style("position", "absolute")
      .style("padding", "6px 12px")
      .style("background", "rgba(0,0,0,0.7)")
      .style("color", "#fff")
      .style("border-radius", "4px")
      .style("font-size", "12px")
      .style("pointer-events", "none")
      .style("opacity", 0);

  // 🟩 Vẽ cột với gradient
  g.selectAll("rect")
      .data(data)
      .join("rect")
      .attr("x", d => x(d.age_group))
      .attr("y", d => y(d.count))
      .attr("width", x.bandwidth())
      .attr("height", d => innerHeight - y(d.count))
      .attr("fill", "url(#greenGradient)")
      .on("mousemove", (event, d) => {
          tooltip.style("opacity", 1)
                 .html(`<b>${d.age_group}</b><br>${d.count} nhân viên`)
                 .style("left", event.pageX + 10 + "px")
                 .style("top", event.pageY - 30 + "px");
      })
      .on("mouseleave", () => tooltip.style("opacity", 0));

  // 🧭 Trục X
  g.append("g")
      .attr("transform", `translate(0,${innerHeight})`)
      .call(d3.axisBottom(x))
      .selectAll("text")
      .attr("transform", "rotate(-45)")
      .style("text-anchor", "end")
      .style("font-size", "12px");

  // 🧭 Trục Y
  g.append("g")
      .call(d3.axisLeft(y).ticks(6))
      .selectAll("text")
      .style("font-size", "12px");

  // 🏷️ Label trên cột
  g.selectAll("text.bar-label")
      .data(data)
      .join("text")
      .attr("class", "bar-label")
      .attr("x", d => x(d.age_group) + x.bandwidth() / 2)
      .attr("y", d => y(d.count) - 5)
      .attr("text-anchor", "middle")
      .text(d => d.count)
      .style("fill", "#065f46")
      .style("font-size", "12px")
      .style("font-weight", "bold");
};
