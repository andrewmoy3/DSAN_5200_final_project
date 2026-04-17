document.addEventListener("DOMContentLoaded", function () {
  const SVG_HEIGHT  = 500;
  const BTN_ZONE    = 48;
  const radius      = 20;
  const MARGIN      = 2;    // inset so balls aren't clipped by SVG edge
  const GRAVITY     = 0.55;
  const RESTITUTION = 0.50;
  const AIR         = 0.97;
  const FLOOR_FRIC  = 0.88;
  const SOFT        = 0.75;

  let currentYear     = 2025;
  let currentVelocity = 90;
  let currentPitch    = "FF";
  let nodes           = [];
  let running         = false;

  const PITCH_MAP = { FF: "Four-Seam Fastball", SL: "Slider", CH: "Changeup", CU: "Curveball" };
  const PITCHES   = [
    { label: "Four-Seam", pitch: "FF" },
    { label: "Changeup",  pitch: "CH" },
    { label: "Slider",    pitch: "SL" },
    { label: "Curveball", pitch: "CU" },
  ];

  const css       = getComputedStyle(document.documentElement);
  const accentLow = css.getPropertyValue("--bg").trim()           || "lightgrey";
  const accentHi  = css.getPropertyValue("--color-accent").trim() || "#1e3a5f";
  const navy      = css.getPropertyValue("--navy").trim()         || "#1e3a5f";

  const colorScale = d3.scaleSequential()
    .domain([0, 1000])
    .interpolator(d3.interpolateRgb(accentLow, accentHi));

  const KEY = d => d.pitcher;

  d3.json("assets/data/bubbles.json").then(data => {
    // ── sliders ────────────────────────────────────────────────
    const yearSlider = document.getElementById("year-slider");
    const veloSlider = document.getElementById("velocity-slider");
    const yearLabel  = document.getElementById("year-label");
    const veloLabel  = document.getElementById("velo-label");

    yearSlider.addEventListener("input", e => {
      currentYear = +e.target.value;
      yearLabel.textContent = currentYear;
      update();
    });
    veloSlider.addEventListener("input", e => {
      currentVelocity = +e.target.value;
      veloLabel.textContent = currentVelocity;
      update();
    });

    // ── SVG ────────────────────────────────────────────────────
    const svg   = d3.select("#bubble-chart").attr("width", "100%").attr("height", SVG_HEIGHT);
    const width = document.getElementById("bubble-chart").getBoundingClientRect().width || 800;

    // ── tooltip ────────────────────────────────────────────────
    const tooltip = d3.select("body").append("div")
      .style("position",       "fixed")
      .style("background",     navy)
      .style("color",          "#e8eef5")
      .style("border-radius",  "6px")
      .style("padding",        "8px 12px")
      .style("font-size",      "13px")
      .style("font-family",    "Nunito Sans, sans-serif")
      .style("pointer-events", "none")
      .style("opacity",        0)
      .style("transition",     "opacity 0.15s");

    // ── SVG button bar ─────────────────────────────────────────
    const btnGroup = svg.append("g").attr("class", "btn-bar");

    btnGroup.append("rect")
      .attr("x", 0).attr("y", 0)
      .attr("width", "100%").attr("height", BTN_ZONE)
      .attr("fill", navy);

    const BTN_W = 90, BTN_H = 28, BTN_PAD = 10;

    const btnNodes = btnGroup.selectAll(".svg-btn")
      .data(PITCHES).join("g")
      .attr("class", "svg-btn")
      .attr("transform", (d, i) =>
        `translate(${BTN_PAD + i * (BTN_W + BTN_PAD)}, ${(BTN_ZONE - BTN_H) / 2})`)
      .style("cursor", "pointer")
      .on("click", function (event, d) {
        currentPitch = d.pitch;
        btnNodes.select("rect")
          .attr("fill",   "rgba(255,255,255,0.12)")
          .attr("stroke", "rgba(255,255,255,0.25)");
        btnNodes.select("text").attr("fill", "#e8eef5");
        d3.select(this).select("rect").attr("fill", accentLow).attr("stroke", accentLow);
        d3.select(this).select("text").attr("fill", navy);
        update();
      });

    btnNodes.append("rect")
      .attr("width", BTN_W).attr("height", BTN_H).attr("rx", 5)
      .attr("fill",   (d, i) => i === 0 ? accentLow : "rgba(255,255,255,0.12)")
      .attr("stroke", (d, i) => i === 0 ? accentLow : "rgba(255,255,255,0.25)");

    btnNodes.append("text")
      .attr("x", BTN_W / 2).attr("y", BTN_H / 2 + 4.5)
      .attr("text-anchor", "middle")
      .attr("font-size",   "11px")
      .attr("font-family", "Nunito Sans, sans-serif")
      .attr("font-weight", "600")
      .attr("fill", (d, i) => i === 0 ? navy : "#e8eef5")
      .text(d => d.label);

    // ── physics loop ───────────────────────────────────────────
    function physicsStep() {
      const md = radius * 2 + 2;

      for (const d of nodes) {
        // suppress gravity if anything is directly below (floor or any ball)
        const onFloor = d.y + radius >= SVG_HEIGHT - 1;
        const onBall  = !onFloor && nodes.some(
          o => o !== d && o.y > d.y && Math.hypot(o.x - d.x, o.y - d.y) < md + 2
        );
        if (!onFloor && !onBall) d.vy += GRAVITY;

        d.vx *= AIR;
        d.vy *= AIR;
        d.x  += d.vx;
        d.y  += d.vy;

        const floorY = SVG_HEIGHT - radius - MARGIN;
        const ceilY  = BTN_ZONE  + radius + MARGIN;
        const leftX  = radius + MARGIN;
        const rightX = width - radius - MARGIN;

        if (d.y >= floorY) {
          d.y = floorY;
          if (Math.abs(d.vy) < 2.5) {
            d.vy  = 0;
            d.vx *= 0.80;
            if (Math.abs(d.vx) < 0.3) d.vx = 0;
          } else {
            d.vy  = -Math.abs(d.vy) * RESTITUTION;
            d.vx *= FLOOR_FRIC;
          }
        }
        if (d.y <= ceilY)  { d.y = ceilY;  d.vy =  Math.abs(d.vy) * RESTITUTION; }
        if (d.x <= leftX)  { d.x = leftX;  d.vx =  Math.abs(d.vx) * RESTITUTION; }
        if (d.x >= rightX) { d.x = rightX; d.vx = -Math.abs(d.vx) * RESTITUTION; }
      }

      // multiple collision passes so forces propagate through stacks
      for (let iter = 0; iter < 7; iter++) {
        for (let i = 0; i < nodes.length; i++) {
          for (let j = i + 1; j < nodes.length; j++) {
            const a = nodes[i], b = nodes[j];
            const dx = b.x - a.x, dy = b.y - a.y;
            const d2 = dx * dx + dy * dy;
            if (d2 < md * md && d2 > 0) {
              const dist = Math.sqrt(d2);
              const nx = dx / dist, ny = dy / dist;
              const ov = (md - dist) / 2 * SOFT;
              a.x -= nx * ov; a.y -= ny * ov;
              b.x += nx * ov; b.y += ny * ov;
              const dvn = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny;
              if (dvn < 0) {
                // velocity-dependent restitution: slow collisions absorb energy
                const e   = RESTITUTION * Math.min(1, Math.abs(dvn) / 5);
                const imp = -(1 + e) * dvn / 2;
                a.vx -= imp * nx; a.vy -= imp * ny;
                b.vx += imp * nx; b.vy += imp * ny;
              }
            }
          }
        }
      }

      // re-apply boundaries after collision passes to stop balls being pushed through
      for (const d of nodes) {
        const floorY = SVG_HEIGHT - radius - MARGIN;
        const ceilY  = BTN_ZONE  + radius + MARGIN;
        if (d.y >= floorY) { d.y = floorY; if (d.vy > 0) d.vy = 0; }
        if (d.y <= ceilY)  { d.y = ceilY;  if (d.vy < 0) d.vy = 0; }
        if (d.x <= radius  + MARGIN) { d.x = radius + MARGIN;        if (d.vx < 0) d.vx = 0; }
        if (d.x >= width - radius - MARGIN) { d.x = width - radius - MARGIN; if (d.vx > 0) d.vx = 0; }
      }

      svg.selectAll("circle").attr("cx", d => d.x).attr("cy", d => d.y);
      requestAnimationFrame(physicsStep);
    }

    // ── data update ────────────────────────────────────────────
    function update() {
      const filtered = data.filter(d =>
        d.year === currentYear &&
        d.pitch_type === currentPitch &&
        d.avg_release_speed >= currentVelocity
      );

      const keepKeys = new Set(filtered.map(KEY));
      nodes = nodes.filter(d => keepKeys.has(KEY(d)));
      const existingKeys = new Set(nodes.map(KEY));

      for (const d of filtered) {
        if (!existingKeys.has(KEY(d))) {
          const playH = SVG_HEIGHT - BTN_ZONE;
          nodes.push({
            ...d,
            x:  radius + Math.random() * (width  - 2 * radius),
            y:  BTN_ZONE + radius + Math.random() * playH * 0.6,
            vx: (Math.random() - 0.5) * 4,
            vy: (Math.random() - 0.5) * 2,
          });
        }
      }

      const circles = svg.selectAll("circle").data(nodes, KEY);
      circles.join(
        enter => enter.append("circle")
          .attr("r",    radius)
          .attr("cx",   d => d.x)
          .attr("cy",   d => d.y)
          .attr("fill", d => colorScale(d.count))
          .attr("stroke",       "#1a1a1a")
          .attr("stroke-width", "0.5")
          .style("opacity", 0)
          .call(s => s.transition().duration(300).style("opacity", 0.85)),
        upd  => upd.attr("fill", d => colorScale(d.count)),
        exit => exit.call(s => s.transition().duration(300).style("opacity", 0).remove())
      );

      svg.selectAll("circle")
        .on("mouseover", (event, d) => tooltip.style("opacity", 1).html(
          `<strong>${d.pitcher}</strong><br/>
           ${PITCH_MAP[d.pitch_type]} · ${d.avg_release_speed} mph<br/>
           Thrown ${d.count} times · ${d.year}`
        ))
        .on("mousemove",  event => tooltip.style("left", event.clientX + 14 + "px").style("top", event.clientY - 28 + "px"))
        .on("mouseleave", ()    => tooltip.style("opacity", 0));

      // keep button bar on top
      btnGroup.raise();

      if (!running) { running = true; requestAnimationFrame(physicsStep); }
    }

    update();
  });
});
