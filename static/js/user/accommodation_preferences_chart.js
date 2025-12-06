async function renderAccommodationPreferencesChart({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  // 1. Lấy kích thước thực tế từ tham số truyền vào (đã được tính toán trong Django template)
  // Nếu mount.clientWidth là 0 (ví dụ: bị ẩn), fallback về một giá trị an toàn
  const chartWidth = width || mount.clientWidth || 350;
  // Chiều cao phải khớp với chiều cao trong CSS (300px)
  const chartHeight = height || 300; 

  let payload;
  try {
    const res = await fetch(apiUrl, { credentials: "same-origin" });
    payload = await res.json();
  } catch (e) {
    mount.innerHTML = "<p>Không thể tải dữ liệu từ API.</p>";
    return;
  }

  const data = payload.preferences || [];
  if (!data.length) {
    // Đảm bảo xóa SVG cũ nếu có
    d3.select(`#${mountId}`).select("svg").remove(); 
    mount.innerHTML = "<p>Không có dữ liệu sở thích chỗ ở.</p>";
    return;
  }

  // 2. ĐỊNH NGHĨA MARGIN VÀ KÍCH THƯỚC VÙNG VẼ THỰC TẾ
  // Cần margin đủ lớn cho các nhãn trục X xoay và nhãn trục Y
  const margin = { top: 20, right: 20, bottom: 80, left: 50 }; 
  
  // Kích thước VÙNG VẼ BÊN TRONG (tức là không gian dành cho các thanh)
  const innerWidth = chartWidth - margin.left - margin.right;
  const innerHeight = chartHeight - margin.top - margin.bottom;

  // 3. KHỞI TẠO SCALE ĐÚNG
  const x = d3.scaleBand()
    // range phải sử dụng kích thước VÙNG VẼ BÊN TRONG (innerWidth)
    .domain(data.map(d => d.type))
    .range([0, innerWidth]) // Bắt đầu từ 0 của vùng trong, kết thúc tại innerWidth
    .padding(0.3);

  const y = d3.scaleLinear()
    .domain([0, d3.max(data, d => d.count) * 1.05]) // Thêm 5% cho khoảng trống trên cùng
    // range phải sử dụng kích thước VÙNG VẼ BÊN TRONG (innerHeight)
    .range([innerHeight, 0]); // range [bottom, top]

  // 4. TẠO SVG VÀ VÙNG VẼ (G)
  // Xóa SVG cũ trước khi vẽ nếu hàm được gọi lại
  d3.select(`#${mountId}`).select("svg").remove(); 

  const svg = d3.select(`#${mountId}`)
    .append("svg")
    .attr("width", chartWidth)
    .attr("height", chartHeight)
    .append("g") // Thêm một nhóm (g) để chứa tất cả các phần tử
    // Dịch chuyển nhóm này để tạo khoảng trống margin
    .attr("transform", `translate(${margin.left}, ${margin.top})`); 

  const tooltip = d3.select("#tooltip");

  // 5. VẼ THANH BIỂU ĐỒ (RECTS)
  svg.selectAll("rect")
    .data(data)
    .enter()
    .append("rect")
    .attr("x", d => x(d.type))
    .attr("y", d => y(d.count))
    .attr("width", x.bandwidth())
    // Chiều cao thanh = VÙNG VẼ BÊN TRONG (innerHeight) - vị trí Y
    .attr("height", d => innerHeight - y(d.count)) 
    .attr("fill", "#74c69d")
    .on("mousemove", (event, d) => {
      tooltip.style("opacity", 1)
        .html(`<b>${d.type}</b><br>${d.count} khách chọn`)
        .style("left", (event.pageX + 10) + "px")
        .style("top", (event.pageY - 30) + "px");
    })
    .on("mouseleave", () => tooltip.style("opacity", 0));

  // 6. VẼ TRỤC X
  svg.append("g")
    // Dịch chuyển trục X xuống đáy của VÙNG VẼ BÊN TRONG (innerHeight)
    .attr("transform", `translate(0,${innerHeight})`) 
    .call(d3.axisBottom(x))
    .selectAll("text")
    .attr("transform", "rotate(-35)")
    .style("text-anchor", "end");

  // 7. VẼ TRỤC Y
  svg.append("g")
    .call(d3.axisLeft(y));
    
  // (Tùy chọn) Thêm nhãn cho trục Y
  svg.append("text")
    .attr("transform", "rotate(-90)")
    .attr("y", 0 - margin.left)
    .attr("x", 0 - (innerHeight / 2))
    .attr("dy", "1em")
    .style("text-anchor", "middle")
    .style("font-size", "12px")
    .text("Số lượng người dùng"); 
}

window.renderAccommodationPreferencesChart = renderAccommodationPreferencesChart;