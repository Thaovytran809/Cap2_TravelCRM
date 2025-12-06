async function renderEmployeeAgeVsConsultationChart({ apiUrl, mountId, width, height }) {
    const mount = document.getElementById(mountId);
    if (!mount) return;

    let payload;
    try {
        const res = await fetch(apiUrl, { credentials: "same-origin" });
        payload = await res.json();
    } catch (e) {
        mount.innerHTML = "<p>Lỗi tải dữ liệu.</p>";
        return;
    }

    const data = payload.items || [];
    if (!data.length) {
        mount.innerHTML = "<p>Chưa có dữ liệu để hiển thị.</p>";
        return;
    }

    d3.select(`#${mountId}`).select("svg").remove();

    const svgWidth = width || mount.clientWidth;
    const svgHeight = height || mount.clientHeight;
    const margin = { top: 20, right: 20, bottom: 50, left: 60 };
    const innerWidth = svgWidth - margin.left - margin.right;
    const innerHeight = svgHeight - margin.top - margin.bottom;

    const svg = d3.select(`#${mountId}`)
        .append("svg")
        .attr("width", svgWidth)
        .attr("height", svgHeight)
        .style("background", "#fff");

    const g = svg.append("g").attr("transform", `translate(${margin.left},${margin.top})`);

    // Scale X: tuổi nhân viên
    const x = d3.scaleLinear()
        .domain([d3.min(data, d => d.age) - 1, d3.max(data, d => d.age) + 1])
        .range([0, innerWidth]);

    // Scale Y: số lượt tư vấn
    const y = d3.scaleLinear()
        .domain([0, d3.max(data, d => d.count_consultation) + 5])
        .range([innerHeight, 0]);

    // Axes
    g.append("g")
        .attr("transform", `translate(0,${innerHeight})`)
        .call(d3.axisBottom(x).ticks(10))
        .append("text")
        .attr("x", innerWidth / 2)
        .attr("y", 35)
        .attr("fill", "black")
        .attr("text-anchor", "middle")
        .text("Tuổi");

    g.append("g")
        .call(d3.axisLeft(y))
        .append("text")
        .attr("transform", "rotate(-90)")
        .attr("x", -innerHeight / 2)
        .attr("y", -45)
        .attr("fill", "black")
        .attr("text-anchor", "middle")
        .text("Số lượt tư vấn");

    // Tooltip
    d3.select("#tooltip").remove();
    const tooltip = d3.select("body").append("div")
        .attr("id", "tooltip")
        .style("position", "absolute")
        .style("pointer-events", "none")
        .style("background", "#111")
        .style("color", "#fff")
        .style("padding", "6px 8px")
        .style("border-radius", "6px")
        .style("font-size", "12px")
        .style("opacity", 0)
        .style("transition", "opacity .15s");

    // Gradient màu xanh lá dựa theo count_consultation
    const maxCount = d3.max(data, d => d.count_consultation);
    const colorScale = d3.scaleLinear()
        .domain([0, maxCount])
        .range(["#b7e4c7", "#1b5e20"]); // xanh nhạt -> xanh đậm

    // Vẽ scatter points
    g.selectAll("circle")
        .data(data)
        .join("circle")
        .attr("cx", d => x(d.age))
        .attr("cy", d => y(d.count_consultation))
        .attr("r", 6)
        .attr("fill", d => colorScale(d.count_consultation))
        .attr("opacity", 0.8)
        .on("mouseover", (event, d) => {
            tooltip.style("opacity", 1)
                .html(`${d.emp_name}<br>Tuổi: ${d.age}<br>Số lượt tư vấn: ${d.count_consultation}`)
                .style("left", (event.pageX + 15) + "px")
                .style("top", (event.pageY - 28) + "px");
        })
        .on("mousemove", (event) => {
            tooltip.style("left", (event.pageX + 15) + "px")
                   .style("top", (event.pageY - 28) + "px");
        })
        .on("mouseout", () => tooltip.style("opacity", 0));
}

// Gán vào window để gọi bên ngoài
window.renderEmployeeAgeVsConsultationChart = renderEmployeeAgeVsConsultationChart;
