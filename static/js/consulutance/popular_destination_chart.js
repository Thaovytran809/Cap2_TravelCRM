function renderPopularDestinationChart(config) {
  const { apiUrl, mountId, width = 600, height = 400 } = config;

  console.log("🎨 Rendering Popular Destinations Chart...");

  d3.select(`#${mountId}`).selectAll("svg").remove();

  d3.json(apiUrl).then(data => {
    if (!data || data.length === 0) {
      console.warn("⚠️ No data returned from API:", apiUrl);
      return;
    }

    console.log("📊 Data received:", data);

    const margin = { top: 30, right: 20, bottom: 0, left: 100 };
    const chartWidth = width - margin.left - margin.right;
    const chartHeight = height - margin.top - margin.bottom;

    const svg = d3.select(`#${mountId}`)
      .append("svg")
      .attr("width", width)
      .attr("height", height)
      .append("g")
      .attr("transform", `translate(${margin.left},${margin.top})`);

    // 🎨 Gradient xanh lá cây
    const defs = svg.append("defs");
    const gradient = defs.append("linearGradient")
      .attr("id", "greenGradient")
      .attr("x1", "0%").attr("x2", "100%")
      .attr("y1", "0%").attr("y2", "0%");
    gradient.append("stop").attr("offset", "0%").attr("stop-color", "#16a34a"); // xanh đậm
    gradient.append("stop").attr("offset", "100%").attr("stop-color", "#86efac"); // xanh nhạt

    const x = d3.scaleLinear()
      .domain([0, d3.max(data, d => d.count)])
      .range([0, chartWidth])
      .nice();

    const y = d3.scaleBand()
      .domain(data.map(d => d.destination))
      .range([0, chartHeight])
      .padding(0.3);

    // 🧰 Tooltip
    const tooltip = d3.select("body")
      .append("div")
      .attr("class", "tooltip")
      .style("opacity", 0)
      .style("position", "absolute")
      .style("background", "white")
      .style("padding", "8px 10px")
      .style("border", "1px solid #ccc")
      .style("border-radius", "8px")
      .style("box-shadow", "0 2px 6px rgba(0,0,0,0.15)")
      .style("font-size", "13px");

    // 🟩 Vẽ thanh với gradient
    svg.selectAll("rect")
      .data(data)
      .enter()
      .append("rect")
      .attr("y", d => y(d.destination))
      .attr("height", y.bandwidth())
      .attr("x", 0)
      .attr("width", d => x(d.count))
      .attr("fill", "url(#greenGradient)")
      .attr("rx", 6)
      .on("mouseover", function(event, d) {
        tooltip.transition().duration(200).style("opacity", 1);
        tooltip.html(`<b>${d.destination}</b><br>${d.count} lượt tư vấn`)
          .style("left", `${event.pageX + 10}px`)
          .style("top", `${event.pageY - 35}px`);
        d3.select(this).attr("fill", "#15803d"); 
      })
      .on("mousemove", function(event) {
        tooltip.style("left", `${event.pageX + 10}px`)
               .style("top", `${event.pageY - 35}px`);
      })
      .on("mouseout", function() {
        tooltip.transition().duration(200).style("opacity", 0);
        d3.select(this).attr("fill", "url(#greenGradient)");
      });

    // 🏷️ Hiển thị giá trị
    svg.selectAll("text.value")
      .data(data)
      .enter()
      .append("text")
      .attr("class", "value")
      .attr("x", d => x(d.count) + 5)
      .attr("y", d => y(d.destination) + y.bandwidth() / 1.6)
      .text(d => d.count)
      .style("font-size", "13px")
      .style("fill", "#333");

    // 🧭 Trục Y — hiển thị tên địa điểm
    svg.append("g")
      .call(d3.axisLeft(y))
      .selectAll("text")
      .style("font-size", "13px")
      .style("fill", "#333");
  }).catch(err => {
    console.error(" Error fetching chart data:", err);
  });
}
