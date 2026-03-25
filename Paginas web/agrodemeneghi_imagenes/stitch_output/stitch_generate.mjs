/**
 * stitch_generate.mjs
 * Uses Google Stitch SDK to generate UI components for AgroDemeneghi redesign
 */
import { stitch } from "@google/stitch-sdk";
import fs from "fs";
import https from "https";
import path from "path";

// Set API key
process.env.STITCH_API_KEY = "AQ.Ab8RN6KOhXRUJhyZd2GEiLQmyn1WeVbg1DldKp-FYpGzF6UQPA";

async function downloadFile(url, dest) {
  return new Promise((resolve, reject) => {
    const file = fs.createWriteStream(dest);
    https.get(url, (response) => {
      response.pipe(file);
      file.on("finish", () => { file.close(); resolve(); });
    }).on("error", (err) => {
      fs.unlink(dest, () => {});
      reject(err);
    });
  });
}

async function main() {
  console.log("Conectando con Google Stitch...");

  const project = await stitch.createProject("AgroDemeneghi Website Redesign");
  console.log("Proyecto creado:", project.id || project.projectId || JSON.stringify(project));

  const screens = [];

  // ── Pantalla 1: Hero section
  console.log("\n[1/4] Generando hero section...");
  const hero = await project.generate(
    "A stunning hero section for AgroDemeneghi, a Mexican agricultural supplies company from Isla, Veracruz. " +
    "Dark agricultural theme with vibrant lime green (#7fc01e) and deep forest green (#2d6e1e) accents. " +
    "Background: dramatic aerial photo of green Veracruz fields at golden hour. " +
    "Large serif headline: 'Soluciones agrícolas para el productor veracruzano.' " +
    "Subtext about agroquimicos, semillas, nutricion vegetal. " +
    "Two CTA buttons: primary lime green 'Ver portafolio', ghost white 'Hablar con asesor'. " +
    "Glassmorphism stats card on the right showing: 25 años, 8+ marcas líderes, Isla Ver. " +
    "Animated scroll indicator at bottom. Premium, modern design."
  );
  const heroHtml = await hero.getHtml();
  screens.push({ name: "hero", url: heroHtml });
  console.log("Hero URL:", heroHtml);

  // ── Pantalla 2: Product categories / tienda section
  console.log("\n[2/4] Generando sección de categorías...");
  const cats = await project.generate(
    "An agricultural product categories section for an online store. " +
    "4 cards in a grid: Protección de Cultivos (shield icon, herbicides/fungicides/insecticides), " +
    "Semillas (leaf icon, corn/vegetable seeds), Nutrición Vegetal (flask icon, fertilizers), Equipo Agrícola (gear icon, sprayers/GPS). " +
    "Clean white cards with subtle green borders on hover. " +
    "Forest green (#2d6e1e) accent color. Rounded corners, soft shadows. " +
    "Section title: 'Encuentra lo que necesitas' with italic lime green text. " +
    "Modern, professional agricultural e-commerce style."
  );
  const catsHtml = await cats.getHtml();
  screens.push({ name: "categorias", url: catsHtml });
  console.log("Categorias URL:", catsHtml);

  // ── Pantalla 3: CTA / contact section
  console.log("\n[3/4] Generando sección CTA...");
  const cta = await project.generate(
    "A bold call-to-action section for an agricultural company. " +
    "Full-width background with a close-up photo of corn crops at sunset. " +
    "Dark overlay. White heading: 'Habla hoy con un agrónomo.' with italic lime green text. " +
    "Description text about personalized agricultural advice. " +
    "Two buttons: green WhatsApp button and outline 'Llenar formulario' button. " +
    "Left-aligned content, dramatic and impactful. " +
    "Font: Fraunces serif for headlines, Inter for body text."
  );
  const ctaHtml = await cta.getHtml();
  screens.push({ name: "cta", url: ctaHtml });
  console.log("CTA URL:", ctaHtml);

  // ── Pantalla 4: Full landing page concept
  console.log("\n[4/4] Generando diseño completo...");
  const full = await project.generate(
    "A complete modern landing page for AgroDemeneghi, a Mexican agricultural supplies company (agroquímicos) in Isla, Veracruz. " +
    "Style: premium dark-light hybrid, sophisticated agricultural brand. " +
    "Color palette: forest green #2d6e1e, lime green #7fc01e, orange #d44a0f, off-white #f7f9f5. " +
    "Sections: sticky nav with logo + links, full-height hero with field photo background and animated zoom, " +
    "stats strip (25 años, 8+ marcas), product portfolio photo grid with hover effects, " +
    "category cards for tienda online, nosotros teaser, brand logos marquee (Bayer Corteva BASF Adama UPL), " +
    "CTA with crop background, contact form + info, footer. " +
    "Custom cursor, scroll reveal animations, WhatsApp floating button. " +
    "Fonts: Fraunces serif + Inter sans. " +
    "All text in Spanish. Professional, modern, impressive."
  );
  const fullHtml = await full.getHtml();
  screens.push({ name: "full_page", url: fullHtml });
  console.log("Full page URL:", fullHtml);

  // Save results
  const results = { projectId: project.id || project.projectId, screens };
  fs.writeFileSync("stitch_results.json", JSON.stringify(results, null, 2));
  console.log("\nResultados guardados en stitch_results.json");

  // Download HTML files
  console.log("\nDescargando archivos HTML...");
  for (const s of screens) {
    if (s.url && s.url.startsWith("http")) {
      const dest = `stitch_${s.name}.html`;
      try {
        await downloadFile(s.url, dest);
        console.log(`Descargado: ${dest}`);
      } catch (e) {
        console.log(`Error descargando ${s.name}: ${e.message}`);
        // Just save the URL
        fs.writeFileSync(`stitch_${s.name}_url.txt`, s.url);
      }
    } else {
      console.log(`URL para ${s.name}: ${s.url}`);
      fs.writeFileSync(`stitch_${s.name}_url.txt`, s.url || "no url");
    }
  }

  console.log("\nListo!");
}

main().catch(console.error);
