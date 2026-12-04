/* ==========================================================================
   EARTHLING EMOJI: the landing page
   ==========================================================================
   Draws the grid of faces from faces.js (written by source/build.py),
   shows the chosen face with its downloads, and copies the optional
   credit line.
   The owner tag and the footer come from the Elroy Project core.

     id="grid"       one button per face
     id="pick"       the chosen face, with a download for each size
     ?face=wink      opens with that face chosen
     id="copyCredit" copies the credit line in id="credit"
   ========================================================================== */

import { FACES, SIZES } from "./faces.js";
import { PROJECTS, ownerLink, renderSiteFoot } from "./elroy-core.js";

const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

/* What each size is for. A size not listed here is offered as "Size N". */
const SIZE_USE = {
  72: ["Small", "for chat emoji"],
  512: ["Medium", "for profile pictures"],
  1024: ["Large", "for print"]
};

const png = (name, size) => `png/${size}/earthling-${name}.png`;
const svg = name => `svg/earthling-${name}.svg`;

$("by").innerHTML = `from ${ownerLink()}`;
renderSiteFoot($("siteFoot"), "", { name: PROJECTS.earthling.name });

/* The grid. */
$("grid").innerHTML = FACES.map(f => `
  <button type="button" class="ee-face" data-face="${esc(f.name)}" aria-pressed="false">
    <img src="${esc(png(f.name, 512))}" alt="" width="96" height="96" loading="lazy">
    <span>${esc(f.label)}</span>
  </button>`).join("");

/* The chosen face and its downloads. */
function pickHTML(f) {
  const sizes = SIZES.map(size => {
    const [name, use] = SIZE_USE[size] || [`Size ${size}`, ""];
    return `<li><a class="ee-dl" href="${esc(png(f.name, size))}" download>
      <span class="ee-dl-name">${esc(name)} PNG</span>
      <span class="ee-dl-use">${size} × ${size} pixels${use ? `, ${esc(use)}` : ""}</span></a></li>`;
  }).join("");
  return `
    <img class="ee-pick-face" src="${esc(svg(f.name))}" alt="Earthling: ${esc(f.label)}" width="200" height="200">
    <h3 class="ee-pick-name">${esc(f.label)}</h3>
    <p class="ee-pick-file"><code>earthling-${esc(f.name)}</code></p>
    <ul class="ee-dls">${sizes}
      <li><a class="ee-dl" href="${esc(svg(f.name))}" download>
        <span class="ee-dl-name">SVG</span>
        <span class="ee-dl-use">Sharp at any size, for design</span></a></li>
    </ul>`;
}

function choose(name, { remember = true } = {}) {
  const f = FACES.find(x => x.name === name) || FACES[0];
  document.querySelectorAll(".ee-face").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.face === f.name)));
  $("pick").innerHTML = pickHTML(f);
  if (remember) {
    const url = new URL(location.href);
    url.searchParams.set("face", f.name);
    history.replaceState(null, "", url);
  }
}

$("grid").addEventListener("click", e => {
  const b = e.target.closest(".ee-face");
  if (!b) return;
  choose(b.dataset.face);
  /* On phones the downloads sit under the grid: bring them into view. */
  if (matchMedia("(max-width: 760px)").matches) {
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    $("pick").scrollIntoView({ behavior: still ? "auto" : "smooth", block: "nearest" });
  }
});

const asked = new URLSearchParams(location.search).get("face");
choose(asked, { remember: false });

/* Copy the optional credit line. */
$("copyCredit").addEventListener("click", async () => {
  const text = $("credit").textContent.trim();
  try {
    await navigator.clipboard.writeText(text);
    $("copyStatus").textContent = "Copied.";
  } catch {
    /* Without clipboard access: select the text so it can be copied by hand. */
    const r = document.createRange();
    r.selectNodeContents($("credit"));
    const sel = getSelection();
    sel.removeAllRanges();
    sel.addRange(r);
    $("copyStatus").textContent = "Selected. Copy it with Ctrl+C or Cmd+C.";
  }
  setTimeout(() => { $("copyStatus").textContent = ""; }, 4000);
});
