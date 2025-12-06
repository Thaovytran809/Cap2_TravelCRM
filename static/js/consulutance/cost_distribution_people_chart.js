function renderCostDistributionPeopleChart({ apiUrl, mountId, width = 700, height = 400 }) {
  fetch(apiUrl)
    .then(response => response.json())
    .then(data => {
      const items = data.items.map(d => ({
        people_num: d.people_num,
        avg_cost: +d.avg_cost // đảm bảo là số
      }));

      const margin = { top: 40, right: 30, bottom: 70, left: 90 };

      const svg = d3.select(`#${mountId}`)
        .append("svg")
        .attr("width", width)
        .attr("height", height);

      const x = d3.scaleBand()
        .domain(items.map(d => d.people_num))
        .range([margin.left, width - margin.right])
        .padding(0.25);

      const maxY = d3.max(items, d => d.avg_cost) || 0;
      const y = d3.scaleLinear()
        .domain([0, maxY])
        .nice()
        .range([height - margin.bottom, margin.top]);

      const color = d3.scaleSequential()
        .domain([0, maxY])
        .interpolator(d3.interpolateGreens);

      const tooltip = d3.select("body").append("div")
        .attr("class", "tooltip")
        .style("opacity", 0)
        .style("position", "absolute")
        .style("background", "white")
        .style("padding", "8px")
        .style("border-radius", "6px")
        .style("box-shadow", "0px 0px 6px rgba(0,0,0,0.1)")
        .style("font-size", "13px");

      // Vẽ cột
      svg.selectAll("rect")
        .data(items)
        .enter()
        .append("rect")
        .attr("x", d => x(d.people_num))
        .attr("y", d => y(d.avg_cost))
        .attr("width", x.bandwidth())
        .attr("height", d => y(0) - y(d.avg_cost))
        .attr("fill", d => color(d.avg_cost))
        .on("mouseover", (event, d) => {
          tooltip.style("opacity", 1)
            .html(`
              <b>${d.people_num} người</b><br>
              Chi phí trung bình: ${d3.format(",.0f")(d.avg_cost)}₫
            `)
            .style("left", (event.pageX + 10) + "px")
            .style("top", (event.pageY - 30) + "px");
        })
        .on("mouseout", () => tooltip.style("opacity", 0));

      // ✅ Trục X (hiển thị lại, căn chỉnh nhãn rõ ràng)
      svg.append("g")
        .attr("transform", `translate(0,${height - margin.bottom})`)
        .call(d3.axisBottom(x))
        .selectAll("text")
        .style("font-size", "13px")
        .attr("text-anchor", "middle");

      // ✅ Trục Y – hiển thị gọn và rõ
      const tickVals = d3.ticks(0, maxY, 6);
      svg.append("g")
        .attr("transform", `translate(${margin.left},0)`)
        .call(
          d3.axisLeft(y)
            .tickValues(tickVals)
            .tickFormat(d => d >= 1e6
              ? (d / 1e6).toFixed(1) + "M"
              : d3.format(",.0f")(d))
        )
        .selectAll("text")
        .style("font-size", "13px");

      // ✅ Label trục X
      svg.append("text")
        .attr("x", width / 2)
        .attr("y", height - 20)
        .attr("text-anchor", "middle")
        .style("font-size", "13px")
        .text("Số người trong nhóm du lịch");
    })
    .catch(error => console.error("Error loading chart:", error));
}
