(function (global) {
  "use strict";

  const CHARACTER_PRESETS = {
    boy: {
      nameBn: "তরুণ ছেলে",
      voiceType: "young_male",
      scale: 1.0,
      skin: "#b97a56",
      hair: "#1b1410",
      hairStyle: "parted",
      outfit: "plaid_shirt",
      shirtColor: "#f4b942",
      shirtAccent: "#c87f17",
      pantsColor: "#264e7a",
      facialHair: "none",
      headwear: "none",
      glasses: false,
      accessories: []
    },
    father: {
      nameBn: "বাবা / বয়স্ক পুরুষ",
      voiceType: "old_male",
      scale: 1.02,
      skin: "#a86b49",
      hair: "#d9dde2",
      hairStyle: "bald_sides",
      outfit: "vest_lungi",
      shirtColor: "#f3f4f6",
      shirtAccent: "#d1d5db",
      pantsColor: "#1f6f54",
      facialHair: "mustache_grey",
      headwear: "none",
      glasses: false,
      accessories: ["gamcha"]
    },
    mother: {
      nameBn: "মা",
      voiceType: "female",
      scale: 0.98,
      skin: "#b47450",
      hair: "#1a1310",
      hairStyle: "ghomta",
      outfit: "saree",
      shirtColor: "#d93b3b",
      shirtAccent: "#0f768a",
      pantsColor: "#0f768a",
      facialHair: "none",
      headwear: "none",
      glasses: false,
      accessories: ["bindi", "nose_pin", "necklace"]
    },
    girl: {
      nameBn: "তরুণী মেয়ে",
      voiceType: "young_female",
      scale: 0.96,
      skin: "#c68863",
      hair: "#181210",
      hairStyle: "long_braid",
      outfit: "salwar",
      shirtColor: "#e11d48",
      shirtAccent: "#fbbf24",
      pantsColor: "#9f1239",
      facialHair: "none",
      headwear: "none",
      glasses: false,
      accessories: ["bindi", "earrings"]
    },
    friend: {
      nameBn: "বন্ধু",
      voiceType: "young_male",
      scale: 1.0,
      skin: "#b0714d",
      hair: "#1c1512",
      hairStyle: "spiky",
      outfit: "tshirt",
      shirtColor: "#16a34a",
      shirtAccent: "#14532d",
      pantsColor: "#1e293b",
      facialHair: "none",
      headwear: "none",
      glasses: false,
      accessories: []
    },
    brother: {
      nameBn: "বড় ভাই",
      voiceType: "young_male",
      scale: 1.0,
      skin: "#aa6c49",
      hair: "#16110e",
      hairStyle: "swept",
      outfit: "shirt",
      shirtColor: "#2563eb",
      shirtAccent: "#1d4ed8",
      pantsColor: "#334155",
      facialHair: "light_beard",
      headwear: "none",
      glasses: false,
      accessories: []
    },
    sister: {
      nameBn: "বোন",
      voiceType: "young_female",
      scale: 0.95,
      skin: "#c98b66",
      hair: "#1d1411",
      hairStyle: "ponytail",
      outfit: "salwar",
      shirtColor: "#7c3aed",
      shirtAccent: "#ddd6fe",
      pantsColor: "#4c1d95",
      facialHair: "none",
      headwear: "none",
      glasses: false,
      accessories: ["earrings"]
    },
    shopkeeper: {
      nameBn: "দোকানদার",
      voiceType: "adult_male",
      scale: 1.0,
      skin: "#a56948",
      hair: "#241b16",
      hairStyle: "parted",
      outfit: "kurta_lungi",
      shirtColor: "#9d3c52",
      shirtAccent: "#7c2d3f",
      pantsColor: "#785134",
      facialHair: "mustache_dark",
      headwear: "none",
      glasses: false,
      accessories: []
    },
    officer: {
      nameBn: "অফিসার / ম্যানেজার",
      voiceType: "adult_male",
      scale: 1.02,
      skin: "#bc7e5a",
      hair: "#1e1714",
      hairStyle: "neat",
      outfit: "formal_shirt",
      shirtColor: "#e2e8f0",
      shirtAccent: "#0284c7",
      pantsColor: "#1e293b",
      facialHair: "none",
      headwear: "none",
      glasses: true,
      accessories: ["id_card"]
    },
    doctor: {
      nameBn: "ডাক্তার",
      voiceType: "adult_male",
      scale: 1.02,
      skin: "#c28460",
      hair: "#1f1814",
      hairStyle: "neat",
      outfit: "doctor_coat",
      shirtColor: "#ffffff",
      shirtAccent: "#0ea5e9",
      pantsColor: "#1e3a5f",
      facialHair: "none",
      headwear: "none",
      glasses: true,
      accessories: ["stethoscope"]
    },
    police: {
      nameBn: "পুলিশ অফিসার",
      voiceType: "adult_male",
      scale: 1.04,
      skin: "#a96d4b",
      hair: "#1a1411",
      hairStyle: "neat",
      outfit: "police_uniform",
      shirtColor: "#2d4c6b",
      shirtAccent: "#fbbf24",
      pantsColor: "#1e354d",
      facialHair: "mustache_dark",
      headwear: "police_cap",
      glasses: false,
      accessories: ["badge"]
    },
    teacher: {
      nameBn: "শিক্ষক",
      voiceType: "old_male",
      scale: 1.02,
      skin: "#b27451",
      hair: "#9ca3af",
      hairStyle: "parted",
      outfit: "punjabi",
      shirtColor: "#fef3c7",
      shirtAccent: "#d97706",
      pantsColor: "#f8fafc",
      facialHair: "mustache_grey",
      headwear: "none",
      glasses: true,
      accessories: []
    },
    student: {
      nameBn: "ছাত্র",
      voiceType: "young_male",
      scale: 0.92,
      skin: "#c1825e",
      hair: "#191310",
      hairStyle: "spiky",
      outfit: "school_uniform",
      shirtColor: "#ffffff",
      shirtAccent: "#1d4ed8",
      pantsColor: "#1e3a8a",
      facialHair: "none",
      headwear: "none",
      glasses: false,
      accessories: ["tie"]
    },
    grandpa: {
      nameBn: "দাদু / নানু",
      voiceType: "old_male",
      scale: 0.98,
      skin: "#a46a4a",
      hair: "#e5e7eb",
      hairStyle: "bald_sides",
      outfit: "punjabi",
      shirtColor: "#e2e8f0",
      shirtAccent: "#94a3b8",
      pantsColor: "#f1f5f9",
      facialHair: "full_beard_grey",
      headwear: "tupi",
      glasses: true,
      accessories: []
    },
    grandma: {
      nameBn: "দাদি / নানি",
      voiceType: "old_female",
      scale: 0.94,
      skin: "#b07352",
      hair: "#d1d5db",
      hairStyle: "ghomta",
      outfit: "saree",
      shirtColor: "#f8fafc",
      shirtAccent: "#64748b",
      pantsColor: "#e2e8f0",
      facialHair: "none",
      headwear: "none",
      glasses: true,
      accessories: ["nose_pin"]
    },
    farmer: {
      nameBn: "কৃষক",
      voiceType: "adult_male",
      scale: 1.0,
      skin: "#9c603e",
      hair: "#1f1814",
      hairStyle: "parted",
      outfit: "vest_lungi",
      shirtColor: "#fef08a",
      shirtAccent: "#ca8a04",
      pantsColor: "#78350f",
      facialHair: "mustache_dark",
      headwear: "gamcha_head",
      glasses: false,
      accessories: []
    },
    fisherman: {
      nameBn: "জেলে / পোনাওয়ালা",
      voiceType: "adult_male",
      scale: 1.0,
      skin: "#985d3c",
      hair: "#1e1713",
      hairStyle: "parted",
      outfit: "shirt_lungi",
      shirtColor: "#7c3aed",
      shirtAccent: "#5b21b6",
      pantsColor: "#b45309",
      facialHair: "mustache_dark",
      headwear: "gamcha_cap",
      glasses: false,
      accessories: []
    },
    boss: {
      nameBn: "বস / ধনী মালিক",
      voiceType: "old_male",
      scale: 1.04,
      skin: "#c58763",
      hair: "#374151",
      hairStyle: "swept",
      outfit: "suit",
      shirtColor: "#1e293b",
      shirtAccent: "#dc2626",
      pantsColor: "#0f172a",
      facialHair: "mustache_dark",
      headwear: "none",
      glasses: true,
      accessories: ["tie"]
    },
    worker: {
      nameBn: "শ্রমিক / কর্মী",
      voiceType: "adult_male",
      scale: 1.0,
      skin: "#a26746",
      hair: "#1a1411",
      hairStyle: "spiky",
      outfit: "tshirt",
      shirtColor: "#ea580c",
      shirtAccent: "#9a3412",
      pantsColor: "#334155",
      facialHair: "light_beard",
      headwear: "helmet",
      glasses: false,
      accessories: []
    },
    chef: {
      nameBn: "বাবুর্চি / শেফ",
      voiceType: "adult_male",
      scale: 1.0,
      skin: "#b97c58",
      hair: "#211915",
      hairStyle: "neat",
      outfit: "chef_coat",
      shirtColor: "#ffffff",
      shirtAccent: "#ef4444",
      pantsColor: "#1e293b",
      facialHair: "mustache_dark",
      headwear: "chef_hat",
      glasses: false,
      accessories: []
    },
    rickshaw: {
      nameBn: "রিকশাচালক",
      voiceType: "adult_male",
      scale: 1.0,
      skin: "#9a5f3e",
      hair: "#1c1512",
      hairStyle: "parted",
      outfit: "shirt_lungi",
      shirtColor: "#0284c7",
      shirtAccent: "#0369a1",
      pantsColor: "#15803d",
      facialHair: "light_beard",
      headwear: "cap",
      glasses: false,
      accessories: ["gamcha"]
    },
    child_boy: {
      nameBn: "ছোট ছেলে",
      voiceType: "child",
      scale: 0.80,
      skin: "#c78965",
      hair: "#1a1310",
      hairStyle: "curly",
      outfit: "tshirt_shorts",
      shirtColor: "#f97316",
      shirtAccent: "#ea580c",
      pantsColor: "#1d4ed8",
      facialHair: "none",
      headwear: "none",
      glasses: false,
      accessories: []
    },
    child_girl: {
      nameBn: "ছোট মেয়ে",
      voiceType: "child",
      scale: 0.78,
      skin: "#cd906c",
      hair: "#1c1411",
      hairStyle: "twin_tails",
      outfit: "frock",
      shirtColor: "#ec4899",
      shirtAccent: "#fbcfe8",
      pantsColor: "#be185d",
      facialHair: "none",
      headwear: "none",
      glasses: false,
      accessories: []
    },
    rich_man: {
      nameBn: "মাতব্বর / জমিদার",
      voiceType: "old_male",
      scale: 1.04,
      skin: "#be805c",
      hair: "#9ca3af",
      hairStyle: "swept",
      outfit: "punjabi",
      shirtColor: "#fef9c3",
      shirtAccent: "#ca8a04",
      pantsColor: "#1e3a8a",
      facialHair: "full_beard_grey",
      headwear: "none",
      glasses: false,
      accessories: ["necklace"]
    },
    poor_man: {
      nameBn: "দরিদ্র মানুষ",
      voiceType: "adult_male",
      scale: 0.98,
      skin: "#9c6242",
      hair: "#2a201b",
      hairStyle: "messy",
      outfit: "torn_clothes",
      shirtColor: "#a8a29e",
      shirtAccent: "#78716c",
      pantsColor: "#57534e",
      facialHair: "full_beard_dark",
      headwear: "none",
      glasses: false,
      accessories: []
    },
    lawyer: {
      nameBn: "উকিল",
      voiceType: "adult_male",
      scale: 1.02,
      skin: "#b87955",
      hair: "#1e1714",
      hairStyle: "neat",
      outfit: "suit",
      shirtColor: "#111827",
      shirtAccent: "#ffffff",
      pantsColor: "#111827",
      facialHair: "none",
      headwear: "none",
      glasses: true,
      accessories: ["tie"]
    },
    reporter: {
      nameBn: "সাংবাদিক",
      voiceType: "young_female",
      scale: 0.97,
      skin: "#c58762",
      hair: "#1a1310",
      hairStyle: "shoulder_bob",
      outfit: "formal_shirt",
      shirtColor: "#0f766e",
      shirtAccent: "#14b8a6",
      pantsColor: "#1e293b",
      facialHair: "none",
      headwear: "none",
      glasses: false,
      accessories: ["id_card"]
    },
    villain: {
      nameBn: "দুষ্ট লোক / প্রতারক",
      voiceType: "old_male",
      scale: 1.03,
      skin: "#9e6343",
      hair: "#14100e",
      hairStyle: "swept",
      outfit: "shirt",
      shirtColor: "#7f1d1d",
      shirtAccent: "#450a0a",
      pantsColor: "#18181b",
      facialHair: "goatee",
      headwear: "none",
      glasses: true,
      accessories: []
    },
    aunt: {
      nameBn: "খালা / চাচি",
      voiceType: "female",
      scale: 0.98,
      skin: "#ba7b57",
      hair: "#1d1512",
      hairStyle: "bun",
      outfit: "saree",
      shirtColor: "#9333ea",
      shirtAccent: "#facc15",
      pantsColor: "#6b21a8",
      facialHair: "none",
      headwear: "none",
      glasses: false,
      accessories: ["bindi", "earrings", "necklace"]
    },
    narrator: {
      nameBn: "কথক",
      voiceType: "female",
      scale: 0.98,
      skin: "#c98b66",
      hair: "#1a1310",
      hairStyle: "shoulder_bob",
      outfit: "suit",
      shirtColor: "#0e7490",
      shirtAccent: "#22d3ee",
      pantsColor: "#083344",
      facialHair: "none",
      headwear: "none",
      glasses: false,
      accessories: []
    },
    thief: {
      nameBn: "চোর / ডাকাত",
      voiceType: "adult_male",
      scale: 1.0,
      skin: "#9e6545",
      hair: "#14100e",
      hairStyle: "messy",
      outfit: "tshirt",
      shirtColor: "#18181b",
      shirtAccent: "#3f3f46",
      pantsColor: "#09090b",
      facialHair: "light_beard",
      headwear: "thief_mask",
      glasses: false,
      accessories: []
    },
    king: {
      nameBn: "রাজা / সম্রাট",
      voiceType: "old_male",
      scale: 1.06,
      skin: "#c38560",
      hair: "#2a201b",
      hairStyle: "swept",
      outfit: "royal_robe",
      shirtColor: "#991b1b",
      shirtAccent: "#facc15",
      pantsColor: "#450a0a",
      facialHair: "full_beard_dark",
      headwear: "crown",
      glasses: false,
      accessories: ["necklace"]
    },
    queen: {
      nameBn: "রানী / রাজকন্যা",
      voiceType: "female",
      scale: 0.98,
      skin: "#cf936e",
      hair: "#1a1310",
      hairStyle: "long_braid",
      outfit: "saree",
      shirtColor: "#be185d",
      shirtAccent: "#fde047",
      pantsColor: "#831843",
      facialHair: "none",
      headwear: "crown",
      glasses: false,
      accessories: ["bindi", "necklace", "earrings"]
    },
    ghost: {
      nameBn: "ভূত / প্রেতাত্মা",
      voiceType: "old_male",
      scale: 1.04,
      skin: "#cbd5e1",
      hair: "#0f172a",
      hairStyle: "messy",
      outfit: "ghost_sheet",
      shirtColor: "#e2e8f0",
      shirtAccent: "#94a3b8",
      pantsColor: "#cbd5e1",
      facialHair: "none",
      headwear: "none",
      glasses: false,
      accessories: []
    },
    scientist: {
      nameBn: "বিজ্ঞানী",
      voiceType: "old_male",
      scale: 1.0,
      skin: "#c78965",
      hair: "#e5e7eb",
      hairStyle: "spiky",
      outfit: "doctor_coat",
      shirtColor: "#f8fafc",
      shirtAccent: "#38bdf8",
      pantsColor: "#334155",
      facialHair: "mustache_grey",
      headwear: "none",
      glasses: true,
      accessories: []
    },
    soldier: {
      nameBn: "সৈনিক / গার্ড",
      voiceType: "adult_male",
      scale: 1.05,
      skin: "#a86c4a",
      hair: "#1a1411",
      hairStyle: "neat",
      outfit: "police_uniform",
      shirtColor: "#3f6212",
      shirtAccent: "#1a2e05",
      pantsColor: "#365314",
      facialHair: "mustache_dark",
      headwear: "helmet",
      glasses: false,
      accessories: ["badge"]
    },
    judge: {
      nameBn: "বিচারক",
      voiceType: "old_male",
      scale: 1.04,
      skin: "#b37552",
      hair: "#e5e7eb",
      hairStyle: "bald_sides",
      outfit: "suit",
      shirtColor: "#0f172a",
      shirtAccent: "#ffffff",
      pantsColor: "#020617",
      facialHair: "mustache_grey",
      headwear: "none",
      glasses: true,
      accessories: ["tie"]
    },
    beggar: {
      nameBn: "অসহায় দরিদ্র / ভিক্ষুক",
      voiceType: "old_male",
      scale: 0.96,
      skin: "#945b3b",
      hair: "#9ca3af",
      hairStyle: "messy",
      outfit: "torn_clothes",
      shirtColor: "#78716c",
      shirtAccent: "#57534e",
      pantsColor: "#44403c",
      facialHair: "full_beard_grey",
      headwear: "none",
      glasses: false,
      accessories: []
    },
    groom: {
      nameBn: "বর",
      voiceType: "young_male",
      scale: 1.02,
      skin: "#bd7f5b",
      hair: "#1a1310",
      hairStyle: "neat",
      outfit: "royal_robe",
      shirtColor: "#fef08a",
      shirtAccent: "#dc2626",
      pantsColor: "#fffbeb",
      facialHair: "light_beard",
      headwear: "turban",
      glasses: false,
      accessories: ["necklace"]
    },
    bride: {
      nameBn: "কনে",
      voiceType: "young_female",
      scale: 0.96,
      skin: "#d19570",
      hair: "#181210",
      hairStyle: "ghomta",
      outfit: "saree",
      shirtColor: "#dc2626",
      shirtAccent: "#facc15",
      pantsColor: "#b91c1c",
      facialHair: "none",
      headwear: "none",
      glasses: false,
      accessories: ["bindi", "nose_pin", "necklace", "earrings"]
    }
  };

  function adjustColor(hex, amt) {
    let col = String(hex || "#888888").replace("#", "");
    if (col.length === 3) {
      col = col.split("").map((c) => c + c).join("");
    }
    const num = parseInt(col, 16);
    if (isNaN(num)) return "#888888";
    const r = Math.max(0, Math.min(255, ((num >> 16) & 255) + amt));
    const g = Math.max(0, Math.min(255, ((num >> 8) & 255) + amt));
    const b = Math.max(0, Math.min(255, (num & 255) + amt));
    return "#" + ((1 << 24) + (r << 16) + (g << 8) + b).toString(16).slice(1);
  }

  function renderPropSVG(prop, customEmoji) {
    if (customEmoji) {
      return `
        <g transform="translate(-14,-28)">
          <circle cx="14" cy="14" r="22" fill="rgba(255,255,255,0.22)" stroke="#1f1712" stroke-width="2.5"/>
          <text x="14" y="24" text-anchor="middle" font-size="30">${customEmoji}</text>
        </g>`;
    }
    switch (prop) {
      case "money":
        return `
          <g transform="translate(-8,-30)">
            <rect x="0" y="6" width="54" height="28" rx="4" fill="#16a34a" stroke="#1f1712" stroke-width="3"/>
            <rect x="0" y="0" width="54" height="28" rx="4" fill="#22c55e" stroke="#1f1712" stroke-width="3"/>
            <rect x="19" y="0" width="16" height="34" fill="#f8fafc" stroke="#1f1712" stroke-width="2.5"/>
            <text x="27" y="20" text-anchor="middle" font-size="14" font-weight="900" fill="#166534">৳</text>
          </g>`;
      case "fish":
        return `
          <g transform="translate(-15,-22)">
            <path d="M55,14 L74,2 L70,26 Z" fill="#94a3b8" stroke="#1f1712" stroke-width="3"/>
            <ellipse cx="32" cy="14" rx="28" ry="15" fill="#cbd5e1" stroke="#1f1712" stroke-width="3"/>
            <circle cx="14" cy="11" r="3.5" fill="#1f1712"/>
            <path d="M26,4 Q30,14 26,24 M36,3 Q40,14 36,25" fill="none" stroke="#64748b" stroke-width="2"/>
          </g>`;
      case "phone":
        return `
          <g transform="translate(-4,-38)">
            <rect x="0" y="0" width="28" height="46" rx="5" fill="#1e293b" stroke="#1f1712" stroke-width="3"/>
            <rect x="3" y="5" width="22" height="34" rx="2" fill="#38bdf8"/>
            <circle cx="14" cy="42.5" r="2" fill="#94a3b8"/>
          </g>`;
      case "book":
      case "file":
        return `
          <g transform="translate(-8,-32)">
            <rect x="0" y="0" width="38" height="44" rx="4" fill="#1d4ed8" stroke="#1f1712" stroke-width="3"/>
            <rect x="4" y="4" width="6" height="36" fill="#1e40af"/>
            <rect x="13" y="10" width="18" height="10" rx="2" fill="#ffffff"/>
          </g>`;
      case "box":
        return `
          <g transform="translate(-12,-24)">
            <rect x="0" y="6" width="46" height="24" rx="4" fill="#b91c1c" stroke="#1f1712" stroke-width="3"/>
            <rect x="-2" y="0" width="50" height="10" rx="3" fill="#ef4444" stroke="#1f1712" stroke-width="3"/>
            <circle cx="23" cy="12" r="3.5" fill="#facc15" stroke="#1f1712" stroke-width="2"/>
          </g>`;
      case "bag":
        return `
          <g transform="translate(-10,-12)">
            <path d="M8,0 C8,-12 28,-12 28,0" fill="none" stroke="#1f1712" stroke-width="3"/>
            <rect x="0" y="0" width="36" height="38" rx="5" fill="#d97706" stroke="#1f1712" stroke-width="3"/>
          </g>`;
      case "mic":
        return `
          <g transform="translate(0,-36)">
            <rect x="7" y="14" width="8" height="26" rx="3" fill="#1f2937" stroke="#1f1712" stroke-width="2.5"/>
            <circle cx="11" cy="10" r="10" fill="#64748b" stroke="#1f1712" stroke-width="3"/>
          </g>`;
      case "tea_cup":
      case "cup":
        return `
          <g transform="translate(-8,-24)">
            <path d="M8,-6 Q4,-14 9,-20 M16,-6 Q12,-14 17,-20" fill="none" stroke="rgba(255,255,255,0.85)" stroke-width="2.5" stroke-linecap="round"/>
            <path d="M22,6 C29,6 29,18 22,18" fill="none" stroke="#1f1712" stroke-width="3"/>
            <rect x="2" y="0" width="22" height="22" rx="4" fill="#fef3c7" stroke="#1f1712" stroke-width="3"/>
            <ellipse cx="13" cy="2" rx="9" ry="3" fill="#92400e"/>
          </g>`;
      case "food":
        return `
          <g transform="translate(-10,-24)">
            <ellipse cx="18" cy="18" rx="20" ry="9" fill="#f8fafc" stroke="#1f1712" stroke-width="3"/>
            <ellipse cx="18" cy="14" rx="14" ry="6" fill="#f97316" stroke="#1f1712" stroke-width="2"/>
          </g>`;
      case "trophy":
        return `
          <g transform="translate(-8,-34)">
            <rect x="8" y="28" width="18" height="8" fill="#78350f" stroke="#1f1712" stroke-width="2.5"/>
            <path d="M4,4 L30,4 L25,22 L9,22 Z" fill="#facc15" stroke="#1f1712" stroke-width="3"/>
          </g>`;
      case "sword":
        return `
          <g transform="translate(0,-52)">
            <rect x="6" y="42" width="12" height="6" fill="#facc15" stroke="#1f1712" stroke-width="2"/>
            <rect x="9" y="48" width="6" height="14" fill="#78350f" stroke="#1f1712" stroke-width="2"/>
            <polygon points="12,0 16,42 8,42" fill="#e2e8f0" stroke="#1f1712" stroke-width="2.5"/>
          </g>`;
      case "stick":
        return `
          <g transform="translate(2,-42)">
            <rect x="0" y="0" width="7" height="72" rx="3" fill="#78350f" stroke="#1f1712" stroke-width="2.5"/>
          </g>`;
      case "lantern":
        return `
          <g transform="translate(-6,-4)">
            <path d="M8,0 C8,-8 20,-8 20,0" fill="none" stroke="#1f1712" stroke-width="2.5"/>
            <rect x="4" y="0" width="20" height="28" rx="4" fill="#fde047" stroke="#1f1712" stroke-width="3"/>
            <circle cx="14" cy="14" r="6" fill="#f97316"/>
          </g>`;
      case "umbrella":
        return `
          <g transform="translate(-14,-56)">
            <line x1="22" y1="16" x2="22" y2="58" stroke="#1f1712" stroke-width="3.5"/>
            <path d="M0,20 C0,-2 44,-2 44,20 Z" fill="#1d4ed8" stroke="#1f1712" stroke-width="3"/>
          </g>`;
      case "key":
        return `
          <g transform="translate(-4,-16)">
            <circle cx="8" cy="10" r="8" fill="#facc15" stroke="#1f1712" stroke-width="2.5"/>
            <rect x="16" y="7" width="22" height="6" fill="#facc15" stroke="#1f1712" stroke-width="2"/>
            <rect x="30" y="13" width="5" height="6" fill="#facc15" stroke="#1f1712" stroke-width="2"/>
          </g>`;
      case "flower":
        return `
          <g transform="translate(-6,-36)">
            <line x1="14" y1="16" x2="14" y2="40" stroke="#15803d" stroke-width="3.5"/>
            <circle cx="14" cy="12" r="10" fill="#ec4899" stroke="#1f1712" stroke-width="2.5"/>
            <circle cx="14" cy="12" r="4" fill="#facc15"/>
          </g>`;
      case "letter":
        return `
          <g transform="translate(-10,-22)">
            <rect x="0" y="0" width="38" height="26" rx="3" fill="#fffbeb" stroke="#1f1712" stroke-width="3"/>
            <path d="M0,0 L19,14 L38,0" fill="none" stroke="#1f1712" stroke-width="2.5"/>
          </g>`;
      default:
        return "";
    }
  }

  function renderMouthPaths(emotion) {
    const isSad = emotion === "sad" || emotion === "crying" || emotion === "angry";
    const isHappy = emotion === "happy";
    const closed = isSad
      ? `<path d="M116,138 Q130,130 144,138" fill="none" stroke="#1f1712" stroke-width="3.5" stroke-linecap="round"/>`
      : isHappy
      ? `<path d="M113,131 Q130,145 147,131" fill="none" stroke="#1f1712" stroke-width="3.5" stroke-linecap="round"/>`
      : `<path d="M116,134 Q130,138 144,134" fill="none" stroke="#1f1712" stroke-width="3.5" stroke-linecap="round"/>`;

    const small = `<ellipse cx="130" cy="135" rx="9" ry="5" fill="#7f1d1d" stroke="#1f1712" stroke-width="2.8"/>`;
    const open = `
      <g>
        <path d="M114,130 Q130,127 146,130 Q145,146 130,146 Q115,146 114,130 Z" fill="#7f1d1d" stroke="#1f1712" stroke-width="2.8"/>
        <path d="M118,130 L142,130 L140,134 L120,134 Z" fill="#ffffff"/>
        <ellipse cx="130" cy="142" rx="7" ry="3" fill="#f87171"/>
      </g>`;
    const wide = `
      <g>
        <path d="M112,128 Q130,125 148,128 Q147,149 130,149 Q113,149 112,128 Z" fill="#7f1d1d" stroke="#1f1712" stroke-width="3"/>
        <path d="M116,128 L144,128 L142,133 L118,133 Z" fill="#ffffff"/>
        <ellipse cx="130" cy="144" rx="8" ry="4" fill="#fb7185"/>
      </g>`;

    return `
      <g class="maya-mouth-closed">${closed}</g>
      <g class="maya-mouth-small" style="display:none">${small}</g>
      <g class="maya-mouth-open" style="display:none">${open}</g>
      <g class="maya-mouth-wide" style="display:none">${wide}</g>`;
  }

  function renderEyebrows(emotion, hairColor) {
    const col = hairColor === "#e5e7eb" || hairColor === "#d9dde2" ? "#9ca3af" : "#1f1712";
    if (emotion === "angry") {
      return `
        <path d="M97,85 L120,94" stroke="${col}" stroke-width="5" stroke-linecap="round"/>
        <path d="M163,85 L140,94" stroke="${col}" stroke-width="5" stroke-linecap="round"/>`;
    }
    if (emotion === "sad" || emotion === "crying") {
      return `
        <path d="M97,94 L120,86" stroke="${col}" stroke-width="4.5" stroke-linecap="round"/>
        <path d="M163,94 L140,86" stroke="${col}" stroke-width="4.5" stroke-linecap="round"/>`;
    }
    if (emotion === "surprised") {
      return `
        <path d="M98,84 Q109,77 120,84" fill="none" stroke="${col}" stroke-width="4.5" stroke-linecap="round"/>
        <path d="M140,84 Q151,77 162,84" fill="none" stroke="${col}" stroke-width="4.5" stroke-linecap="round"/>`;
    }
    return `
      <path d="M98,88 Q109,83 120,88" fill="none" stroke="${col}" stroke-width="4.5" stroke-linecap="round"/>
      <path d="M140,88 Q151,83 162,88" fill="none" stroke="${col}" stroke-width="4.5" stroke-linecap="round"/>`;
  }

  function renderHairBack(p) {
    const h = p.hair;
    if (p.hairStyle === "ghomta" || p.headwear === "hijab") {
      return `<path d="M74,108 C70,42 190,42 186,108 L194,185 L66,185 Z" fill="${p.shirtAccent}" stroke="#1f1712" stroke-width="3.5"/>`;
    }
    if (p.hairStyle === "long_braid") {
      return `
        <path d="M78,100 C74,40 186,40 182,100 L185,175 L75,175 Z" fill="${h}" stroke="#1f1712" stroke-width="3.5"/>
        <circle cx="176" cy="182" r="10" fill="${h}" stroke="#1f1712" stroke-width="3"/>
        <circle cx="176" cy="200" r="8" fill="${h}" stroke="#1f1712" stroke-width="3"/>`;
    }
    if (p.hairStyle === "ponytail" || p.hairStyle === "bun") {
      return `<circle cx="130" cy="40" r="18" fill="${h}" stroke="#1f1712" stroke-width="3.5"/>`;
    }
    if (p.hairStyle === "twin_tails") {
      return `
        <ellipse cx="76" cy="112" rx="14" ry="26" fill="${h}" stroke="#1f1712" stroke-width="3"/>
        <ellipse cx="184" cy="112" rx="14" ry="26" fill="${h}" stroke="#1f1712" stroke-width="3"/>`;
    }
    if (p.hairStyle === "shoulder_bob") {
      return `<path d="M75,105 C72,40 188,40 185,105 L188,160 L72,160 Z" fill="${h}" stroke="#1f1712" stroke-width="3.5"/>`;
    }
    return "";
  }

  function renderHairFrontAndHat(p) {
    const h = p.hair;
    let hair = "";
    if (p.hairStyle === "bald_sides") {
      hair = `
        <path d="M77,95 C77,72 90,72 92,90 Z" fill="${h}" stroke="#1f1712" stroke-width="3"/>
        <path d="M183,95 C183,72 170,72 168,90 Z" fill="${h}" stroke="#1f1712" stroke-width="3"/>`;
    } else if (p.hairStyle === "spiky") {
      hair = `<path d="M80,96 C78,42 182,42 180,96 L172,72 L152,64 L138,76 L124,60 L108,76 L92,68 Z" fill="${h}" stroke="#1f1712" stroke-width="3.5"/>`;
    } else if (p.hairStyle === "curly" || p.hairStyle === "messy") {
      hair = `<path d="M80,92 C72,56 105,36 130,42 C155,36 188,56 180,92 C164,74 146,72 130,78 C114,72 96,74 80,92 Z" fill="${h}" stroke="#1f1712" stroke-width="3.5"/>`;
    } else if (p.hairStyle === "ghomta" || p.headwear === "hijab") {
      hair = `
        <path d="M84,92 C92,58 168,58 176,92 C154,78 106,78 84,92 Z" fill="#1a1310" stroke="#1f1712" stroke-width="3"/>
        <path d="M78,94 C78,40 182,40 182,94 C162,64 98,64 78,94 Z" fill="${p.shirtAccent}" stroke="#1f1712" stroke-width="3.5"/>`;
    } else {
      hair = `<path d="M80,95 C78,38 182,38 180,95 C162,72 118,66 80,95 Z" fill="${h}" stroke="#1f1712" stroke-width="3.5"/>`;
    }

    let hat = "";
    if (p.headwear === "police_cap") {
      hat = `
        <path d="M78,68 L182,68 L172,42 L88,42 Z" fill="#1e3a5f" stroke="#1f1712" stroke-width="3"/>
        <rect x="76" y="66" width="108" height="10" rx="4" fill="#0f172a" stroke="#1f1712" stroke-width="2.5"/>
        <circle cx="130" cy="54" r="6" fill="#fbbf24" stroke="#1f1712" stroke-width="2"/>`;
    } else if (p.headwear === "chef_hat") {
      hat = `
        <path d="M88,65 C75,34 112,24 130,30 C148,24 185,34 172,65 Z" fill="#ffffff" stroke="#1f1712" stroke-width="3"/>
        <rect x="88" y="58" width="84" height="14" rx="3" fill="#ffffff" stroke="#1f1712" stroke-width="3"/>`;
    } else if (p.headwear === "tupi") {
      hat = `<path d="M86,68 C88,42 172,42 174,68 Z" fill="#ffffff" stroke="#1f1712" stroke-width="3"/>`;
    } else if (p.headwear === "gamcha_head" || p.headwear === "gamcha_cap") {
      hat = `
        <path d="M80,74 C86,44 174,44 180,74 Z" fill="#16a34a" stroke="#1f1712" stroke-width="3"/>
        <path d="M84,66 L176,66" stroke="#fef08a" stroke-width="4" stroke-dasharray="8 6"/>`;
    } else if (p.headwear === "cap") {
      hat = `
        <path d="M80,72 C84,42 176,42 180,72 Z" fill="#2563eb" stroke="#1f1712" stroke-width="3"/>
        <rect x="80" y="68" width="114" height="9" rx="4" fill="#1d4ed8" stroke="#1f1712" stroke-width="2.5"/>`;
    } else if (p.headwear === "helmet") {
      hat = `
        <path d="M78,74 C78,36 182,36 182,74 Z" fill="#facc15" stroke="#1f1712" stroke-width="3"/>
        <rect x="74" y="70" width="112" height="8" rx="4" fill="#eab308" stroke="#1f1712" stroke-width="2.5"/>`;
    } else if (p.headwear === "beanie") {
      hat = `
        <circle cx="130" cy="30" r="10" fill="#fef08a" stroke="#1f1712" stroke-width="2.5"/>
        <path d="M78,78 C80,34 180,34 182,78 Z" fill="#dc2626" stroke="#1f1712" stroke-width="3"/>
        <rect x="75" y="70" width="110" height="14" rx="6" fill="#b91c1c" stroke="#1f1712" stroke-width="3"/>
        <path d="M96,70 L96,84 M118,70 L118,84 M142,70 L142,84 M164,70 L164,84" stroke="#fca5a5" stroke-width="2"/>`;
    } else if (p.headwear === "hood") {
      hat = `
        <path d="M72,118 C64,34 196,34 188,118 L182,158 L78,158 Z" fill="none" stroke="${p.shirtColor}" stroke-width="14"/>
        <path d="M72,118 C64,34 196,34 188,118" fill="none" stroke="#1f1712" stroke-width="3.5"/>`;
    } else if (p.headwear === "crown") {
      hat = `
        <polygon points="88,64 88,30 110,48 130,22 150,48 172,30 172,64" fill="#facc15" stroke="#1f1712" stroke-width="3"/>
        <circle cx="130" cy="48" r="5" fill="#dc2626"/>
        <circle cx="104" cy="52" r="4" fill="#0284c7"/>
        <circle cx="156" cy="52" r="4" fill="#0284c7"/>`;
    } else if (p.headwear === "turban") {
      hat = `
        <path d="M74,76 C74,30 186,30 186,76 Z" fill="#dc2626" stroke="#1f1712" stroke-width="3"/>
        <path d="M82,62 Q130,44 178,62" fill="none" stroke="#facc15" stroke-width="4.5"/>
        <circle cx="130" cy="44" r="7" fill="#facc15" stroke="#1f1712" stroke-width="2"/>`;
    } else if (p.headwear === "thief_mask") {
      hat = `
        <path d="M78,76 C80,38 180,38 182,76 Z" fill="#18181b" stroke="#000000" stroke-width="3"/>
        <path d="M82,92 L178,92 L176,118 L84,118 Z" fill="#18181b" opacity="0.92"/>`;
    }

    return hair + hat;
  }

  function renderFacialHairAndFaceExtras(p) {
    let extras = "";
    if (p.facialHair === "mustache_grey") {
      extras += `<path d="M108,125 Q130,114 152,125 Q140,130 130,126 Q120,130 108,125 Z" fill="#e5e7eb" stroke="#1f1712" stroke-width="2.5"/>`;
    } else if (p.facialHair === "mustache_dark") {
      extras += `<path d="M108,125 Q130,114 152,125 Q140,130 130,126 Q120,130 108,125 Z" fill="#1f1712" stroke="#1f1712" stroke-width="2"/>`;
    } else if (p.facialHair === "light_beard") {
      extras += `<path d="M88,126 Q130,164 172,126 Q168,154 130,158 Q92,154 88,126 Z" fill="rgba(26,20,16,0.25)"/>`;
    } else if (p.facialHair === "goatee") {
      extras += `<path d="M118,142 L142,142 L130,162 Z" fill="#1f1712"/>`;
    } else if (p.facialHair === "full_beard_grey") {
      extras += `<path d="M85,120 Q130,178 175,120 L166,156 Q130,176 94,156 Z" fill="#e5e7eb" stroke="#1f1712" stroke-width="3"/>`;
    } else if (p.facialHair === "full_beard_dark") {
      extras += `<path d="M85,120 Q130,178 175,120 L166,156 Q130,176 94,156 Z" fill="#27201c" stroke="#1f1712" stroke-width="3"/>`;
    }

    if (p.accessories.includes("bindi")) {
      extras += `<circle cx="130" cy="84" r="3.5" fill="#dc2626"/>`;
    }
    if (p.accessories.includes("nose_pin")) {
      extras += `<circle cx="137" cy="119" r="2.6" fill="#facc15" stroke="#1f1712" stroke-width="1.2"/>`;
    }
    if (p.glasses) {
      extras += `
        <g fill="rgba(255,255,255,0.22)" stroke="#1f1712" stroke-width="3">
          <rect x="92" y="92" width="32" height="24" rx="6"/>
          <rect x="136" y="92" width="32" height="24" rx="6"/>
          <line x1="124" y1="103" x2="136" y2="103"/>
        </g>`;
    }
    return extras;
  }

  function renderTorsoAndLegs(p, bottomType) {
    const darkShirt = adjustColor(p.shirtColor, -24);
    const lightShirt = adjustColor(p.shirtColor, 34);
    let legs = "";

    if (bottomType === "lungi") {
      legs = `
        <rect x="94" y="275" width="72" height="115" rx="4" fill="${p.pantsColor}" stroke="#1f1712" stroke-width="3.5"/>
        <path d="M112,275 L112,390 M130,275 L130,390 M148,275 L148,390 M94,305 L166,305 M94,335 L166,335 M94,365 L166,365" stroke="rgba(255,255,255,0.25)" stroke-width="2.5"/>`;
    } else if (bottomType === "skirt_saree") {
      legs = `
        <path d="M94,265 L166,265 L178,392 L82,392 Z" fill="${p.pantsColor}" stroke="#1f1712" stroke-width="3.5"/>
        <rect x="83" y="376" width="94" height="16" fill="${p.shirtAccent}" stroke="#1f1712" stroke-width="2.5"/>`;
    } else if (bottomType === "shorts") {
      legs = `
        <rect x="96" y="275" width="30" height="45" fill="${p.pantsColor}" stroke="#1f1712" stroke-width="3.5"/>
        <rect x="134" y="275" width="30" height="45" fill="${p.pantsColor}" stroke="#1f1712" stroke-width="3.5"/>
        <rect x="100" y="320" width="22" height="68" fill="${p.skin}" stroke="#1f1712" stroke-width="3"/>
        <rect x="138" y="320" width="22" height="68" fill="${p.skin}" stroke="#1f1712" stroke-width="3"/>`;
    } else {
      legs = `
        <rect x="96" y="275" width="30" height="115" rx="4" fill="${p.pantsColor}" stroke="#1f1712" stroke-width="3.5"/>
        <rect x="134" y="275" width="30" height="115" rx="4" fill="${p.pantsColor}" stroke="#1f1712" stroke-width="3.5"/>`;
    }

    const shoes = p.outfit === "ghost_sheet"
      ? ""
      : `
        <ellipse cx="111" cy="396" rx="18" ry="8" fill="#1f2937" stroke="#1f1712" stroke-width="3"/>
        <ellipse cx="149" cy="396" rx="18" ry="8" fill="#1f2937" stroke="#1f1712" stroke-width="3"/>`;

    let torso = `<rect x="88" y="172" width="84" height="106" rx="18" fill="${p.shirtColor}" stroke="#1f1712" stroke-width="3.5"/>`;
    if (p.outfit === "plaid_shirt") {
      torso += `
        <path d="M108,174 L108,276 M130,174 L130,276 M152,174 L152,276 M90,204 L170,204 M90,236 L170,236" stroke="${p.shirtAccent}" stroke-width="2.5" opacity="0.55"/>
        <line x1="130" y1="178" x2="130" y2="276" stroke="#1f1712" stroke-width="2.5"/>`;
    } else if (p.outfit === "sweater") {
      torso += `
        <rect x="108" y="172" width="44" height="12" rx="4" fill="${darkShirt}" stroke="#1f1712" stroke-width="2.5"/>
        <path d="M90,210 L170,210 M90,236 L170,236" stroke="${lightShirt}" stroke-width="5" opacity="0.7"/>
        <path d="M98,210 L114,195 L130,210 L146,195 L162,210" fill="none" stroke="#ffffff" stroke-width="2.5" opacity="0.65"/>
        <rect x="88" y="264" width="84" height="14" rx="4" fill="${darkShirt}" stroke="#1f1712" stroke-width="2.5"/>`;
    } else if (p.outfit === "jacket") {
      torso += `
        <path d="M104,172 L130,194 L156,172" fill="${darkShirt}" stroke="#1f1712" stroke-width="3"/>
        <line x1="130" y1="194" x2="130" y2="278" stroke="#e2e8f0" stroke-width="3.5"/>
        <rect x="96" y="232" width="22" height="22" rx="3" fill="${darkShirt}" stroke="#1f1712" stroke-width="2"/>
        <rect x="142" y="232" width="22" height="22" rx="3" fill="${darkShirt}" stroke="#1f1712" stroke-width="2"/>`;
    } else if (p.outfit === "shawl") {
      const shawlCol = p.shirtAccent && p.shirtAccent !== p.shirtColor ? p.shirtAccent : "#78350f";
      const shawlBorder = adjustColor(shawlCol, 55);
      torso += `
        <path d="M84,174 Q130,192 176,174 L182,278 L78,278 Z" fill="${shawlCol}" stroke="#1f1712" stroke-width="3.5"/>
        <path d="M86,184 Q130,235 174,184" fill="none" stroke="${shawlBorder}" stroke-width="4" opacity="0.7"/>
        <rect x="80" y="262" width="100" height="14" rx="3" fill="${shawlBorder}" stroke="#1f1712" stroke-width="2.5"/>`;
    } else if (p.outfit === "raincoat") {
      torso = `
        <path d="M86,172 L174,172 L182,310 L78,310 Z" fill="#eab308" stroke="#1f1712" stroke-width="3.5"/>
        <line x1="130" y1="172" x2="130" y2="310" stroke="#1f1712" stroke-width="3"/>
        <circle cx="122" cy="200" r="3" fill="#1f1712"/>
        <circle cx="122" cy="230" r="3" fill="#1f1712"/>
        <circle cx="122" cy="260" r="3" fill="#1f1712"/>`;
    } else if (p.outfit === "vest_lungi") {
      torso = `
        <rect x="88" y="172" width="84" height="106" rx="18" fill="${p.shirtColor}" stroke="#1f1712" stroke-width="3.5"/>
        <path d="M108,172 Q130,206 152,172" fill="${p.skin}" stroke="#1f1712" stroke-width="3"/>`;
    } else if (p.outfit === "torn_clothes") {
      torso += `
        <rect x="104" y="210" width="22" height="18" fill="#57534e" stroke="#1f1712" stroke-width="2"/>
        <rect x="140" y="236" width="18" height="20" fill="#44403c" stroke="#1f1712" stroke-width="2"/>`;
    } else if (p.outfit === "saree") {
      torso += `<path d="M90,174 L145,174 L172,276 L112,276 Z" fill="${p.pantsColor}" stroke="#1f1712" stroke-width="3"/>`;
    } else if (p.outfit === "royal_robe") {
      torso += `<rect x="122" y="174" width="16" height="102" fill="${p.shirtAccent}" stroke="#1f1712" stroke-width="2.5"/>`;
    } else if (p.outfit === "suit" || p.outfit === "doctor_coat") {
      torso += `
        <path d="M116,172 L130,218 L144,172 Z" fill="#ffffff" stroke="#1f1712" stroke-width="2.5"/>
        <polygon points="127,184 133,184 136,225 130,232 124,225" fill="${p.shirtAccent}" stroke="#1f1712" stroke-width="2"/>`;
    } else {
      torso += `<path d="M112,172 L130,192 L148,172" fill="none" stroke="${darkShirt}" stroke-width="3"/>`;
    }

    if (p.accessories.includes("shawl_wrap")) {
      torso += `
        <path d="M84,174 Q130,224 176,174 L178,248 L82,248 Z" fill="#7c2d12" stroke="#1f1712" stroke-width="3" opacity="0.94"/>
        <path d="M84,234 L176,234" stroke="#facc15" stroke-width="4"/>`;
    }
    if (p.accessories.includes("muffler")) {
      torso += `
        <rect x="136" y="172" width="18" height="64" rx="4" fill="#dc2626" stroke="#1f1712" stroke-width="2.8"/>
        <rect x="102" y="164" width="56" height="20" rx="8" fill="#ef4444" stroke="#1f1712" stroke-width="3"/>
        <path d="M136,196 L154,196 M136,214 L154,214" stroke="#fef08a" stroke-width="3"/>`;
    }
    if (p.accessories.includes("gamcha")) {
      torso += `
        <rect x="148" y="168" width="22" height="72" rx="4" fill="#dc2626" stroke="#1f1712" stroke-width="2.5"/>
        <path d="M148,184 L170,184 M148,202 L170,202 M148,220 L170,220 M159,168 L159,240" stroke="#ffffff" stroke-width="2.5"/>`;
    }
    if (p.accessories.includes("necklace")) {
      torso += `<path d="M110,176 Q130,200 150,176" fill="none" stroke="#facc15" stroke-width="4.5" stroke-linecap="round"/>`;
    }
    if (p.accessories.includes("stethoscope")) {
      torso += `
        <path d="M108,174 C106,216 154,216 152,174" fill="none" stroke="#334155" stroke-width="4.5"/>
        <circle cx="130" cy="222" r="7" fill="#94a3b8" stroke="#1f1712" stroke-width="2.5"/>`;
    }
    if (p.accessories.includes("id_card")) {
      torso += `<rect x="140" y="200" width="18" height="24" rx="2" fill="#ffffff" stroke="#1f1712" stroke-width="2"/>`;
    }
    if (p.accessories.includes("badge")) {
      torso += `<polygon points="150,196 154,204 162,204 156,209 158,217 150,212 142,217 144,209 138,204 146,204" fill="#fbbf24" stroke="#1f1712" stroke-width="1.5"/>`;
    }
    if (p.accessories.includes("tie")) {
      torso += `<polygon points="126,184 134,184 137,225 130,234 123,225" fill="#dc2626" stroke="#1f1712" stroke-width="2"/>`;
    }

    return legs + shoes + torso;
  }

  function renderArm(side, p, pose, prop, customEmoji) {
    const isLeft = side === "left";
    const pivotX = isLeft ? 88 : 172;
    const pivotY = 186;
    let sleeveColor = p.shirtColor;
    if (p.outfit === "vest_lungi") sleeveColor = p.skin;
    else if (p.outfit === "raincoat") sleeveColor = "#eab308";
    else if (p.outfit === "shawl" && p.shirtAccent) sleeveColor = p.shirtAccent;

    let angle = isLeft ? 10 : -10;
    if (pose === "pointing" && !isLeft) angle = -78;
    else if (pose === "waving" && !isLeft) angle = -125;
    else if (pose === "holding" && !isLeft) angle = -55;
    else if (pose === "holding" && isLeft) angle = 45;
    else if (pose === "thinking" && !isLeft) angle = -110;
    else if (pose === "crying_wipe" && !isLeft) angle = -115;

    const handX = isLeft ? -6 : 6;
    const handY = 74;
    const propMarkup = !isLeft && ((prop && prop !== "none") || customEmoji)
      ? `<g transform="translate(${handX},${handY})">${renderPropSVG(prop, customEmoji)}</g>`
      : "";

    return `
      <g class="maya-arm-${side}" transform="translate(${pivotX},${pivotY}) rotate(${angle})">
        <rect x="-11" y="0" width="22" height="44" rx="10" fill="${sleeveColor}" stroke="#1f1712" stroke-width="3.2"/>
        <rect x="-9" y="34" width="18" height="38" rx="9" fill="${p.skin}" stroke="#1f1712" stroke-width="3.2"/>
        <circle cx="0" cy="74" r="10.5" fill="${p.skin}" stroke="#1f1712" stroke-width="3.2"/>
        ${propMarkup}
      </g>`;
  }

  function resolveBottomType(origOutfit, newOutfit, explicitBottom) {
    if (explicitBottom) return explicitBottom;
    if (newOutfit.includes("lungi")) return "lungi";
    if (newOutfit === "saree" || newOutfit === "frock" || newOutfit === "royal_robe" || newOutfit === "ghost_sheet") {
      return "skirt_saree";
    }
    if (newOutfit === "tshirt_shorts") return "shorts";
    if (newOutfit === "sweater" || newOutfit === "jacket" || newOutfit === "shawl" || newOutfit === "raincoat") {
      if (origOutfit.includes("lungi")) return "lungi";
      if (origOutfit === "saree" || origOutfit === "frock" || origOutfit === "royal_robe") return "skirt_saree";
      if (origOutfit === "tshirt_shorts") return "shorts";
    }
    return "pants";
  }

  function renderCharacterSVG(charId, options) {
    const opts = options || {};
    const basePreset = CHARACTER_PRESETS[charId] || CHARACTER_PRESETS.boy;
    const preset = Object.assign({}, basePreset);
    const origOutfit = basePreset.outfit;

    if (opts.outfit) preset.outfit = opts.outfit;
    if (opts.shirtColor) preset.shirtColor = opts.shirtColor;
    if (opts.pantsColor) preset.pantsColor = opts.pantsColor;
    if (opts.skin) preset.skin = opts.skin;
    if (opts.hairColor) preset.hair = opts.hairColor;
    if (opts.hairStyle) preset.hairStyle = opts.hairStyle;
    if (opts.facialHair) preset.facialHair = opts.facialHair;
    if (opts.headwear) preset.headwear = opts.headwear;
    if (typeof opts.glasses === "boolean") preset.glasses = opts.glasses;

    if (Array.isArray(opts.accessories) && opts.accessories.length > 0) {
      const faceKeep = (basePreset.accessories || []).filter((a) =>
        a === "bindi" || a === "nose_pin" || a === "earrings"
      );
      preset.accessories = Array.from(new Set(faceKeep.concat(opts.accessories)));
    }

    const bottomType = resolveBottomType(origOutfit, preset.outfit, opts.bottomType);
    const charScale = typeof opts.scale === "number" && opts.scale > 0 ? opts.scale : (preset.scale || 1.0);
    const emotion = opts.emotion || "neutral";
    const pose = opts.pose || "idle";
    const prop = opts.prop || "none";
    const customEmoji = opts.customEmoji || "";

    const flipTransform = opts.flip ? "translate(260,0) scale(-1,1) " : "";
    const scaleOrigin = `translate(130,402) scale(${charScale}) translate(-130,-402)`;

    const tears = emotion === "crying"
      ? `<g class="maya-tears">
           <path d="M104,112 Q100,132 104,148" fill="none" stroke="#38bdf8" stroke-width="5" stroke-linecap="round"/>
           <path d="M156,112 Q160,132 156,148" fill="none" stroke="#38bdf8" stroke-width="5" stroke-linecap="round"/>
         </g>`
      : "";

    return `
      <svg class="maya-char-svg" viewBox="0 0 260 420" xmlns="http://www.w3.org/2000/svg" data-emotion="${emotion}">
        <g transform="${flipTransform}${scaleOrigin}">
          <ellipse cx="130" cy="402" rx="54" ry="11" fill="rgba(0,0,0,0.28)"/>
          ${renderHairBack(preset)}
          ${renderArm("left", preset, pose, "none", "")}
          ${renderTorsoAndLegs(preset, bottomType)}
          <rect x="118" y="148" width="24" height="28" rx="8" fill="${adjustColor(preset.skin, -14)}" stroke="#1f1712" stroke-width="3"/>
          <g class="maya-head">
            <circle cx="80" cy="108" r="10" fill="${preset.skin}" stroke="#1f1712" stroke-width="3"/>
            <circle cx="180" cy="108" r="10" fill="${preset.skin}" stroke="#1f1712" stroke-width="3"/>
            <rect x="80" y="54" width="100" height="104" rx="46" fill="${preset.skin}" stroke="#1f1712" stroke-width="3.5"/>
            <g class="maya-eyes">
              <ellipse cx="109" cy="104" rx="11.5" ry="12.5" fill="#ffffff" stroke="#1f1712" stroke-width="2.8"/>
              <circle cx="110" cy="104" r="5.5" fill="#1f1712"/>
              <circle cx="112" cy="102" r="2" fill="#ffffff"/>
              <ellipse cx="151" cy="104" rx="11.5" ry="12.5" fill="#ffffff" stroke="#1f1712" stroke-width="2.8"/>
              <circle cx="150" cy="104" r="5.5" fill="#1f1712"/>
              <circle cx="152" cy="102" r="2" fill="#ffffff"/>
              <rect class="maya-eyelids" x="94" y="90" width="72" height="28" fill="${preset.skin}" opacity="0"/>
            </g>
            ${renderEyebrows(emotion, preset.hair)}
            <path d="M128,108 Q134,116 127,120" fill="none" stroke="${adjustColor(preset.skin, -36)}" stroke-width="3" stroke-linecap="round"/>
            ${renderFacialHairAndFaceExtras(preset)}
            ${tears}
            ${renderMouthPaths(emotion)}
            ${renderHairFrontAndHat(preset)}
          </g>
          ${renderArm("right", preset, pose, prop, customEmoji)}
        </g>
      </svg>`;
  }

  function setCharacterFrameState(containerEl, opts) {
    if (!containerEl) return;
    const o = opts || {};
    const mouthLevel = o.mouth || "closed";
    const blink = !!o.blink;

    const states = ["closed", "small", "open", "wide"];
    states.forEach((st) => {
      const node = containerEl.querySelector(`.maya-mouth-${st}`);
      if (node) node.style.display = st === mouthLevel ? "block" : "none";
    });

    const lids = containerEl.querySelector(".maya-eyelids");
    if (lids) lids.setAttribute("opacity", blink ? "1" : "0");

    const head = containerEl.querySelector(".maya-head");
    if (head && typeof o.headBob === "number") {
      head.setAttribute("transform", `translate(0, ${o.headBob.toFixed(2)})`);
    }
  }

  global.MayaCartoonChars = {
    CHARACTER_PRESETS,
    getPresetIds: function () {
      return Object.keys(CHARACTER_PRESETS);
    },
    renderCharacterSVG,
    setCharacterFrameState
  };
})(window);
