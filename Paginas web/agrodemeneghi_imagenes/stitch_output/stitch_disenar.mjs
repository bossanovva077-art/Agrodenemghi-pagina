/**
 * stitch_disenar.mjs
 * Genera el diseño completo de AgroDemeneghi usando Google Stitch SDK
 * y descarga los HTML generados para integrarlos al sitio.
 */
import { stitch, StitchToolClient } from "@google/stitch-sdk";
import https from "https";
import http from "http";
import fs from "fs";

process.env.STITCH_API_KEY = "AQ.Ab8RN6KOhXRUJhyZd2GEiLQmyn1WeVbg1DldKp-FYpGzF6UQPA";
const client = new StitchToolClient({ apiKey: process.env.STITCH_API_KEY });

// Download from URL (http or https)
function downloadText(url) {
  return new Promise((resolve, reject) => {
    const lib = url.startsWith("https") ? https : http;
    lib.get(url, (res) => {
      if (res.statusCode === 301 || res.statusCode === 302) {
        return downloadText(res.headers.location).then(resolve).catch(reject);
      }
      let data = "";
      res.on("data", (chunk) => data += chunk);
      res.on("end", () => resolve(data));
    }).on("error", reject);
  });
}

// Get design component from raw response
function getDesignComponent(raw) {
  for (const comp of raw.outputComponents || []) {
    if (comp.design && comp.design.screens) return comp.design;
  }
  return null;
}

// Generate a screen and get its HTML
async function generateScreen(projectId, prompt, name) {
  console.log(`\n[${name}] Generando...`);
  const raw = await client.callTool("generate_screen_from_text", { projectId, prompt });
  const design = getDesignComponent(raw);
  if (!design || !design.screens?.[0]) {
    console.log(`  WARN: No screens found for ${name}`);
    return null;
  }
  const screen = design.screens[0];
  const htmlUrl = screen.htmlCode?.downloadUrl;
  if (!htmlUrl) {
    console.log(`  WARN: No htmlCode URL for ${name}`);
    return null;
  }
  console.log(`  Descargando HTML...`);
  const html = await downloadText(htmlUrl);
  const outFile = `stitch_${name}.html`;
  fs.writeFileSync(outFile, html);
  console.log(`  Guardado: ${outFile} (${Math.round(html.length/1024)}KB)`);

  // Also save screenshot URL
  const screenshotUrl = screen.screenshot?.downloadUrl;
  if (screenshotUrl) fs.writeFileSync(`stitch_${name}_screenshot.txt`, screenshotUrl);

  return { html, htmlUrl, screenshotUrl, screenId: screen.name, screen };
}

