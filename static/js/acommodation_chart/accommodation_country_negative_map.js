// static/js/charts/accommodation_country_negative_map.js
// Yêu cầu: đã load topojson-client@3
async function renderAccommodationCountryNegativeMap({ apiUrl, mountId, width, height }) {
  const mount = document.getElementById(mountId);
  if (!mount) return;

  const svgWidth = width || mount.clientWidth || 600;
  const svgHeight = height || 400;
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

  const dataMap = new Map(
    data.map(d => [String(d.country || "").toLowerCase(), d.negative_reviews || 0])
  );
  const maxNeg = d3.max(data, d => d.negative_reviews) || 0;

  const tooltip = d3.select("#tooltip");

  function showTooltip(event, name, value) {
    tooltip
      .style("opacity", 1)
      .html(`
        <strong>${name}</strong><br/>
        Negative reviews: ${value}
      `)
      .style("left", (event.pageX + 12) + "px")
      .style("top", (event.pageY - 28) + "px");
  }

  function hideTooltip() {
    tooltip.style("opacity", 0);
  }

  const svg = d3.select(mount)
    .append("svg")
    .attr("width", svgWidth)
    .attr("height", svgHeight);

  const g = svg.append("g")
    .attr("transform", `translate(${margin.left},${margin.top})`);

  // load world map
  let world;
  try {
    world = await d3.json("https://cdn.jsdelivr.net/npm/world-atlas@2/countries-110m.json");
  } catch (e) {
    mount.innerHTML = "<p class='text-muted'>Không tải được dữ liệu bản đồ.</p>";
    return;
  }

  const countries = topojson.feature(world, world.objects.countries).features;

  const projection = d3.geoMercator()
    .scale(innerWidth / (2 * Math.PI))
    .translate([innerWidth / 2, innerHeight / 1.5]);

  const path = d3.geoPath().projection(projection);

  const color = d3.scaleSequential()
    .domain([0, maxNeg || 1])
    .interpolator(d3.interpolateReds);

  g.selectAll("path.country")
    .data(countries)
    .join("path")
    .attr("class", "country")
    .attr("d", path)
    .attr("fill", d => {
      const name = String(d.properties.name || "").toLowerCase();
      const val = dataMap.get(name) || 0;
      return val > 0 ? color(val) : "#e5e7eb";
    })
    .attr("stroke", "#9ca3af")
    .attr("stroke-width", 0.5)
    .on("mouseover", function (event, d) {
      const name = d.properties.name || "Unknown";
      const val = dataMap.get(String(name).toLowerCase()) || 0;
      d3.select(this).attr("stroke-width", 1.2).attr("stroke", "#111");
      showTooltip(event, name, val);
    })
    .on("mousemove", function (event, d) {
      const name = d.properties.name || "Unknown";
      const val = dataMap.get(String(name).toLowerCase()) || 0;
      showTooltip(event, name, val);
    })
    .on("mouseout", function () {
      d3.select(this).attr("stroke-width", 0.5).attr("stroke", "#9ca3af");
      hideTooltip();
    });

  // legend
  const legendWidth = 160;
  const legendHeight = 8;

  const legendGroup = svg.append("g")
    .attr("transform", `translate(${svgWidth - legendWidth - 40},20)`);

  const gradientId = "neg-map-gradient";

  const defs = svg.append("defs");
  const linearGradient = defs.append("linearGradient")
    .attr("id", gradientId)
    .attr("x1", "0%")
    .attr("x2", "100%")
    .attr("y1", "0%")
    .attr("y2", "0%");

  linearGradient.append("stop")
    .attr("offset", "0%")
    .attr("stop-color", color(0));

  linearGradient.append("stop")
    .attr("offset", "100%")
    .attr("stop-color", color(maxNeg || 1));

  legendGroup.append("rect")
    .attr("width", legendWidth)
    .attr("height", legendHeight)
    .attr("fill", `url(#${gradientId})`);

  legendGroup.append("text")
    .attr("x", 0)
    .attr("y", -4)
    .style("font-size", "11px")
    .text("Negative reviews");

  legendGroup.append("text")
    .attr("x", 0)
    .attr("y", legendHeight + 12)
    .style("font-size", "10px")
    .text("0");

  legendGroup.append("text")
    .attr("x", legendWidth)
    .attr("y", legendHeight + 12)
    .style("font-size", "10px")
    .attr("text-anchor", "end")
    .text(maxNeg);
}

window.renderAccommodationCountryNegativeMap = renderAccommodationCountryNegativeMap;
