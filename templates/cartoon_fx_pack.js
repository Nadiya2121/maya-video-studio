(function (global) {
  "use strict";

  function buildWalkingPersonSVG(x, y, scale, dir, phase, shirtCol, bottomCol, isSaree) {
    const swing = Math.sin(phase) * 22;
    const bob = Math.abs(Math.cos(phase)) * 5;
    const flip = dir < 0 ? "scale(-1,1)" : "";
    const skin = "#b87a56";

    const legs = isSaree
      ? `<path d="M-14,32 L14,32 L18,78 L-18,78 Z" fill="${bottomCol}" stroke="#1f1712" stroke-width="2.5"/>`
      : `
        <g transform="translate(-5,34) rotate(${swing.toFixed(1)})">
          <rect x="-5" y="0" width="10" height="42" rx="4" fill="${bottomCol}" stroke="#1f1712" stroke-width="2.5"/>
        </g>
        <g transform="translate(5,34) rotate(${(-swing).toFixed(1)})">
          <rect x="-5" y="0" width="10" height="42" rx="4" fill="${bottomCol}" stroke="#1f1712" stroke-width="2.5"/>
        </g>`;

    return `
      <g transform="translate(${x.toFixed(1)}, ${(y - bob).toFixed(1)}) scale(${scale}) ${flip}" opacity="0.92">
        <ellipse cx="0" cy="78" rx="20" ry="5" fill="rgba(0,0,0,0.22)"/>
        <g transform="translate(0,4) rotate(${(-swing * 0.7).toFixed(1)})">
          <rect x="-4" y="0" width="8" height="30" rx="4" fill="${shirtCol}" stroke="#1f1712" stroke-width="2"/>
        </g>
        ${legs}
        <rect x="-13" y="-2" width="26" height="38" rx="7" fill="${shirtCol}" stroke="#1f1712" stroke-width="2.5"/>
        <circle cx="0" cy="-16" r="14" fill="${skin}" stroke="#1f1712" stroke-width="2.5"/>
        <path d="M-14,-18 C-14,-34 14,-34 14,-18 C6,-23 -6,-23 -14,-18 Z" fill="#1a1310"/>
        <g transform="translate(0,4) rotate(${(swing * 0.7).toFixed(1)})">
          <rect x="-4" y="0" width="8" height="30" rx="4" fill="${shirtCol}" stroke="#1f1712" stroke-width="2"/>
        </g>
      </g>`;
  }

  function buildRickshawSVG(x, y, sec) {
    const wheelRot = (sec * 240) % 360;
    const pedalBob = Math.sin(sec * 10) * 5;
    return `
      <g transform="translate(${x.toFixed(1)}, ${y.toFixed(1)}) scale(0.95)" opacity="0.94">
        <ellipse cx="75" cy="94" rx="88" ry="10" fill="rgba(0,0,0,0.22)"/>
        <g transform="translate(28, 72)">
          <circle cx="0" cy="0" r="22" fill="none" stroke="#1f1712" stroke-width="5"/>
          <g transform="rotate(${wheelRot.toFixed(0)})">
            <line x1="-20" y1="0" x2="20" y2="0" stroke="#475569" stroke-width="2"/>
            <line x1="0" y1="-20" x2="0" y2="20" stroke="#475569" stroke-width="2"/>
          </g>
        </g>
        <g transform="translate(128, 74)">
          <circle cx="0" cy="0" r="20" fill="none" stroke="#1f1712" stroke-width="5"/>
          <g transform="rotate(${wheelRot.toFixed(0)})">
            <line x1="-18" y1="0" x2="18" y2="0" stroke="#475569" stroke-width="2"/>
            <line x1="0" y1="-18" x2="0" y2="18" stroke="#475569" stroke-width="2"/>
          </g>
        </g>
        <path d="M12,18 Q48,0 74,40 L72,66 L10,66 Z" fill="#dc2626" stroke="#1f1712" stroke-width="3"/>
        <rect x="8" y="42" width="58" height="26" rx="4" fill="#16a34a" stroke="#1f1712" stroke-width="3"/>
        <circle cx="36" cy="55" r="7" fill="#facc15"/>
        <path d="M68,66 L128,74 L106,36 L82,64" fill="none" stroke="#1f1712" stroke-width="4.5"/>
        <g transform="translate(96, ${(26 + pedalBob * 0.4).toFixed(1)})">
          <rect x="-10" y="0" width="20" height="28" rx="6" fill="#0284c7" stroke="#1f1712" stroke-width="2.5"/>
          <circle cx="0" cy="-11" r="10" fill="#a86b49" stroke="#1f1712" stroke-width="2.5"/>
          <path d="M-10,-15 L12,-15 L6,-23 L-8,-23 Z" fill="#facc15" stroke="#1f1712" stroke-width="2"/>
        </g>
      </g>`;
  }

  function buildBoatSVG(x, y, sec) {
    const bob = Math.sin(sec * 2.2) * 5;
    const tilt = Math.sin(sec * 1.8) * 2.5;
    const oarAngle = Math.sin(sec * 3.4) * 22;
    return `
      <g transform="translate(${x.toFixed(1)}, ${(y + bob).toFixed(1)}) rotate(${tilt.toFixed(2)})" opacity="0.95">
        <ellipse cx="70" cy="46" rx="88" ry="8" fill="rgba(255,255,255,0.35)"/>
        <g transform="translate(106, 6)">
          <rect x="-7" y="0" width="14" height="22" rx="5" fill="#fef08a" stroke="#1f1712" stroke-width="2"/>
          <circle cx="0" cy="-9" r="8" fill="#a86b49" stroke="#1f1712" stroke-width="2"/>
        </g>
        <path d="M0,26 Q70,56 144,26 L124,44 Q70,56 20,44 Z" fill="#78350f" stroke="#1f1712" stroke-width="3"/>
        <rect x="44" y="18" width="46" height="16" rx="6" fill="#d97706" stroke="#1f1712" stroke-width="2.5"/>
        <g transform="translate(108, 24) rotate(${oarAngle.toFixed(1)})">
          <line x1="0" y1="-8" x2="-16" y2="38" stroke="#451a03" stroke-width="4" stroke-linecap="round"/>
        </g>
      </g>`;
  }

  function buildSwayingTrees(sec) {
    const sw1 = Math.sin(sec * 2.6) * 6;
    const sw2 = Math.cos(sec * 2.9) * 7;
    return `
      <g transform="translate(0, 1480) rotate(${sw1.toFixed(2)}, 20, 180)">
        <path d="M-20,180 Q35,80 95,40 Q70,120 120,180 Z" fill="#15803d" stroke="#1f1712" stroke-width="4"/>
        <path d="M-10,180 Q15,30 55,-20 Q45,95 85,180 Z" fill="#16a34a" stroke="#1f1712" stroke-width="4"/>
      </g>
      <g transform="translate(1080, 1480) rotate(${sw2.toFixed(2)}, -20, 180)">
        <path d="M20,180 Q-35,80 -95,40 Q-70,120 -120,180 Z" fill="#15803d" stroke="#1f1712" stroke-width="4"/>
        <path d="M10,180 Q-15,30 -55,-20 Q-45,95 -85,180 Z" fill="#16a34a" stroke="#1f1712" stroke-width="4"/>
      </g>`;
  }

  function computeCameraTransform(opts) {
    const focus = (opts.cameraFocus || "none").toLowerCase();
    const fxList = opts.fxList || [];
    const sec = opts.sec || 0;
    const dur = Math.max(0.5, opts.duration || 4.0);
    const t = Math.max(0, Math.min(1, sec / dur));

    let tx = 0;
    let ty = 0;
    let scale = 1.0;

    if (focus === "left") {
      const z = Math.min(1, t * 1.6);
      scale = 1.0 + z * 0.13;
      tx = z * 85;
      ty = z * 45;
    } else if (focus === "right") {
      const z = Math.min(1, t * 1.6);
      scale = 1.0 + z * 0.13;
      tx = -z * 85;
      ty = z * 45;
    } else if (focus === "center") {
      const z = Math.min(1, t * 1.5);
      scale = 1.0 + z * 0.10;
      ty = z * 35;
    }

    if (fxList.includes("fight_action") || focus === "shake") {
      const pulse = Math.sin(sec * 38);
      tx += pulse * 14;
      ty += Math.cos(sec * 44) * 10;
    }

    return `translate3d(${tx.toFixed(1)}px, ${ty.toFixed(1)}px, 0) scale(${scale.toFixed(4)})`;
  }

  function renderLayerFX(opts) {
    const sec = opts.sec || 0;
    const w = (opts.weather || "none").toLowerCase();
    const rawFx = (opts.effect || "none").toLowerCase();
    const fxList = rawFx
      .split(/[,+| ]+/)
      .map((s) => s.trim())
      .filter((s) => s && s !== "none");

    let tintStyle = "none";
    let tintBg = "";

    if (w === "rain" || fxList.includes("rain") || fxList.includes("lightning_storm")) {
      const flashCycle = sec % 2.9;
      const isFlash = flashCycle > 2.76;
      tintBg = isFlash ? "rgba(255,255,255,0.42)" : "rgba(15, 23, 42, 0.36)";
      tintStyle = "block";
    } else if (w === "sunset") {
      tintBg = "linear-gradient(180deg, rgba(249,115,22,0.28), rgba(220,38,38,0.12))";
      tintStyle = "block";
    } else if (w === "night") {
      tintBg = "rgba(15, 23, 42, 0.44)";
      tintStyle = "block";
    } else if (w === "morning") {
      tintBg = "linear-gradient(180deg, rgba(253,224,71,0.18), transparent 60%)";
      tintStyle = "block";
    } else if (w === "winter_morning") {
      tintBg = "linear-gradient(180deg, rgba(226,232,240,0.34), rgba(253,224,71,0.12) 55%, rgba(203,213,225,0.28))";
      tintStyle = "block";
    } else if (w === "fog") {
      tintBg = "rgba(203, 213, 225, 0.28)";
      tintStyle = "block";
    }

    let backSvg = "";
    let frontSvg = "";

    // ১. সকাল / রোদ / মেঘ / পাখি / সূর্যের রশ্মি
    if (w === "morning" || w === "sunny" || w === "winter_morning" || fxList.includes("birds")) {
      const c1 = ((sec * 34) % 1300) - 200;
      const c2 = ((sec * 22 + 520) % 1300) - 200;
      backSvg += `
        <g opacity="0.65" fill="#ffffff">
          <ellipse cx="${c1.toFixed(0)}" cy="280" rx="110" ry="38"/>
          <ellipse cx="${(c1 + 55).toFixed(0)}" cy="260" rx="75" ry="34"/>
          <ellipse cx="${c2.toFixed(0)}" cy="380" rx="95" ry="32"/>
        </g>`;
      if (w === "morning" || w === "winter_morning" || fxList.includes("birds")) {
        for (let b = 0; b < 3; b++) {
          const bx = ((sec * (110 + b * 25) + b * 280) % 1200) - 80;
          const by = 220 + b * 48 + Math.sin(sec * 5 + b) * 14;
          const wing = Math.sin(sec * 14 + b) * 8;
          backSvg += `<path d="M${bx - 16},${by + wing} Q${bx - 6},${by - 10} ${bx},${by} Q${bx + 6},${by - 10} ${bx + 16},${by + wing}" fill="none" stroke="#1f1712" stroke-width="4" stroke-linecap="round"/>`;
        }
      }
    }

    if (fxList.includes("sunbeams")) {
      const pulse = 0.16 + Math.abs(Math.sin(sec * 1.4)) * 0.10;
      frontSvg += `
        <g opacity="${pulse.toFixed(2)}">
          <polygon points="880,0 1080,0 620,1650 340,1650" fill="#fef08a"/>
          <polygon points="720,0 840,0 240,1650 60,1650" fill="#fde047"/>
        </g>`;
    }

    // ২. বাজার বা রাস্তায় ২ডি কার্টুন মানুষ হাঁটাচলা
    if (fxList.includes("crowd_walk")) {
      const walkers = [
        { x0: -60, y: 1265, speed: 125, dir: 1, sc: 0.92, s: "#ef4444", b: "#1e293b", saree: false },
        { x0: 1140, y: 1285, speed: -105, dir: -1, sc: 0.88, s: "#16a34a", b: "#78350f", saree: false },
        { x0: 360, y: 1245, speed: 95, dir: 1, sc: 0.84, s: "#db2777", b: "#9333ea", saree: true },
        { x0: 820, y: 1305, speed: -135, dir: -1, sc: 0.95, s: "#f59e0b", b: "#1d4ed8", saree: false }
      ];
      walkers.forEach((wk, i) => {
        const rawX = (wk.x0 + sec * wk.speed) % 1320;
        const x = rawX < -120 ? rawX + 1320 : rawX;
        backSvg += buildWalkingPersonSVG(x, wk.y, wk.sc, wk.dir, sec * 7 + i * 2, wk.s, wk.b, wk.saree);
      });
    }

    // ৩. রাস্তা দিয়ে ২ডি রিকশা চলা
    if (fxList.includes("rickshaw_pass")) {
      const rx = ((sec * 165) % 1450) - 220;
      backSvg += buildRickshawSVG(rx, 1275, sec);
    }

    // ৪. নদী/পুকুরে কাঠের নৌকা ভাসা
    if (fxList.includes("river_boat")) {
      const bx = ((sec * 72 + 120) % 1320) - 180;
      backSvg += buildBoatSVG(bx, 1055, sec);
    }

    // ৫. কুয়াশা ও শীতের সকাল
    if (w === "fog" || w === "winter_morning") {
      for (let f = 0; f < 4; f++) {
        const fxX = 160 + f * 260 + Math.sin(sec * 0.85 + f) * 120;
        const op = w === "winter_morning" ? 0.34 : 0.28;
        frontSvg += `<ellipse cx="${fxX.toFixed(0)}" cy="${1080 + f * 175}" rx="440" ry="82" fill="rgba(241,245,249,${op})"/>`;
      }
    }

    // ৬. বাতাসে গাছ দোলা ও ঠান্ডা হাওয়া
    if (fxList.includes("wind_gust") || fxList.includes("wind_sway")) {
      frontSvg += buildSwayingTrees(sec);
      for (let cw = 0; cw < 5; cw++) {
        const wx = ((sec * 520 + cw * 260) % 1350) - 250;
        const wy = 420 + cw * 240 + Math.sin(sec * 5 + cw) * 20;
        frontSvg += `<path d="M${wx.toFixed(0)},${wy.toFixed(0)} Q${(wx + 95).toFixed(0)},${(wy - 22).toFixed(0)} ${(wx + 190).toFixed(0)},${wy.toFixed(0)}" fill="none" stroke="rgba(224,242,254,0.62)" stroke-width="5" stroke-linecap="round"/>`;
      }
    } else if (fxList.includes("cold_wind")) {
      for (let cw = 0; cw < 4; cw++) {
        const wx = ((sec * 420 + cw * 310) % 1350) - 250;
        const wy = 480 + cw * 260 + Math.sin(sec * 4 + cw) * 18;
        frontSvg += `<path d="M${wx.toFixed(0)},${wy.toFixed(0)} Q${(wx + 90).toFixed(0)},${(wy - 22).toFixed(0)} ${(wx + 180).toFixed(0)},${wy.toFixed(0)}" fill="none" stroke="rgba(224,242,254,0.55)" stroke-width="5" stroke-linecap="round"/>`;
      }
    }

    // ৭. মারামারি / অ্যাকশন ইফেক্ট ("ধুম!", "ঠাস!")
    if (fxList.includes("fight_action")) {
      const burstPulse = 0.85 + Math.abs(Math.sin(sec * 12)) * 0.35;
      const word = Math.floor(sec * 2) % 2 === 0 ? "💥 ধুম!" : "⚡ ঠাস!";
      frontSvg += `
        <g transform="translate(540, 1080) scale(${burstPulse.toFixed(2)})">
          <polygon points="0,-78 24,-34 74,-52 44,-8 84,22 36,34 46,80 0,48 -46,80 -36,34 -84,22 -44,-8 -74,-52 -24,-34" fill="#facc15" stroke="#dc2626" stroke-width="6"/>
          <text x="0" y="14" text-anchor="middle" font-size="44" font-weight="900" fill="#1f1712">${word}</text>
        </g>`;
    }

    // ৮. শীতের আগুন (campfire)
    if (fxList.includes("campfire")) {
      const fH = 68 + Math.sin(sec * 14) * 14;
      const fW = 34 + Math.cos(sec * 11) * 5;
      const innerH = 38 + Math.cos(sec * 17) * 9;
      frontSvg += `
        <g transform="translate(540, 1595)">
          <ellipse cx="0" cy="24" rx="76" ry="18" fill="rgba(0,0,0,0.45)"/>
          <ellipse cx="0" cy="-24" rx="95" ry="62" fill="rgba(249,115,22,0.22)"/>
          <rect x="-54" y="6" width="108" height="18" rx="7" fill="#78350f" stroke="#1f1712" stroke-width="3" transform="rotate(-10)"/>
          <rect x="-54" y="6" width="108" height="18" rx="7" fill="#92400e" stroke="#1f1712" stroke-width="3" transform="rotate(11)"/>
          <path d="M-${fW.toFixed(1)},12 Q-${(fW * 0.6).toFixed(1)},-${(fH * 0.65).toFixed(1)} 0,-${fH.toFixed(1)} Q${(fW * 0.6).toFixed(1)},-${(fH * 0.65).toFixed(1)} ${fW.toFixed(1)},12 Z" fill="#f97316" stroke="#1f1712" stroke-width="3"/>
          <path d="M-20,12 Q-10,-${(innerH * 0.65).toFixed(1)} 0,-${innerH.toFixed(1)} Q10,-${(innerH * 0.65).toFixed(1)} 20,12 Z" fill="#fde047"/>
        </g>`;
      for (let sp = 0; sp < 6; sp++) {
        const spP = ((sec * 1.4 + sp * 0.45) % 1.4) / 1.4;
        const spX = 540 + Math.sin(sec * 5 + sp * 2) * 38;
        const spY = 1560 - spP * 190;
        const spOp = Math.max(0, 1 - spP);
        frontSvg += `<circle cx="${spX.toFixed(1)}" cy="${spY.toFixed(1)}" r="4.5" fill="#fef08a" opacity="${spOp.toFixed(2)}"/>`;
      }
    }

    // ৯. পুকুরে মাছ লাফানো
    if (fxList.includes("fish_jump")) {
      const fishDefs = [
        { x0: 150, speed: 1.1, phase: 0.0, col: "#f97316" },
        { x0: 470, speed: 0.9, phase: 0.8, col: "#cbd5e1" },
        { x0: 760, speed: 1.2, phase: 1.5, col: "#fbbf24" }
      ];
      fishDefs.forEach((f) => {
        const p = ((sec * f.speed + f.phase) % 2.2) / 2.2;
        const arc = Math.sin(p * Math.PI);
        const x = f.x0 + p * 120;
        const y = 1090 - arc * 260;
        const rot = (0.5 - p) * 55;
        const rippleR = 25 + ((p * 80) % 70);
        const rippleOp = Math.max(0, 1 - p);
        backSvg += `
          <ellipse cx="${x.toFixed(1)}" cy="1110" rx="${rippleR.toFixed(1)}" ry="${(rippleR * 0.25).toFixed(1)}" fill="none" stroke="rgba(255,255,255,${rippleOp.toFixed(2)})" stroke-width="5"/>
          <g transform="translate(${x.toFixed(1)}, ${y.toFixed(1)}) rotate(${rot.toFixed(1)})">
            <path d="M55,14 L78,0 L74,28 Z" fill="${f.col}" stroke="#1f1712" stroke-width="3.5"/>
            <ellipse cx="30" cy="14" rx="30" ry="16" fill="${f.col}" stroke="#1f1712" stroke-width="3.5"/>
            <circle cx="13" cy="11" r="4" fill="#1f1712"/>
          </g>`;
      });
    }

    // ১০. বৃষ্টি, বজ্রপাত ও তুষার
    if (w === "rain" || fxList.includes("rain") || fxList.includes("lightning_storm")) {
      for (let i = 0; i < 34; i++) {
        const x = (i * 73 + Math.floor(sec * 220)) % 1080;
        const y = (i * 197 + Math.floor(sec * 1350)) % 1920;
        frontSvg += `<line x1="${x}" y1="${y}" x2="${x - 14}" y2="${y + 54}" stroke="rgba(186,230,253,0.7)" stroke-width="4" stroke-linecap="round"/>`;
      }
      if (fxList.includes("lightning_storm") && (sec % 2.9) > 2.76) {
        backSvg += `<polyline points="780,0 710,240 765,255 680,540 730,555 640,860" fill="none" stroke="#fef08a" stroke-width="10" stroke-linecap="round"/>`;
      }
    } else if (w === "snow") {
      for (let i = 0; i < 28; i++) {
        const x = (i * 89 + Math.sin(sec * 2 + i) * 40) % 1080;
        const y = (i * 179 + Math.floor(sec * 260)) % 1920;
        frontSvg += `<circle cx="${x.toFixed(0)}" cy="${y}" r="8" fill="rgba(255,255,255,0.85)"/>`;
      }
    }

    // ১১. টাকা ওড়া, কনফেটি, হার্ট, ভৌতিক আলো, ঝরা পাতা ও তারা
    if (fxList.includes("money_rain")) {
      for (let i = 0; i < 14; i++) {
        const x = 60 + ((i * 149) % 940) + Math.sin(sec * 3 + i) * 32;
        const y = ((i * 211 + sec * (280 + (i % 4) * 55)) % 2050) - 80;
        const rot = Math.sin(sec * 4 + i) * 28;
        frontSvg += `
          <g transform="translate(${x.toFixed(1)}, ${y.toFixed(1)}) rotate(${rot.toFixed(1)})">
            <rect x="0" y="0" width="66" height="34" rx="5" fill="#22c55e" stroke="#1f1712" stroke-width="3"/>
            <text x="33" y="24" text-anchor="middle" font-size="22" font-weight="900" fill="#ffffff">৳</text>
          </g>`;
      }
    }
    if (fxList.includes("confetti")) {
      const colors = ["#facc15", "#22c55e", "#ef4444", "#38bdf8", "#ec4899"];
      for (let i = 0; i < 28; i++) {
        const x = 40 + ((i * 131) % 1000) + Math.sin(sec * 4 + i) * 25;
        const y = ((i * 173 + sec * (360 + (i % 5) * 60)) % 2000) - 60;
        const rot = (sec * 180 + i * 40) % 360;
        frontSvg += `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="22" height="12" rx="3" fill="${colors[i % colors.length]}" transform="rotate(${rot.toFixed(0)} ${x.toFixed(1)} ${y.toFixed(1)})"/>`;
      }
    }
    if (fxList.includes("hearts")) {
      for (let i = 0; i < 10; i++) {
        const x = 90 + ((i * 193) % 900) + Math.sin(sec * 2.5 + i) * 24;
        const y = 1650 - ((i * 220 + sec * 210) % 1450);
        const op = Math.max(0.15, 0.85 - (1650 - y) / 1600);
        frontSvg += `<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" font-size="44" opacity="${op.toFixed(2)}">❤️</text>`;
      }
    }
    if (fxList.includes("ghost_orbs")) {
      for (let i = 0; i < 12; i++) {
        const x = 90 + ((i * 173) % 900) + Math.sin(sec * 2.2 + i) * 45;
        const y = 600 + ((i * 137) % 900) + Math.cos(sec * 1.8 + i) * 35;
        frontSvg += `<circle cx="${x.toFixed(0)}" cy="${y.toFixed(0)}" r="16" fill="rgba(103,232,249,0.45)"/>`;
      }
    }
    if (fxList.includes("leaves") || fxList.includes("wind_gust")) {
      for (let i = 0; i < 14; i++) {
        const x = 50 + ((i * 157) % 980) + Math.sin(sec * 3 + i) * 40;
        const y = ((i * 190 + sec * 220) % 1980) - 40;
        frontSvg += `<ellipse cx="${x.toFixed(0)}" cy="${y.toFixed(0)}" rx="16" ry="8" fill="#d97706" transform="rotate(${((sec * 90 + i * 30) % 360).toFixed(0)} ${x.toFixed(0)} ${y.toFixed(0)})"/>`;
      }
    }
    if (w === "night" || fxList.includes("stars")) {
      for (let i = 0; i < 18; i++) {
        const x = 50 + ((i * 167) % 980);
        const y = 160 + ((i * 113) % 720);
        const r = 4 + Math.abs(Math.sin(sec * 3 + i)) * 7;
        backSvg += `<circle cx="${x}" cy="${y}" r="${r.toFixed(1)}" fill="#fef08a" opacity="0.85"/>`;
      }
    }

    const cameraTransform = computeCameraTransform({
      cameraFocus: opts.cameraFocus,
      fxList,
      sec,
      duration: opts.duration
    });

    return {
      tintStyle,
      tintBg,
      cameraTransform,
      backSvg: backSvg ? `<svg viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">${backSvg}</svg>` : "",
      frontSvg: frontSvg ? `<svg viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">${frontSvg}</svg>` : ""
    };
  }

  global.MayaCartoonFX = {
    renderLayerFX
  };
})(window);
