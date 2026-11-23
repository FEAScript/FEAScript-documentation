/**
 * ════════════════════════════════════════════════════════════════
 *  FEAScript Documentation
 *  Finite Element Simulation in JavaScript
 *  https://docs.feascript.com
 *  CC BY 4.0 License © 2024–2026 FEAScript
 * ════════════════════════════════════════════════════════════════
 */

// Replaces each figure image of the FEAScript style (an SVG whose root has the class "fig") with the SVG itself, so
// that its colors follow the CSS variables of the light and dark themes (see src/css/custom.css). Other images,
// such as the black line art of the 0.2.0 and 0.3.1 docs and the logos, stay images. The same code is in
// feascript-website.js of FEAScript-website.

const sources = new Map();

function readSvg(src) {
  if (!sources.has(src)) {
    sources.set(
      src,
      fetch(src)
        .then((response) => (response.ok ? response.text() : ""))
        .catch(() => ""),
    );
  }
  return sources.get(src);
}

async function inlineFigure(image) {
  if (image.dataset.figure) return;
  image.dataset.figure = "checked";
  const content = await readSvg(image.getAttribute("src"));
  if (!/<svg[^>]*class="fig"/.test(content) || !image.isConnected) return;
  const svg = new DOMParser().parseFromString(content, "image/svg+xml").documentElement;
  if (svg.nodeName !== "svg") return;
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", image.getAttribute("alt") || "");
  svg.removeAttribute("height");
  image.replaceWith(document.importNode(svg, true));
}

function inlineFigures() {
  document
    .querySelectorAll('.markdown img[src$=".svg"], .markdown img[src^="data:image/svg+xml"]')
    .forEach((image) => inlineFigure(image));
}

export function onRouteDidUpdate() {
  // After the new page has rendered
  window.requestAnimationFrame(inlineFigures);
}