async function main() {
  // Create project
  console.log("Creando proyecto AgroDemeneghi...");
  const proj = await stitch.createProject("AgroDemeneghi Redesign");
  const projectId = proj.projectId || proj.id;
  console.log("Project ID:", projectId);

  const results = {};

  // ─── 1. LANDING PAGE COMPLETA ─────────────────────────────────────────────
  results.landing = await generateScreen(projectId,
    `Complete modern landing page for AgroDemeneghi, a premium agricultural supplies company in Isla, Veracruz, Mexico.
    Brand: Forest green #2d6e1e, lime green #7fc01e, warm orange #d44a0f. Dark background #0f100e.
    Font: Fraunces serif for headings, Inter for body.

    SECTIONS (all must be present):

    1. STICKY NAV: Logo left, links center (Tienda, Portafolio, Nosotros, Contacto),
       green CTA button "Cotizar →" right. Transparent on hero, white glassmorphism when scrolled.

    2. HERO (full viewport height):
       Background: aerial photo of lush Veracruz green fields with golden hour light.
       Dark gradient overlay bottom-up. Subtle hero zoom animation (scale 1.08 → 1.0).
       Left column: small eyebrow "ISLA, VERACRUZ · EMPRESA MEXICANA" with blinking green dot,
       Big serif headline "Soluciones agrícolas para el productor veracruzano." (italic veracruzano in lime green),
       Subtext about agroquímicos, semillas, nutrición vegetal,
       Two buttons: lime green primary "Ver portafolio", white ghost "Hablar con un asesor →".
       Right column: glassmorphism stats card (25 años / 8+ marcas líderes / Isla Ver.).
       Scroll indicator arrow at bottom.

    3. STATS STRIP: White background. 3 stats: +25 Años de Experiencia, 8+ Marcas Líderes, Isla Ver. Zona de Cobertura. Fraunces large numbers in forest green.

    4. PORTFOLIO GRID: 6 product cards in masonry grid with hover effects (zoom + overlay reveal).
       Cards: Semillas de Maíz, Semillas de Hortalizas, Nutrición Vegetal, Protección de Cultivos, Análisis de Suelo, Kit GPS.
       Background photos of crops/agriculture. Badges on top, title + description on hover at bottom.

    5. TIENDA ONLINE: 4 category cards. Protección (shield), Semillas (leaf), Nutrición (flask), Equipo Agrícola (gear).
       White cards, green border on hover, "Ver catálogo →" badge. Section title with italic lime green text.

    6. NOSOTROS TEASER: Two column. Left: text about AgroDemeneghi being part of Veracruz. Right: "Conocer más →" outline button.

    7. BRAND LOGOS: Bayer, Corteva, BASF, Adama, UPL. Muted grey, color on hover. "Trabaja con las mejores marcas" label.

    8. CTA SECTION: Full-width corn field photo background, dark overlay, white heading "Habla hoy con un agrónomo."
       Green WhatsApp button + outline button. Dramatic, impactful.

    9. CONTACT: Two columns. Left: address (Carretera Cd. Alemán-Sayula Km 70.8, Isla, Veracruz),
       WhatsApp, Facebook, Instagram. Right: white card with quote request form.

    10. FOOTER: Logo, tagline "De Isla, Veracruz para el campo mexicano", description, social icons.
        3 link columns: Servicios, Empresa, Contacto. Copyright.

    INTERACTIONS: Custom cursor (dot + ring), scroll reveal animations (.rv → .in), floating WhatsApp button.
    All text in Spanish. Premium, award-worthy design.`,
    "landing"
  );

  // ─── 2. TIENDA STORE PAGE ─────────────────────────────────────────────────
  results.tienda = await generateScreen(projectId,
    `Modern agricultural product store/catalog page for AgroDemeneghi.
    Color palette: forest green #2d6e1e, lime green #7fc01e, off-white #f7f9f5.

    HEADER: Same sticky nav as main site.

    CATEGORY FILTERS: Horizontal tabs for All/Fungicidas/Herbicidas/Insecticidas/Nutricion/Equipo. Active tab in lime green.

    SEARCH BAR: Full-width search with green icon.

    PRODUCT GRID: 4-column grid of product cards. Each card:
    - White background, soft shadow, rounded corners 16px
    - 200px image area (white bg, centered product photo)
    - Product name (Fraunces serif, 1rem)
    - Category badge (colored pill)
    - Price in green (format: $XXX.XX)
    - "Cotizar" button in green that links to WhatsApp
    - Hover: slight lift + shadow, green border

    PAGINATION: Bottom pagination controls.

    All text in Spanish. Clean, professional e-commerce look.`,
    "tienda_page"
  );

  // ─── 3. NOSOTROS PAGE ─────────────────────────────────────────────────────
  results.nosotros = await generateScreen(projectId,
    `About us page for AgroDemeneghi agricultural company. Isla Veracruz Mexico.
    Colors: forest green #2d6e1e, lime #7fc01e, orange #d44a0f, off-white #f7f9f5.

    HERO: Agricultural landscape photo background, "Somos parte del campo veracruzano" headline.

    MISSION: Two columns - text about 25+ years serving Veracruz farmers + agricultural field photo with rounded corners.

    VALUES GRID: 3-4 cards. Confianza, Calidad, Compromiso, Innovación. Icons, titles, descriptions.

    TEAM/HISTORY: Timeline or text section about the company history since founding.

    CERTIFICATIONS: Logos or badges for COFEPRIS, authorized distributors.

    CTA: Contact us section with WhatsApp button.

    All content in Spanish. Warm, trustworthy, community-focused.`,
    "nosotros_page"
  );

  // Save project info
  fs.writeFileSync("stitch_project.json", JSON.stringify({
    projectId,
    screens: Object.entries(results).map(([name, r]) => ({
      name,
      screenId: r?.screenId,
      htmlUrl: r?.htmlUrl,
      screenshotUrl: r?.screenshotUrl
    }))
  }, null, 2));

  console.log("\n=== GENERACION COMPLETADA ===");
  console.log("Archivos generados:");
  for (const [name, r] of Object.entries(results)) {
    if (r) console.log(`  stitch_${name}.html`);
  }
  console.log("\nAhora puedes revisar los archivos generados.");
}

main().catch(e => {
  console.error("Error fatal:", e.message);
  console.error(e.stack);
});
