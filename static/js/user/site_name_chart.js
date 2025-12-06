async function renderSiteNameChart({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  // 1. Lấy kích thước responsive từ tham số truyền vào
  const svgWidth = width || mount.clientWidth || 300;
  const svgHeight = height || 300; // Chiều cao nên là 300px để khớp với Card

  let payload;
  try {
    const res = await fetch(apiUrl, { credentials: "same-origin" });
    payload = await res.json();
  } catch (e) {
    mount.innerHTML = "<p>Không thể tải dữ liệu từ API.</p>";
    return;
  }

  const data = payload.sites || [];
  if (!data.length) {
    d3.select(`#${mountId}`).select("svg").remove();
    mount.innerHTML = "<p>Không có dữ liệu địa điểm.</p>";
    return;
  }
  
  // Rất quan trọng: Xóa SVG cũ trước khi vẽ lại (cho resize)
  d3.select(`#${mountId}`).select("svg").remove();

  // --- 2. ĐỊNH NGHĨA MARGIN VÀ KÍCH THƯỚC VÙNG VẼ BÊN TRONG ---
  // Margin an toàn để tạo khoảng trống giữa bubble và viền Card
  const margin = { top: 10, right: 10, bottom: 10, left: 10 }; 
  const innerWidth = svgWidth - margin.left - margin.right;
  const innerHeight = svgHeight - margin.top - margin.bottom;

  const svg = d3.select(`#${mountId}`).append("svg")
    .attr("width", svgWidth) // Sử dụng kích thước SVG TỔNG THỂ
    .attr("height", svgHeight);

  const tooltip = d3.select("#tooltip");

  const color5 = d3.scaleOrdinal(d3.schemeGreens[5]);
  
  // --- 3. PACK SỬ DỤNG KÍCH THƯỚC VÙNG VẼ BÊN TRONG ---
  // pack() size phải dùng innerWidth/innerHeight
  const pack = d3.pack().size([innerWidth, innerHeight]).padding(10); 
  const root = d3.hierarchy({children: data}).sum(d => d.count);
  const nodes = pack(root).leaves();

  // --- 4. DỊCH CHUYỂN NHÓM (g) ĐỂ TẠO MARGIN ---
  // g5 được dịch chuyển bằng giá trị margin (10, 10)
  const g5 = svg.append("g")
    .attr("transform", `translate(${margin.left}, ${margin.top})`); // Sửa: Dùng margin.left và margin.top

  // Vẽ bubble
  g5.selectAll("circle")
    .data(nodes)
    .enter()
    .append("circle")
    .attr("cx", d => d.x) // cx, cy đã được d3.pack tính toán đúng trong innerWidth/innerHeight
    .attr("cy", d => d.y)
    .attr("r", d => d.r)
    .attr("fill", (d,i) => color5(i))
    .on("mousemove", (event,d) => {
      tooltip.style("opacity", 1)
        .html(`<b>${d.data.site}</b><br>${d.data.count} khách`)
        .style("left", event.pageX + 10 + "px")
        .style("top", event.pageY - 30 + "px");
    })
    .on("mouseout", () => tooltip.style("opacity", 0));

  // Label trên bubble
  g5.selectAll("text")
    .data(nodes)
    .enter()
    .append("text")
    .attr("x", d=>d.x)
    .attr("y", d=>d.y)
    .attr("text-anchor","middle")
    .attr("dy","0.3em")
    .text(d=>d.data.site) // Đảm bảo hiển thị tên địa điểm
    .style("fill","#fff")
    .style("font-size", d=> {
        // Giới hạn font size để tránh tràn ra khỏi bubble nhỏ
        const calculatedSize = Math.max(8, d.r / 4);
        return `${Math.min(calculatedSize, 14)}px`;
    })
    .style("font-weight", "600")
    .style("pointer-events","none");
}

window.renderSiteNameChart = renderSiteNameChart;