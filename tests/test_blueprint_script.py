"""Tests for reverse-engineer-web/scripts/extract-web-blueprint.js."""

import json
import re
import subprocess
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BLUEPRINT_JS = (
    REPO_ROOT / "reverse-engineer-web" / "scripts" / "extract-web-blueprint.js"
)

NODE_HARNESS = r"""
const fs = require('fs');
const vm = require('vm');

const scriptPath = process.argv[1];
const mode = process.argv[2];
const code = fs.readFileSync(scriptPath, 'utf8');

function makeElement(spec) {
  const attrs = Object.assign({}, spec.attrs || {});
  const style = Object.assign({
    display: 'block',
    visibility: 'visible',
    opacity: '1',
    fontFamily: 'Inter, sans-serif',
    fontSize: '16px',
    fontWeight: '400',
    color: 'rgb(15, 23, 42)',
    backgroundColor: 'rgba(0, 0, 0, 0)',
    backgroundImage: 'none',
    borderRadius: '0px',
    boxShadow: 'none',
    paddingTop: '0px',
    paddingRight: '0px',
    paddingBottom: '0px',
    paddingLeft: '0px',
    gap: '0px',
    maxWidth: 'none',
    flexDirection: 'row',
    gridTemplateColumns: 'none',
  }, spec.style || {});

  const el = {
    tagName: (spec.tag || 'div').toUpperCase(),
    id: spec.id || '',
    className: spec.className || '',
    textContent: spec.text || '',
    innerText: spec.text || '',
    children: [],
    parentElement: null,
    style: Object.assign({}, spec.inlineStyle || {}),
    __rect: spec.rect || { left: 0, top: 0, width: 1200, height: 60 },
    __style: style,
    getBoundingClientRect() {
      return Object.assign({
        left: this.__rect.left,
        top: this.__rect.top,
        width: this.__rect.width,
        height: this.__rect.height,
        right: this.__rect.left + this.__rect.width,
        bottom: this.__rect.top + this.__rect.height,
      });
    },
    getAttribute(name) {
      if (name === 'id') return this.id || null;
      if (name === 'class') return this.className || null;
      return Object.prototype.hasOwnProperty.call(attrs, name) ? attrs[name] : null;
    },
    hasAttribute(name) {
      if (name === 'id') return Boolean(this.id);
      if (name === 'class') return Boolean(this.className);
      return Object.prototype.hasOwnProperty.call(attrs, name);
    },
    setAttribute(name, val) {
      attrs[name] = String(val);
      if (name === 'loading') this.loading = String(val);
    },
    closest(sel) {
      if (sel === 'label' && spec.closestLabel) return spec.closestLabel;
      return null;
    },
    querySelectorAll(sel) {
      return queryMatch(this, sel);
    },
    querySelector(sel) {
      return queryMatch(this, sel)[0] || null;
    },
  };

  if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.tagName === 'SELECT') {
    Object.defineProperty(el, 'value', {
      get() { throw new Error('SECURITY VIOLATION: .value accessed'); },
      enumerable: true,
    });
  }
  if (el.tagName === 'IMG' && attrs.loading) {
    el.loading = attrs.loading;
  }
  for (const childSpec of spec.children || []) {
    const child = makeElement(childSpec);
    child.parentElement = el;
    el.children.push(child);
  }
  return el;
}

function walkAll(root, out = []) {
  for (const ch of root.children) {
    out.push(ch);
    walkAll(ch, out);
  }
  return out;
}

function matchesSingle(el, sel) {
  const s = sel.trim();
  if (!s || s === '*') return true;
  if (s === 'input[type="password"]') {
    return el.tagName === 'INPUT' && (el.getAttribute('type') || '').toLowerCase() === 'password';
  }
  if (s === 'img[loading="lazy"]') {
    return el.tagName === 'IMG' && (el.getAttribute('loading') || '').toLowerCase() === 'lazy';
  }
  const tagMatch = s.match(/^([a-z0-9]+)(?:\[([a-z0-9-]+)(?:=["']([^"']+)["'])?\])?$/i);
  if (tagMatch) {
    if (el.tagName.toLowerCase() !== tagMatch[1].toLowerCase()) return false;
    if (tagMatch[2]) {
      const attrVal = el.getAttribute(tagMatch[2]);
      if (tagMatch[3] !== undefined) return attrVal === tagMatch[3];
      return attrVal !== null;
    }
    return true;
  }
  const attrOnly = s.match(/^\[([a-z0-9-]+)(?:=["']([^"']+)["'])?\]$/i);
  if (attrOnly) {
    const attrVal = el.getAttribute(attrOnly[1]);
    if (attrOnly[2] !== undefined) return attrVal === attrOnly[2];
    return attrVal !== null;
  }
  return false;
}

function queryMatch(root, selector) {
  const parts = selector.split(',').map((x) => x.trim()).filter(Boolean);
  const all = walkAll(root);
  return all.filter((el) => parts.some((p) => matchesSingle(el, p)));
}

function buildScenario(name) {
  const includePassword = name !== 'no-password';
  const scrollCalls = [];

  const body = makeElement({
    tag: 'body',
    rect: { left: 0, top: 0, width: 1440, height: 1800 },
    style: {
      fontFamily: 'Inter, sans-serif',
      fontSize: '16px',
      color: 'rgb(15, 23, 42)',
      backgroundColor: 'rgb(255, 255, 255)',
    },
    children: [
      {
        tag: 'header',
        id: 'site-header',
        className: 'top-nav sticky',
        rect: { left: 0, top: 0, width: 1440, height: 72 },
        style: {
          display: 'flex',
          backgroundColor: 'rgb(248, 250, 252)',
          paddingTop: '12px',
          paddingRight: '24px',
          paddingBottom: '12px',
          paddingLeft: '24px',
          gap: '16px',
        },
        children: [
          {
            tag: 'a',
            text: 'Docs',
            attrs: { href: 'https://example.com/docs?utm_source=x#intro' },
            rect: { left: 24, top: 20, width: 60, height: 24 },
          },
          {
            tag: 'a',
            text: 'Skip',
            attrs: { href: '#top' },
            rect: { left: 90, top: 20, width: 40, height: 24 },
          },
          {
            tag: 'nav',
            attrs: { 'aria-label': 'Primary' },
            rect: { left: 140, top: 20, width: 300, height: 24 },
            children: [
              {
                tag: 'span',
                id: 'search-lbl',
                text: 'Search Docs',
                rect: { left: 150, top: 20, width: 80, height: 24 },
              },
              {
                tag: 'button',
                id: 'search-btn',
                attrs: { 'aria-labelledby': 'search-lbl' },
                text: '',
                rect: { left: 240, top: 20, width: 32, height: 24 },
              },
              {
                tag: 'button',
                id: 'img-btn',
                text: '',
                rect: { left: 280, top: 20, width: 32, height: 24 },
                children: [
                  {
                    tag: 'img',
                    attrs: { src: 'https://cdn.example.com/search.png', alt: 'Search Icon' },
                    rect: { left: 284, top: 24, width: 16, height: 16 },
                  },
                ],
              },
              {
                tag: 'div',
                attrs: { role: 'button' },
                text: '',
                rect: { left: 320, top: 20, width: 32, height: 24 },
              },
            ],
          },
          {
            tag: 'button',
            id: 'menu-btn',
            className: 'icon-only',
            text: '',
            rect: { left: 1300, top: 20, width: 40, height: 40 },
            style: {
              borderRadius: '99999px',
              backgroundColor: 'oklch(0.6 0.15 250)',
              color: 'rgba(255, 0, 128, 0.5)',
            },
          },
        ],
      },
      {
        tag: 'main',
        id: 'hero-main',
        className: 'container',
        rect: { left: 0, top: 72, width: 1200, height: 900 },
        style: { maxWidth: '1200px', paddingTop: '48px', paddingBottom: '48px' },
        children: [
          {
            tag: 'section',
            rect: { left: 0, top: 80, width: 1200, height: 300 },
            children: [],
          },
          {
            tag: 'h1',
            text: 'Build Faster',
            rect: { left: 40, top: 100, width: 600, height: 48 },
            style: { fontSize: '40px', fontWeight: '700', color: 'rgb(15, 23, 42)' },
          },
          {
            tag: 'h2',
            text: 'Overview',
            rect: { left: 40, top: 180, width: 400, height: 32 },
            style: { fontSize: '28px', fontWeight: '600', color: '#f088', backgroundColor: '#0000' },
          },
          {
            tag: 'h3',
            text: 'Details',
            rect: { left: 40, top: 230, width: 300, height: 24 },
            style: { fontSize: '20px', fontWeight: '600', backgroundColor: 'oklch(0.6 0.15 250 / 0.5)', color: '#00000000' },
          },
          {
            tag: 'p',
            text: 'Body copy here.',
            rect: { left: 40, top: 270, width: 500, height: 24 },
            style: { fontSize: '16px', backgroundColor: 'rgb(15 23 42 / 0.5)', borderRadius: '12px' },
          },
          {
            tag: 'img',
            attrs: { src: 'https://cdn.example.com/hero.png?w=800#v1', loading: 'lazy' },
            rect: { left: 40, top: 320, width: 400, height: 220 },
          },
          {
            tag: 'img',
            attrs: { src: 'https://cdn.example.com/icon.png', alt: '' },
            rect: { left: 460, top: 320, width: 24, height: 24 },
          },
          {
            tag: 'div',
            attrs: {},
            rect: { left: 40, top: 560, width: 300, height: 80 },
            style: {
              backgroundImage: 'url("https://cdn.example.com/bg.png?token=secret#top")',
              borderRadius: '12px 99999px 12px 100000px',
              color: 'not-a-color',
              boxShadow: '0 4px 12px rgba(0, 0, 0, 0.1)',
            },
          },
          {
            tag: 'form',
            attrs: { action: 'https://example.com/login?next=/app#form', method: 'post' },
            rect: { left: 40, top: 660, width: 400, height: 200 },
            children: [
              ...(includePassword ? [{
                tag: 'input',
                attrs: { type: 'password', name: 'pw', placeholder: 'Password', required: '' },
                rect: { left: 40, top: 680, width: 300, height: 40 },
              }] : []),
              {
                tag: 'label',
                attrs: { for: 'email-id' },
                text: 'Email Addr',
                rect: { left: 40, top: 715, width: 100, height: 15 },
              },
              {
                tag: 'input',
                id: 'email-id',
                attrs: { type: 'email', name: 'email', placeholder: 'Email' },
                rect: { left: 40, top: 730, width: 300, height: 40 },
              },
              {
                tag: 'input',
                attrs: { type: 'hidden', name: 'csrf' },
                rect: { left: 0, top: 0, width: 1, height: 1 },
              },
              {
                tag: 'select',
                attrs: { name: 'plan' },
                rect: { left: 40, top: 780, width: 200, height: 32 },
              },
              {
                tag: 'textarea',
                attrs: { name: 'notes', placeholder: 'Notes' },
                rect: { left: 40, top: 820, width: 300, height: 60 },
              },
            ],
          },
        ],
      },
      {
        tag: 'link',
        attrs: { rel: 'stylesheet', href: 'https://example.com/app.css?v=2#main' },
        rect: { left: 0, top: 0, width: 0, height: 0 },
      },
      {
        tag: 'script',
        attrs: { src: 'https://example.com/app.js?v=2#init' },
        rect: { left: 0, top: 0, width: 0, height: 0 },
      },
      {
        tag: 'script',
        text: 'console.log("inline");',
        rect: { left: 0, top: 0, width: 0, height: 0 },
      },
    ],
  });

  const docEl = makeElement({
    tag: 'html',
    attrs: { lang: 'en' },
    rect: { left: 0, top: 0, width: 1440, height: 1800 },
    style: { '--brand-primary': '#0f172a', '--radius-pill': '9999px' },
  });
  docEl.scrollWidth = name === 'overflow' ? 1500 : 1440;
  docEl.scrollHeight = 1800;
  docEl.children = [body];

  const doc = {
    URL: 'https://example.com/dashboard?token=abc123#section',
    title: 'Example App',
    documentElement: docEl,
    body,
    styleSheets: [
      {
        href: 'https://example.com/app.css?v=2',
        cssRules: [
          { type: 4, media: { mediaText: '(min-width: 768px)' }, cssRules: [{}, {}] },
          { type: 4, media: { mediaText: '(max-width: 48rem)' }, cssRules: [{}] },
          {
            type: 16,
            cssRules: [
              { type: 4, media: { mediaText: '(min-width: 1024px)' }, cssRules: [{}] },
            ],
          },
        ],
      },
      {
        href: 'https://thirdparty.example.com/locked.css',
        get cssRules() {
          const err = new Error('Cannot access rules');
          err.name = 'SecurityError';
          throw err;
        },
      },
    ],
    fonts: [
      { family: 'Inter', weight: '400', style: 'normal', status: 'loaded' },
    ],
    querySelectorAll(sel) { return queryMatch(docEl, sel); },
    querySelector(sel) { return queryMatch(docEl, sel)[0] || null; },
    getElementById(id) {
      return walkAll(docEl).find((el) => el.id === id) || null;
    },
    createElement(tag) {
      if (tag === 'canvas') {
        return {
          width: 1,
          height: 1,
          getContext() {
            let currentFill = '#000000';
            return {
              set fillStyle(v) { currentFill = String(v); },
              get fillStyle() { return currentFill; },
              clearRect() {},
              fillRect() {},
              getImageData() {
                if (currentFill.includes('oklch') && currentFill.includes('0.5')) {
                  return { data: [59, 130, 246, 128] };
                }
                if (currentFill.includes('oklch')) {
                  return { data: [59, 130, 246, 255] };
                }
                return { data: [0, 0, 0, 0] };
              },
            };
          },
        };
      }
      return makeElement({ tag });
    },
  };

  Object.defineProperty(doc, 'cookie', {
    get() { throw new Error('SECURITY VIOLATION: document.cookie accessed'); },
  });

  const windowObj = {
    innerWidth: 1440,
    innerHeight: 900,
    scrollY: 0,
    location: { href: 'https://example.com/dashboard?token=abc123#section' },
    document: doc,
    scrollTo(x, y) {
      scrollCalls.push([x, y]);
      this.scrollY = y;
    },
    getComputedStyle(el) {
      if (el === docEl) {
        return {
          getPropertyValue(k) { return el.__style[k] || ''; },
          length: 2,
          0: '--brand-primary',
          1: '--radius-pill',
        };
      }
      return Object.assign({}, el.__style, {
        getPropertyValue(k) { return el.__style[k] || ''; },
      });
    },
  };

  const sandbox = {
    globalThis: null,
    window: windowObj,
    document: doc,
    getComputedStyle: windowObj.getComputedStyle.bind(windowObj),
    CSSRule: { MEDIA_RULE: 4 },
  };
  Object.defineProperty(sandbox, 'localStorage', {
    get() { throw new Error('SECURITY VIOLATION: localStorage accessed'); },
  });
  Object.defineProperty(sandbox, 'sessionStorage', {
    get() { throw new Error('SECURITY VIOLATION: sessionStorage accessed'); },
  });
  sandbox.globalThis = sandbox;

  vm.createContext(sandbox);
  const initialResult = vm.runInContext(code, sandbox);
  return { sandbox, initialResult, scrollCalls, doc };
}

if (mode === 'visitor-default') {
  const { initialResult } = buildScenario('default');
  console.log(JSON.stringify(initialResult));
} else if (mode === 'no-password-overflow') {
  const { initialResult } = buildScenario('no-password');
  const over = buildScenario('overflow');
  console.log(JSON.stringify({ noPw: initialResult.signInPage, overflow: over.initialResult.page.overflowsHorizontally }));
} else if (mode === 'deep') {
  const { sandbox } = buildScenario('default');
  const res = sandbox.__reaExtractWebBlueprint({ visitorOnly: false });
  console.log(JSON.stringify(res));
} else if (mode === 'scroll-reveal') {
  const { sandbox, scrollCalls, doc } = buildScenario('default');
  const res = sandbox.__reaExtractWebBlueprint({ scrollReveal: true });
  const imgs = doc.querySelectorAll('img');
  console.log(JSON.stringify({ scrollCalls, loadings: imgs.map((i) => i.getAttribute('loading')), mode: res.mode }));
} else if (mode === 'defensive-options') {
  const { sandbox } = buildScenario('default');
  const nullRes = sandbox.__reaExtractWebBlueprint(null);
  const zeroRes = sandbox.__reaExtractWebBlueprint({ maxElements: 0, maxOutline: 0 });
  console.log(JSON.stringify({
    nullMode: nullRes.mode,
    zeroOutlineLen: zeroRes.outline.length,
    zeroBlocksLen: zeroRes.layout.blocks.length,
  }));
}
"""


