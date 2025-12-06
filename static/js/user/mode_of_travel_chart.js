async function renderModeOfTravelChart({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  const svgWidth = width || mount.clientWidth || 300;
  const svgHeight = height || 300; 

  let payload;
  try {
    const res = await fetch(apiUrl, { credentials: "same-origin" });
    payload = await res.json();
  } catch (e) {
    mount.innerHTML = "<p>Lỗi tải dữ liệu.</p>";
    return;
  }

  const data = payload.modes || [];
  if (!data.length) {
    d3.select(`#${mountId}`).select("svg").remove();
    mount.innerHTML = "<p>Không có dữ liệu phương tiện.</p>";
    return;
  }
  
  d3.select(`#${mountId}`).select("svg").remove();

  // --- 1. ĐỊNH NGHĨA MARGIN VÀ KÍCH THƯỚC VÙNG VẼ BÊN TRONG ---
  // Margin nhỏ để tận dụng không gian nhưng vẫn an toàn
  const margin = { top: 5, right: 5, bottom: 5, left: 5 }; 
  const innerWidth = svgWidth - margin.left - margin.right;
  const innerHeight = svgHeight - margin.top - margin.bottom;

  const svg = d3.select(`#${mountId}`).append("svg")
    .attr("width", svgWidth)
    .attr("height", svgHeight);

  const tooltip = d3.select("#tooltip");

  const color = d3.scaleOrdinal(d3.schemeGreens[5]);
  
  // --- 2. PACK SỬ DỤNG KÍCH THƯỚC VÙNG VẼ BÊN TRONG ---
  const pack = d3.pack().size([innerWidth, innerHeight]).padding(10); 
  const root = d3.hierarchy({children: data}).sum(d => d.count);
  const nodes = pack(root).leaves();

  // --- 3. DỊCH CHUYỂN NHÓM (g) ĐỂ TẠO MARGIN ---
  const g = svg.append("g")
    .attr("transform", `translate(${margin.left}, ${margin.top})`); 

  // --- 4. VẼ BUBBLE (CIRCLES) VÀ GẮN TOOLTIP ---
  g.selectAll("circle")
    .data(nodes)
    .enter()
    .append("circle")
    .attr("cx", d => d.x) 
    .attr("cy", d => d.y)
    .attr("r", d => d.r)
    .attr("fill", (d, i) => color(i))
    .on("mousemove", (event, d) => {
      tooltip.style("opacity", 1)
        .html(`<b>${d.data.mode}</b><br>${d.data.count} khách`)
        .style("left", (event.pageX + 10) + "px")
        .style("top", (event.pageY - 30) + "px");
    })
    .on("mouseout", () => tooltip.style("opacity", 0));

  // --- 5. VẼ VÀ ĐẶT LABEL CHO BUBBLE (FIXED) ---
  g.selectAll("text")
    .data(nodes)
    .enter()
    .append("text")
    .attr("x", d => d.x)
    .attr("y", d => d.y)
    .attr("text-anchor", "middle")
    .attr("dy", "0.3em") // Căn giữa theo chiều dọc
    .text(d => d.data.mode) // <-- THIẾT LẬP NỘI DUNG LABEL
    .style("fill", "#fff")
    .style("font-size", d => {
        // Tối ưu font size: đảm bảo font không lớn hơn 1/3 bán kính hoặc 14px để tránh tràn
        const calculatedSize = Math.max(8, d.r / 4);
        return `${Math.min(calculatedSize, 14)}px`;
    })
    .style("font-weight", "600")
    .style("pointer-events", "none"); // Ngăn chặn text block sự kiện của circle
}
window.renderModeOfTravelChart = renderModeOfTravelChart;