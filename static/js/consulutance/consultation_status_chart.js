function renderConsultationStatusChart(config) {
  const { apiUrl, mountId, width, height } = config;

  d3.json(apiUrl).then(data => {
    d3.select(`#${mountId}`).select("svg").remove();

    const svg = d3.select(`#${mountId}`)
      .append("svg")
      .attr("width", width)
      .attr("height", height)
      .append("g")
      .attr("transform", `translate(${width / 2}, ${height / 2})`);

    const radius = Math.min(width, height) / 2 - 20;

    // 🌿 Tone xanh lá pastel – tối hơn 1 chút
    const maxCount = d3.max(data, d => d.count);
    const color = d3.scaleSequential()
      .domain([0, maxCount])
      .interpolator(
        d3.interpolateRgbBasis([
          "#dff7da", // xanh nhạt hơn bạc hà (light green)
          "#92d990", // xanh non hơi đậm hơn
          "#45b36b"  // xanh lá tươi sâu hơn
        ])
      );

    const pie = d3.pie()
      .sort(null)
      .value(d => d.count);

    const arc = d3.arc()
      .innerRadius(radius * 0.5)
      .outerRadius(radius);

    // Tooltip
    const tooltip = d3.select("body")
      .append("div")
      .style("position", "absolute")
      .style("padding", "6px 10px")
      .style("background", "#fff")
      .style("border", "1px solid #ddd")
      .style("border-radius", "8px")
      .style("font-size", "13px")
      .style("box-shadow", "0 2px 8px rgba(0,0,0,0.1)")
      .style("opacity", 0);

    // Pie chart
    svg.selectAll("path")
      .data(pie(data))
      .enter()
      .append("path")
      .attr("d", arc)
      .attr("fill", d => color(d.data.count))
      .attr("stroke", "#fff")
      .style("stroke-width", "2px")
      .on("mouseover", (event, d) => {
        tooltip.transition().duration(150).style("opacity", 1);
        tooltip.html(`<strong>${d.data.status}</strong><br>${d.data.count} lượt`)
          .style("left", (event.pageX + 10) + "px")
          .style("top", (event.pageY - 28) + "px");
      })
      .on("mousemove", event => {
        tooltip.style("left", (event.pageX + 10) + "px")
               .style("top", (event.pageY - 28) + "px");
      })
      .on("mouseout", () => tooltip.transition().duration(150).style("opacity", 0));

    // Legend
    const legend = svg.append("g")
      .attr("transform", `translate(${-(width / 2) + 20}, ${-(height / 2) + 20})`);

    const legendItem = legend.selectAll(".legend-item")
      .data(data)
      .enter()
      .append("g")
      .attr("class", "legend-item")
      .attr("transform", (d, i) => `translate(0, ${i * 22})`);

    legendItem.append("rect")
      .attr("width", 14)
      .attr("height", 14)
      .attr("fill", d => color(d.count))
      .attr("rx", 3)
      .attr("ry", 3);

    legendItem.append("text")
      .attr("x", 20)
      .attr("y", 12)
      .text(d => `${d.status}: ${d.count}`)
      .style("font-size", "13px")
      .style("fill", "#333");

    // Title
    svg.append("text")
      .attr("text-anchor", "middle")
      .attr("y", -radius - 15)
      .style("font-weight", "600")
      .style("font-size", "16px")
      .style("fill", "#2f7a43")
  });
}