class BlueprintScriptTests(unittest.TestCase):
    """Tests for extract-web-blueprint.js syntax, security, and output contract."""

    def _run_harness(self, mode: str) -> dict:
        proc = subprocess.run(
            ["node", "-e", NODE_HARNESS, str(BLUEPRINT_JS), mode],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
        return json.loads(proc.stdout)

    def test_js_syntax_check_with_node(self) -> None:
        self.assertTrue(BLUEPRINT_JS.is_file(), f"Missing {BLUEPRINT_JS}")
        proc = subprocess.run(
            ["node", "--check", str(BLUEPRINT_JS)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_static_security_invariants(self) -> None:
        self.assertTrue(BLUEPRINT_JS.is_file(), f"Missing {BLUEPRINT_JS}")
        src = BLUEPRINT_JS.read_text(encoding="utf-8")
        forbidden_tokens = [
            "document.cookie",
            "localStorage",
            "sessionStorage",
            "fetch(",
            "XMLHttpRequest",
            "eval(",
            "new Function",
        ]
        for tok in forbidden_tokens:
            self.assertNotIn(tok, src, f"Forbidden token found in blueprint script: {tok}")
        self.assertIsNone(
            re.search(r"\b(?:field|input|el|node|textarea|select)\.value\b", src),
            "Script must never read form control .value",
        )

    def test_visitor_clean_room_default_contract(self) -> None:
        data = self._run_harness("visitor-default")
        self.assertEqual(data["schemaVersion"], 1)
        self.assertEqual(data["mode"], "visitor-clean-room")
        self.assertEqual(data["provenance"], "observed (browser-script, non-REA)")
        self.assertEqual(data["url"], "https://example.com/dashboard")
        self.assertEqual(data["title"], "Example App")
        self.assertEqual(data["lang"], "en")
        self.assertTrue(data["signInPage"])
        self.assertEqual(data["viewport"], {"w": 1440, "h": 900})
        self.assertFalse(data["page"]["overflowsHorizontally"])

        # Sensitive / Deep-mode fields must be omitted in Visitor Clean-Room mode
        self.assertNotIn("cssVariables", data["design"])
        self.assertNotIn("fontFaces", data["design"])
        self.assertNotIn("breakpoints", data)
        self.assertNotIn("unreadableStylesheets", data)
        self.assertNotIn("backgroundImages", data["assets"])
        self.assertNotIn("stylesheets", data["assets"])
        self.assertNotIn("scripts", data["assets"])
        self.assertNotIn("inlineScripts", data["assets"])
        self.assertNotIn("fonts", data["assets"])

        for img in data["assets"]["images"]:
            self.assertNotIn("src", img)
            self.assertNotIn("alt", img)

        for node in data["outline"]:
            self.assertNotIn("id", node)
            self.assertNotIn("className", node)
            self.assertNotIn("src", node)
            if "href" in node:
                self.assertNotIn("?", node["href"])
                self.assertNotIn("#", node["href"])

        self.assertEqual(data["forms"][0]["action"], "https://example.com/login")
        email_fields = [f for f in data["forms"][0]["fields"] if f["name"] == "email"]
        self.assertEqual(email_fields[0]["label"], "Email Addr")
        self.assertEqual(data["links"][0]["href"], "https://example.com/docs")
        self.assertEqual(data["a11y"]["unnamedControls"], 3)
        self.assertEqual(data["a11y"]["imagesWithoutAlt"], 1)
        self.assertEqual(data["a11y"]["landmarks"], {"header": 1, "nav": 1, "main": 1})
        for ex in data["a11y"]["unnamedExamples"]:
            self.assertNotIn("#", ex)
            self.assertNotIn(".", ex)

        self.assertIn("typography", data["layout"])
        self.assertEqual(data["layout"]["typography"]["h1"], 40)
        self.assertEqual(data["layout"]["typography"]["body"], 16)
        self.assertTrue(len(data["layout"]["blocks"]) >= 1)

        flags = self._run_harness("no-password-overflow")
        self.assertFalse(flags["noPw"])
        self.assertTrue(flags["overflow"])

    def test_deep_mode_contract(self) -> None:
        data = self._run_harness("deep")
        self.assertEqual(data["mode"], "deep")
        self.assertEqual(
            data["design"]["cssVariables"],
            {"--brand-primary": "#0f172a", "--radius-pill": "9999px"},
        )
        self.assertEqual(len(data["design"]["fontFaces"]), 1)
        self.assertEqual(data["unreadableStylesheets"], 1)
        self.assertEqual(len(data["breakpoints"]), 3)
        self.assertEqual(data["breakpoints"][0]["px"], 768)
        self.assertEqual(data["breakpoints"][2]["px"], 1024)
        self.assertEqual(data["assets"]["stylesheets"], ["https://example.com/app.css"])
        self.assertEqual(data["assets"]["scripts"], ["https://example.com/app.js"])
        self.assertEqual(data["assets"]["inlineScripts"], 1)
        self.assertEqual(data["assets"]["backgroundImages"], ["https://cdn.example.com/bg.png"])
        self.assertEqual(data["assets"]["fonts"], ["Inter"])
        self.assertIn(
            "https://cdn.example.com/hero.png",
            [img["src"] for img in data["assets"]["images"]],
        )
        self.assertTrue(any("id" in n for n in data["outline"]))
        self.assertTrue(any("className" in n for n in data["outline"]))

    def test_color_normalization_and_pill_clamping(self) -> None:
        data = self._run_harness("visitor-default")
        bg_values = [item["value"] for item in data["design"]["backgrounds"]]
        text_values = [item["value"] for item in data["design"]["textColors"]]
        radii_values = [item["value"] for item in data["design"]["radii"]]

        self.assertIn("#0f172a", text_values)
        self.assertIn("#ff008080", text_values)
        self.assertIn("#ff008888", text_values)
        self.assertNotIn("#f088", text_values)
        self.assertNotIn("#00000000", text_values)
        self.assertIn("#3b82f6", bg_values)
        self.assertIn("#3b82f680", bg_values)
        self.assertIn("#0f172a80", bg_values)
        self.assertNotIn("#0000", bg_values)
        self.assertNotIn("#00000000", bg_values)
        self.assertIn("12px 9999px 12px 9999px", radii_values)
        self.assertIn("12px", radii_values)
        self.assertNotIn("99999px", radii_values)
        self.assertNotIn("100000px", radii_values)
        self.assertNotIn("not-a-color", text_values)

        skip_nodes = [n for n in data["outline"] if n.get("text") == "Skip"]
        self.assertEqual(len(skip_nodes), 1)
        self.assertNotIn("href", skip_nodes[0])

    def test_defensive_options_null_and_zero_bounds(self) -> None:
        res = self._run_harness("defensive-options")
        self.assertEqual(res["nullMode"], "visitor-clean-room")
        self.assertGreaterEqual(res["zeroOutlineLen"], 1)
        self.assertGreaterEqual(res["zeroBlocksLen"], 1)

    def test_scroll_reveal_flips_lazy_images_and_resets_scroll(self) -> None:
        res = self._run_harness("scroll-reveal")
        self.assertEqual(res["mode"], "visitor-clean-room")
        self.assertEqual(res["scrollCalls"][-1], [0, 0])
        self.assertIn("eager", res["loadings"])


if __name__ == "__main__":
    unittest.main()
