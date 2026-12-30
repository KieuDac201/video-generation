/**
 * Modular Character Skin Registry for the Shared Full-Body Puppet Rig.
 * All skins share the exact same 14-joint skeleton hierarchy so any pose,
 * emotion, lip-sync viseme, or walk/jump action works seamlessly across characters.
 *
 * Official Brand Mascot ("brand_mascot") is modeled faithfully after Concept 3 (Unisex):
 * tousled espresso hair with twin cowlick tuft, round gold-rimmed glasses,
 * open deep-navy utility overshirt with rolled sleeves & lightbulb enamel pin,
 * sunflower-yellow tee, warm khaki cuffed pants, and navy-and-cream sneakers.
 */
(function (global) {
  const DEFAULT_SKINS = {
    brand_mascot: {
      id: "brand_mascot",
      displayName: "Brand Mascot (Chính)",
      ink: "#1D1B1A",
      skin: "#F8CCA9",
      skinShadow: "#E2A680",
      skinHighlight: "#FFE3CA",
      blush: "#F2857C",
      hair: "#3C2B25",
      hairShadow: "#281B17",
      hairHighlight: "#60483E",
      hairStyle: "fluffy_cowlick", // tousled short hair + twin bouncy cowlick
      eyebrowColor: "#2D1E19",
      eyeIris: "#3B261E",
      glasses: {
        style: "round_gold",
        frame: "#D29E36",
        frameDark: "#9A6F1D",
        lensTint: "rgba(255, 250, 232, 0.16)",
      },
      facialHair: "none",
      outfitStyle: "open_overshirt", // open jacket over tee + rolled cuffs
      outerTop: "#2E4E7E",
      outerTopShadow: "#1F375C",
      outerTopDetail: "#1B2E4D",
      innerTop: "#F6B73C",
      innerTopShadow: "#DC9A22",
      collarStyle: "crew",
      collarColor: "#F6B73C",
      chestPin: "lightbulb", // iconic glowing enamel lightbulb pin
      pants: "#CBB28A",
      pantsShadow: "#AE946C",
      pantsCuff: "#DFCAA6",
      shoeMain: "#2E4E7E",
      shoeSole: "#FFFDF7",
      shoeLace: "#FFFDF7",
      sockColor: "#FFF7E8",
      bodyScale: { x: 1.0, y: 1.0 },
    },

    neighbor_uncle: {
      id: "neighbor_uncle",
      displayName: "Chú Hàng Xóm (Đối trọng)",
      ink: "#1D1B1A",
      skin: "#ECB58B",
      skinShadow: "#D19167",
      skinHighlight: "#FFD3B0",
      blush: "#E68374",
      hair: "#5A5857",
      hairShadow: "#3B3938",
      hairHighlight: "#868482",
      hairStyle: "parted_uncle", // neat side-part with salt-and-pepper streaks
      eyebrowColor: "#3D3A39",
      eyeIris: "#2F221C",
      glasses: {
        style: "none",
      },
      facialHair: "mustache",
      outfitStyle: "polo_shirt",
      outerTop: "#4B7A5A",
      outerTopShadow: "#355C42",
      outerTopDetail: "#274731",
      innerTop: "#FFF7E6",
      innerTopShadow: "#E7DAC0",
      collarStyle: "polo",
      collarColor: "#5C8E6C",
      chestPin: "pocket_pen",
      pants: "#6E5644",
      pantsShadow: "#523E30",
      pantsCuff: "#7E6450",
      shoeMain: "#533A29",
      shoeSole: "#D9CBB8",
      shoeLace: "#6F503B",
      sockColor: "#E8DEC9",
      bodyScale: { x: 1.06, y: 1.02 },
    },

    expert_doc: {
      id: "expert_doc",
      displayName: "Chuyên Gia / Bác Sĩ",
      ink: "#1D1B1A",
      skin: "#F6C9A8",
      skinShadow: "#DDA17D",
      skinHighlight: "#FFE2C9",
      blush: "#EF8B85",
      hair: "#2C3340",
      hairShadow: "#1B202A",
      hairHighlight: "#4D586B",
      hairStyle: "swept_neat",
      eyebrowColor: "#222731",
      eyeIris: "#2B2D38",
      glasses: {
        style: "rect_dark",
        frame: "#252A34",
        frameDark: "#14171D",
        lensTint: "rgba(215, 240, 255, 0.18)",
      },
      facialHair: "none",
      outfitStyle: "lab_coat",
      outerTop: "#F6F9FC",
      outerTopShadow: "#D7E2EC",
      outerTopDetail: "#9FB2C5",
      innerTop: "#1F8A8C",
      innerTopShadow: "#156769",
      collarStyle: "shirt_tie",
      collarColor: "#FFFFFF",
      tieColor: "#E55934",
      chestPin: "badge",
      pants: "#394452",
      pantsShadow: "#252D38",
      pantsCuff: "#485566",
      shoeMain: "#262B33",
      shoeSole: "#D8DEE6",
      shoeLace: "#3D4450",
      sockColor: "#E2E8F0",
      bodyScale: { x: 0.99, y: 1.03 },
    },
  };

  const registry = {};
  for (const [k, v] of Object.entries(DEFAULT_SKINS)) {
    registry[k] = v;
  }

  function deepMerge(base, patch) {
    const out = Object.assign({}, base);
    for (const key of Object.keys(patch || {})) {
      if (
        patch[key] &&
        typeof patch[key] === "object" &&
        !Array.isArray(patch[key]) &&
        base[key] &&
        typeof base[key] === "object"
      ) {
        out[key] = deepMerge(base[key], patch[key]);
      } else {
        out[key] = patch[key];
      }
    }
    return out;
  }

  global.MascotSkins = {
    get(id) {
      return registry[id] || registry.brand_mascot;
    },
    list() {
      return Object.keys(registry);
    },
    all() {
      return Object.values(registry);
    },
    register(id, overrides, baseId = "brand_mascot") {
      const base = registry[baseId] || registry.brand_mascot;
      registry[id] = deepMerge(base, Object.assign({ id }, overrides));
      return registry[id];
    },
  };
})(typeof window !== "undefined" ? window : globalThis);
