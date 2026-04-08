document.addEventListener("DOMContentLoaded", function () {
  const width = 800,
    height = 500;
  const radius = 20;
  let currentYear = 2025;
  let currentVelocity = 90;
  let currentPitch = "FF";
  const pitch_map = {
    FF: "Four-Seam Fastball",
    SL: "Slider",
    CH: "Changeup",
    CU: "Curveball",
  };
  const colorScale = d3
    .scaleSequential()
    .domain([0, 1000])
    .interpolator(d3.interpolateReds);

  const KEY = (d) => `${d.pitcher}`;
  // const KEY = (d) => `${d.pitcher}-${d.year}-${d.pitch_type}`;

  d3.json("assets/data/bubbles.json").then((data) => {
    const slider = document.getElementById("year-slider");
    const velocitySlider = document.getElementById("velocity-slider");
    const label = document.getElementById("year-label");
    const veloLabel = document.getElementById("velo-label");

    slider.addEventListener("input", (e) => {
      const year = +e.target.value;
      label.textContent = year;
      currentYear = year;
      update();
    });

    velocitySlider.addEventListener("input", (e) => {
      const velocity = +e.target.value;
      currentVelocity = velocity;
      veloLabel.textContent = velocity;
      update();
    });

    function update() {
      let filtered = data;

      if (currentYear !== null) {
        filtered = filtered.filter((d) => d.year === currentYear);
      }
      if (currentPitch !== null) {
        filtered = filtered.filter((d) => d.pitch_type === currentPitch);
      }
      if (currentVelocity !== null) {
        filtered = filtered.filter(
          (d) => d.avg_release_speed >= currentVelocity,
        );
      }

      const existingPositions = new Map(
        simulation
          .nodes()
          .map((d) => [KEY(d), { x: d.x, y: d.y, vx: d.vx, vy: d.vy }]),
      );

      filtered.forEach((d) => {
        const prev = existingPositions.get(KEY(d));
        if (prev) {
          d.x = prev.x;
          d.y = prev.y;
          d.vx = 0;
          d.vy = 0;
          // d.vx = prev.vx;
          // d.vy = prev.vy;
        } else {
          d.x = width / 2 + (Math.random() - 0.5) * 100;
          d.y = -20;
          d.vx = 0;
          d.vy = 0;
        }
      });

      const updated = svg.selectAll("circle").data(filtered, KEY);
      updated.join(
        (enter) =>
          enter
            .append("circle")
            .attr("r", radius)
            .attr("fill", (d) => colorScale(d.count))
            .style("opacity", 0)
            .transition()
            .duration(300)
            .style("opacity", 1),
        (update) => update.attr("fill", (d) => colorScale(d.count)),
        (exit) => exit.transition().duration(300).style("opacity", 0).remove(),
      );

      svg
        .selectAll("circle")
        .on("mouseover", (event, d) => {
          tooltip.style("opacity", 1).html(`
            <strong>${d.pitcher}</strong><br/>
            ${pitch_map[d.pitch_type]} · ${d.avg_release_speed} mph<br/>
            Thrown ${d.count} times<br/>
            ${d.year}
          `);
        })
        .on("mousemove", (event) => {
          tooltip
            .style("left", event.clientX + 14 + "px")
            .style("top", event.clientY - 28 + "px");
        })
        .on("mouseleave", () => {
          tooltip.style("opacity", 0);
        });

      simulation.nodes(filtered);
      simulation.alpha(0.7).restart();
    }

    const svg = d3
      .select("#bubble-chart")
      .attr("width", width)
      .attr("height", height);

    const tooltip = d3
      .select("body")
      .append("div")
      .style("position", "fixed")
      .style("background", "white")
      .style("border", "1px solid #ddd")
      .style("border-radius", "6px")
      .style("padding", "8px 12px")
      .style("font-size", "13px")
      .style("pointer-events", "none")
      .style("opacity", 0)
      .style("transition", "opacity 0.15s");

    const simulation = d3
      .forceSimulation(data)
      .force("x", d3.forceX(width / 2).strength(0.02))
      .force("y", d3.forceY(height).strength(0.05))
      .force("collision", d3.forceCollide(radius))
      .alphaDecay(0.04)
      .on("tick", () => {
        svg
          .selectAll("circle")
          .each((d) => {
            if (d.y > height - radius) d.y = height - radius;
            if (d.x < radius) d.x = radius;
            if (d.x > width - radius) d.x = width - radius;
          })
          .attr("cx", (d) => d.x)
          .attr("cy", (d) => d.y);
      });

    window.updatePitch = function (pitch) {
      currentPitch = pitch;
      update();
    };

    update();
  });
});
