(() => {
  "use strict";

  const SKIP_TAGS = new Set(["SCRIPT", "STYLE", "NOSCRIPT", "TEMPLATE", "META", "LINK"]);
  const LANDMARK_TAGS = new Set(["header", "nav", "main", "aside", "footer"]);
  const LANDMARK_ROLES = new Set([
    "banner",
    "navigation",
    "main",
    "complementary",
    "contentinfo",
    "search",
    "region",
    "form",
  ]);
  const BLOCK_TAGS = new Set(["header", "nav", "main", "section", "article", "aside", "footer"]);

  function stripUrl(raw) {
    if (typeof raw !== "string") return "";
    const trimmed = raw.trim();
    if (!trimmed) return "";
    const qIdx = trimmed.indexOf("?");
    const hIdx = trimmed.indexOf("#");
    let end = trimmed.length;
    if (qIdx !== -1 && qIdx < end) end = qIdx;
    if (hIdx !== -1 && hIdx < end) end = hIdx;
    return trimmed.slice(0, end);
  }

  function clampByte(n) {
    return Math.max(0, Math.min(255, Math.round(n)));
  }

  function toHex2(n) {
    return clampByte(n).toString(16).padStart(2, "0");
  }

  function parseAlpha(raw) {
    if (raw === undefined || raw === null || raw === "") return 1;
    const s = String(raw).trim();
    if (s.endsWith("%")) {
      const pct = parseFloat(s.slice(0, -1));
      return Number.isFinite(pct) ? Math.max(0, Math.min(1, pct / 100)) : 1;
    }
    const num = parseFloat(s);
    return Number.isFinite(num) ? Math.max(0, Math.min(1, num)) : 1;
  }

  function parseChannel(raw) {
    const s = String(raw).trim();
    if (s.endsWith("%")) {
      const pct = parseFloat(s.slice(0, -1));
      return Number.isFinite(pct) ? clampByte((pct / 100) * 255) : 0;
    }
    const num = parseFloat(s);
    return Number.isFinite(num) ? clampByte(num) : 0;
  }

  function createColorNormalizer() {
    let ctx = null;
    function getCtx() {
      if (ctx !== null) return ctx;
      try {
        const canvas = document.createElement("canvas");
        canvas.width = 1;
        canvas.height = 1;
        ctx = canvas.getContext("2d", { willReadFrequently: true }) || false;
      } catch (_err) {
        ctx = false;
      }
      return ctx;
    }

    return function normalizeColor(raw) {
      if (typeof raw !== "string") return null;
      const val = raw.trim();
      if (!val || val === "transparent" || val === "none" || val === "inherit" || val === "initial") {
        return null;
      }

      // Direct regex parse for rgb(...) / rgba(...) to avoid canvas anti-fingerprinting jitter
      const commaMatch = val.match(
        /^rgba?\(\s*([0-9.]+%?)\s*,\s*([0-9.]+%?)\s*,\s*([0-9.]+%?)(?:\s*,\s*([0-9.]+%?))?\s*\)$/i
      );
      if (commaMatch) {
        const a = parseAlpha(commaMatch[4]);
        if (a <= 0) return null;
        const r = toHex2(parseChannel(commaMatch[1]));
        const g = toHex2(parseChannel(commaMatch[2]));
        const b = toHex2(parseChannel(commaMatch[3]));
        return a < 1 ? `#${r}${g}${b}${toHex2(a * 255)}` : `#${r}${g}${b}`;
      }

      const spaceMatch = val.match(
        /^rgba?\(\s*([0-9.]+%?)\s+([0-9.]+%?)\s+([0-9.]+%?)(?:\s*\/\s*([0-9.]+%?))?\s*\)$/i
      );
      if (spaceMatch) {
        const a = parseAlpha(spaceMatch[4]);
        if (a <= 0) return null;
        const r = toHex2(parseChannel(spaceMatch[1]));
        const g = toHex2(parseChannel(spaceMatch[2]));
        const b = toHex2(parseChannel(spaceMatch[3]));
        return a < 1 ? `#${r}${g}${b}${toHex2(a * 255)}` : `#${r}${g}${b}`;
      }

      if (/^#[0-9a-f]{3,8}$/i.test(val)) {
        const lower = val.toLowerCase();
        if (lower.length === 4) {
          return `#${lower[1]}${lower[1]}${lower[2]}${lower[2]}${lower[3]}${lower[3]}`;
        }
        if (lower.length === 5) {
          const expanded = `#${lower[1]}${lower[1]}${lower[2]}${lower[2]}${lower[3]}${lower[3]}${lower[4]}${lower[4]}`;
          return expanded.endsWith("00") ? null : expanded;
        }
        if (lower.length === 9 && lower.endsWith("00")) {
          return null;
        }
        return lower;
      }

      // Fallback via 1x1 canvas for oklch(), color(), hsl(), named colors
      const canvasCtx = getCtx();
      if (!canvasCtx) return null;
      try {
        canvasCtx.clearRect(0, 0, 1, 1);
        canvasCtx.fillStyle = "rgba(0, 0, 0, 0)";
        canvasCtx.fillStyle = val;
        canvasCtx.fillRect(0, 0, 1, 1);
        const data = canvasCtx.getImageData(0, 0, 1, 1).data;
        if (!data || data[3] === 0) return null;
        const hex = `#${toHex2(data[0])}${toHex2(data[1])}${toHex2(data[2])}`;
        return data[3] < 255 ? `${hex}${toHex2(data[3])}` : hex;
      } catch (_err) {
        return null;
      }
    };
  }

  function clampRadius(raw) {
    if (typeof raw !== "string") return null;
    const val = raw.trim();
    if (!val || val === "0px" || val === "0") return null;
    const parts = val.split(/\s+/).map((part) => {
      const m = part.match(/^([0-9.]+)px$/i);
      if (!m) return part;
      const px = parseFloat(m[1]);
      if (!Number.isFinite(px)) return part;
      return px > 9999 ? "9999px" : `${Math.round(px * 100) / 100}px`;
    });
    return parts.join(" ");
  }

  function tally(map, key) {
    if (!key) return;
    map.set(key, (map.get(key) || 0) + 1);
  }

  function rankedList(map, limit = 30) {
    return Array.from(map.entries())
      .sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0))
      .slice(0, limit)
      .map(([value, count]) => ({ value, count }));
  }

  function isVisible(style, rect) {
    if (!style) return false;
    if (style.display === "none" || style.visibility === "hidden") return false;
    if (parseFloat(style.opacity || "1") === 0) return false;
    if (rect && rect.width <= 0 && rect.height <= 0) return false;
    return true;
  }

  function parsePx(val) {
    if (typeof val !== "string") return 0;
    const n = parseFloat(val);
    return Number.isFinite(n) ? Math.round(n) : 0;
  }

  function runScrollReveal() {
    const lazyImages = document.querySelectorAll('img[loading="lazy"]');
    for (const img of lazyImages) {
      if (typeof img.setAttribute === "function") {
        img.setAttribute("loading", "eager");
      }
    }
    const pageH = Math.max(
      document.documentElement ? document.documentElement.scrollHeight || 0 : 0,
      document.body ? document.body.scrollHeight || 0 : 0,
      window.innerHeight || 0
    );
    const step = Math.max(200, Math.floor((window.innerHeight || 800) * 0.8));
    if (typeof window.scrollTo === "function") {
      for (let y = 0; y < pageH; y += step) {
        window.scrollTo(0, y);
      }
      window.scrollTo(0, 0);
    }
  }

  function extractMediaPx(mediaText) {
    const pxMatch = mediaText.match(/([0-9.]+)\s*px/i);
    if (pxMatch) return Math.round(parseFloat(pxMatch[1]));
    const emMatch = mediaText.match(/([0-9.]+)\s*(?:rem|em)/i);
    if (emMatch) return Math.round(parseFloat(emMatch[1]) * 16);
    return 0;
  }

  function getAccessibleName(el, includeContent = true) {
    const aria = el.getAttribute("aria-label");
    if (aria && aria.trim()) return aria.trim().slice(0, 120);

    const labelledBy = el.getAttribute("aria-labelledby");
    if (labelledBy && typeof document.getElementById === "function") {
      const parts = labelledBy
        .trim()
        .split(/\s+/)
        .map((id) => {
          const target = id ? document.getElementById(id) : null;
          return target && target.textContent ? target.textContent.trim() : "";
        })
        .filter(Boolean);
      if (parts.length > 0) return parts.join(" ").slice(0, 120);
    }

    if (el.id) {
      for (const lbl of Array.from(document.querySelectorAll("label"))) {
        if (lbl.getAttribute("for") === el.id && lbl.textContent && lbl.textContent.trim()) {
          return lbl.textContent.trim().slice(0, 120);
        }
      }
    }

    const wrapped = typeof el.closest === "function" ? el.closest("label") : null;
    if (wrapped && wrapped.textContent && wrapped.textContent.trim()) {
      return wrapped.textContent.trim().slice(0, 120);
    }

    if (includeContent) {
      const txt = (el.textContent || "").trim();
      if (txt) return txt.slice(0, 120);
      if (typeof el.querySelectorAll === "function") {
        for (const img of Array.from(el.querySelectorAll("img"))) {
          const alt = img.getAttribute("alt");
          if (alt && alt.trim()) return alt.trim().slice(0, 120);
        }
      }
    }

    const titleAttr = el.getAttribute("title");
    if (titleAttr && titleAttr.trim()) return titleAttr.trim().slice(0, 120);

    const placeholder = el.getAttribute("placeholder");
    return placeholder && placeholder.trim() ? placeholder.trim().slice(0, 120) : "";
  }

  function extractControlLabel(el) {
    return getAccessibleName(el, false);
  }

  function collectMediaRules(rules, bpMap, depth = 0) {
    if (!rules || depth > 8) return;
    for (const rule of Array.from(rules)) {
      if (!rule) continue;
      if (rule.media && rule.media.mediaText) {
        const query = String(rule.media.mediaText).trim();
        const existing = bpMap.get(query) || { query, px: extractMediaPx(query), count: 0 };
        existing.count += 1;
        bpMap.set(query, existing);
      }
      if (rule.cssRules) {
        collectMediaRules(rule.cssRules, bpMap, depth + 1);
      }
    }
  }

  function formatUnnamedExample(el, visitorOnly) {
    const tag = (el.tagName || "div").toLowerCase();
    if (visitorOnly) return tag;
    const id = el.id ? `#${el.id}` : "";
    const cls =
      typeof el.className === "string" && el.className.trim()
        ? `.${el.className.trim().split(/\s+/).slice(0, 2).join(".")}`
        : "";
    return `${tag}${id}${cls}`;
  }

  function extractCssUrls(bgImage) {
    if (!bgImage || bgImage === "none") return [];
    const urls = [];
    const re = /url\(\s*["']?([^"')]+)["']?\s*\)/gi;
    let match;
    while ((match = re.exec(bgImage)) !== null) {
      const cleaned = stripUrl(match[1]);
      if (cleaned && !cleaned.startsWith("data:")) {
        urls.push(cleaned);
      }
    }
    return urls;
  }

  function extractWebBlueprint(userOptions = {}) {
    const rawOpts = userOptions && typeof userOptions === "object" ? userOptions : {};
    const opts = {
      visitorOnly: rawOpts.visitorOnly !== undefined ? Boolean(rawOpts.visitorOnly) : true,
      scrollReveal: Boolean(rawOpts.scrollReveal),
      maxElements:
        Number.isFinite(rawOpts.maxElements) && rawOpts.maxElements > 0
          ? Math.floor(rawOpts.maxElements)
          : 12000,
      maxOutline:
        Number.isFinite(rawOpts.maxOutline) && rawOpts.maxOutline > 0
          ? Math.floor(rawOpts.maxOutline)
          : 900,
    };

    if (opts.scrollReveal) {
      runScrollReveal();
    }

    const normalizeColor = createColorNormalizer();
    const docEl = document.documentElement;
    const body = document.body || docEl;
    const viewW = window.innerWidth || 0;
    const viewH = window.innerHeight || 0;
    const pageW = Math.max(docEl ? docEl.scrollWidth || 0 : 0, viewW);
    const pageH = Math.max(docEl ? docEl.scrollHeight || 0 : 0, viewH);
    const overflowsHorizontally = pageW > viewW + 1;

    const fontsMap = new Map();
    const fontSizesMap = new Map();
    const fontWeightsMap = new Map();
    const textColorsMap = new Map();
    const backgroundsMap = new Map();
    const radiiMap = new Map();
    const shadowsMap = new Map();
    const spacingMap = new Map();
    const maxWidthsMap = new Map();
    const bgImagesSet = new Set();

    const typography = { h1: 0, h2: 0, h3: 0, body: 0 };
    const landmarks = {};
    let unnamedControls = 0;
    const unnamedExamples = [];
    let imagesWithoutAlt = 0;
    const outline = [];
    const blocks = [];

    let visitedCount = 0;

    function estimatePerRow(container) {
      const kids = container.children || [];
      if (kids.length <= 1) return 1;
      let firstTop = null;
      let sameRow = 0;
      for (const ch of kids) {
        if (typeof ch.getBoundingClientRect !== "function") continue;
        const r = ch.getBoundingClientRect();
        if (r.width <= 0 && r.height <= 0) continue;
        if (firstTop === null) {
          firstTop = r.top;
          sameRow = 1;
        } else if (Math.abs(r.top - firstTop) <= 4) {
          sameRow += 1;
        }
      }
      return Math.max(1, sameRow);
    }

    function walk(el, depth) {
      if (!el || SKIP_TAGS.has(el.tagName) || visitedCount >= opts.maxElements) return;
      visitedCount += 1;
      const tag = (el.tagName || "div").toLowerCase();
      const rect = typeof el.getBoundingClientRect === "function"
        ? el.getBoundingClientRect()
        : { left: 0, top: 0, width: 0, height: 0 };
      const style = getComputedStyle(el);
      const visible = isVisible(style, rect);

      if (visible) {
        if (style.fontFamily) tally(fontsMap, style.fontFamily.trim());
        if (style.fontSize) tally(fontSizesMap, style.fontSize.trim());
        if (style.fontWeight) tally(fontWeightsMap, String(style.fontWeight).trim());

        const textHex = normalizeColor(style.color);
        if (textHex) tally(textColorsMap, textHex);

        const bgHex = normalizeColor(style.backgroundColor);
        if (bgHex) tally(backgroundsMap, bgHex);

        const radius = clampRadius(style.borderRadius);
        if (radius) tally(radiiMap, radius);

        if (style.boxShadow && style.boxShadow !== "none") {
          tally(shadowsMap, style.boxShadow.trim());
        }

        for (const prop of ["paddingTop", "paddingRight", "paddingBottom", "paddingLeft", "gap"]) {
          const px = parsePx(style[prop]);
          if (px > 0) tally(spacingMap, `${px}px`);
        }

        if (style.maxWidth && style.maxWidth !== "none" && style.maxWidth !== "0px") {
          tally(maxWidthsMap, style.maxWidth.trim());
        }

        for (const u of extractCssUrls(style.backgroundImage)) {
          bgImagesSet.add(u);
        }

        if (tag === "h1" && !typography.h1) typography.h1 = parsePx(style.fontSize);
        if (tag === "h2" && !typography.h2) typography.h2 = parsePx(style.fontSize);
        if (tag === "h3" && !typography.h3) typography.h3 = parsePx(style.fontSize);
        if ((tag === "p" || tag === "body") && !typography.body) {
          typography.body = parsePx(style.fontSize);
        }

        if (LANDMARK_TAGS.has(tag)) {
          landmarks[tag] = (landmarks[tag] || 0) + 1;
        }
        const role = el.getAttribute("role");
        if (role && LANDMARK_ROLES.has(role)) {
          landmarks[role] = (landmarks[role] || 0) + 1;
        }

        const inputType = (el.getAttribute("type") || "").toLowerCase();
        const isControl =
          tag === "button" ||
          (tag === "a" && el.hasAttribute("href")) ||
          (tag === "input" && inputType !== "hidden") ||
          tag === "select" ||
          tag === "textarea" ||
          role === "button" ||
          role === "link";
        if (isControl && !getAccessibleName(el, tag === "button" || tag === "a" || role === "button" || role === "link")) {
          unnamedControls += 1;
          if (unnamedExamples.length < 10) {
            unnamedExamples.push(formatUnnamedExample(el, opts.visitorOnly));
          }
        }

        if (tag === "img" && !el.hasAttribute("alt")) {
          imagesWithoutAlt += 1;
        }

        if (BLOCK_TAGS.has(tag) && blocks.length < 40) {
          const headingEl = typeof el.querySelector === "function" ? el.querySelector("h1, h2, h3") : null;
          const block = {
            tag,
            y: Math.round(rect.top + (window.scrollY || 0)),
            w: Math.round(rect.width),
            h: Math.round(rect.height),
            pad: [
              parsePx(style.paddingTop),
              parsePx(style.paddingRight),
              parsePx(style.paddingBottom),
              parsePx(style.paddingLeft),
            ],
            perRow: estimatePerRow(el),
          };
          if (headingEl && headingEl.textContent && headingEl.textContent.trim()) {
            block.heading = headingEl.textContent.trim().slice(0, 120);
          }
          const gapPx = parsePx(style.gap);
          if (gapPx > 0) block.gap = gapPx;
          const maxW = parsePx(style.maxWidth);
          if (maxW > 0) {
            block.column = {
              maxW,
              x: Math.round(rect.left),
              w: Math.round(rect.width),
              pad: [parsePx(style.paddingLeft), parsePx(style.paddingRight)],
            };
          }
          if (bgHex) block.background = bgHex;
          blocks.push(block);
        }

        if (outline.length < opts.maxOutline) {
          const node = {
            tag,
            depth,
            box: {
              x: Math.round(rect.left),
              y: Math.round(rect.top + (window.scrollY || 0)),
              w: Math.round(rect.width),
              h: Math.round(rect.height),
            },
            font: `${style.fontSize || "16px"} ${style.fontFamily || "sans-serif"}`.trim(),
            color: textHex || "#000000",
          };
          if (role) node.role = role;
          if (!opts.visitorOnly) {
            if (el.id) node.id = el.id;
            if (typeof el.className === "string" && el.className.trim()) {
              node.className = el.className.trim();
            }
          }
          const txt = (el.textContent || "").trim();
          if (txt && (!el.children || el.children.length === 0)) {
            node.text = txt.slice(0, 200);
          }
          const href = el.getAttribute("href");
          if (href) {
            const cleanHref = stripUrl(href);
            if (cleanHref) node.href = cleanHref;
          }
          const src = el.getAttribute("src");
          if (src && !opts.visitorOnly) node.src = stripUrl(src);
          const alt = el.getAttribute("alt");
          if (alt !== null) node.alt = alt;
          const typeAttr = el.getAttribute("type");
          if (typeAttr) node.type = typeAttr;
          const nameAttr = el.getAttribute("name");
          if (nameAttr) node.name = nameAttr;
          const phAttr = el.getAttribute("placeholder");
          if (phAttr) node.placeholder = phAttr;
          if (style.display) node.display = style.display;
          if (style.display === "flex" || style.display === "inline-flex") {
            node.flex = style.flexDirection || "row";
          }
          if (style.display === "grid" || style.display === "inline-grid") {
            node.grid = style.gridTemplateColumns || "none";
          }
          if (bgHex) node.background = bgHex;
          outline.push(node);
        }
      }

      if (visitedCount < opts.maxElements && el.children) {
        for (const child of el.children) {
          walk(child, depth + 1);
        }
      }
    }

    if (body) {
      walk(body, 0);
    }

    const forms = Array.from(document.querySelectorAll("form")).map((form) => {
      const fields = Array.from(form.querySelectorAll("input, textarea, select")).map((field) => ({
        tag: (field.tagName || "input").toLowerCase(),
        type: (field.getAttribute("type") || "text").toLowerCase(),
        name: field.getAttribute("name") || "",
        label: extractControlLabel(field),
        placeholder: field.getAttribute("placeholder") || "",
        required: field.hasAttribute("required"),
      }));
      return {
        action: stripUrl(form.getAttribute("action") || ""),
        method: (form.getAttribute("method") || "get").toLowerCase(),
        fields,
      };
    });

    const links = Array.from(document.querySelectorAll("a[href]")).slice(0, 200).map((a) => ({
      text: (a.textContent || "").trim().slice(0, 120),
      href: stripUrl(a.getAttribute("href") || ""),
    }));

    const headings = Array.from(document.querySelectorAll("h1, h2, h3, h4, h5, h6")).map((h) => ({
      level: parseInt((h.tagName || "H1").slice(1), 10) || 1,
      text: (h.textContent || "").trim().slice(0, 200),
    }));

    const images = Array.from(document.querySelectorAll("img")).map((img) => {
      const rect = typeof img.getBoundingClientRect === "function"
        ? img.getBoundingClientRect()
        : { width: 0, height: 0 };
      const entry = { w: Math.round(rect.width), h: Math.round(rect.height) };
      if (!opts.visitorOnly) {
        entry.src = stripUrl(img.getAttribute("src") || "");
        const alt = img.getAttribute("alt");
        if (alt !== null) entry.alt = alt;
      }
      return entry;
    });

    const design = {
      fonts: rankedList(fontsMap),
      fontSizes: rankedList(fontSizesMap),
      fontWeights: rankedList(fontWeightsMap),
      textColors: rankedList(textColorsMap),
      backgrounds: rankedList(backgroundsMap),
      radii: rankedList(radiiMap),
      shadows: rankedList(shadowsMap),
      spacing: rankedList(spacingMap),
      maxWidths: rankedList(maxWidthsMap),
    };

    const assets = { images };

    const result = {
      schemaVersion: 1,
      mode: opts.visitorOnly ? "visitor-clean-room" : "deep",
      provenance: "observed (browser-script, non-REA)",
      url: stripUrl(document.URL || (window.location ? window.location.href : "")),
      title: document.title || "",
      lang: (docEl && docEl.getAttribute("lang")) || "",
      signInPage: document.querySelectorAll('input[type="password"]').length > 0,
      viewport: { w: viewW, h: viewH },
      page: { w: pageW, h: pageH, overflowsHorizontally },
      design,
      layout: {
        width: viewW,
        pageWidth: pageW,
        pageHeight: pageH,
        overflowsHorizontally,
        typography,
        blocks,
      },
      a11y: {
        lang: (docEl && docEl.getAttribute("lang")) || "",
        landmarks,
        unnamedControls,
        unnamedExamples,
        imagesWithoutAlt,
      },
      outline,
      forms,
      links,
      headings,
      assets,
    };

    if (!opts.visitorOnly) {
      const cssVariables = {};
      if (docEl) {
        const rootStyle = getComputedStyle(docEl);
        for (let i = 0; i < (rootStyle.length || 0); i += 1) {
          const prop = rootStyle[i];
          if (typeof prop === "string" && prop.startsWith("--")) {
            cssVariables[prop] = String(rootStyle.getPropertyValue(prop) || "").trim();
          }
        }
      }
      design.cssVariables = cssVariables;

      const fontFaces = [];
      const fontsSet = new Set();
      if (document.fonts) {
        for (const f of document.fonts) {
          fontFaces.push({
            family: String(f.family || ""),
            weight: String(f.weight || "normal"),
            style: String(f.style || "normal"),
            status: String(f.status || "unloaded"),
          });
          if (f.family) fontsSet.add(String(f.family));
        }
      }
      design.fontFaces = fontFaces;

      const bpMap = new Map();
      let unreadableStylesheets = 0;
      for (const sheet of Array.from(document.styleSheets || [])) {
        let rules;
        try {
          rules = sheet.cssRules;
        } catch (_err) {
          unreadableStylesheets += 1;
          continue;
        }
        if (!rules) continue;
        collectMediaRules(rules, bpMap, 0);
      }
      result.breakpoints = Array.from(bpMap.values()).sort((a, b) => a.px - b.px);
      result.unreadableStylesheets = unreadableStylesheets;

      assets.backgroundImages = Array.from(bgImagesSet);
      assets.stylesheets = Array.from(document.querySelectorAll('link[rel="stylesheet"]'))
        .map((l) => stripUrl(l.getAttribute("href") || ""))
        .filter(Boolean);
      const allScripts = Array.from(document.querySelectorAll("script"));
      assets.scripts = allScripts
        .map((s) => stripUrl(s.getAttribute("src") || ""))
        .filter(Boolean);
      assets.inlineScripts = allScripts.filter((s) => !s.getAttribute("src")).length;
      assets.fonts = Array.from(fontsSet);
    }

    return result;
  }

  globalThis.__reaExtractWebBlueprint = extractWebBlueprint;
  if (typeof document !== "undefined" && typeof window !== "undefined") {
    return extractWebBlueprint();
  }
  return undefined;
})();
