import { stitch, StitchToolClient } from "@google/stitch-sdk";
import fs from "fs";

process.env.STITCH_API_KEY = "AQ.Ab8RN6KOhXRUJhyZd2GEiLQmyn1WeVbg1DldKp-FYpGzF6UQPA";

const client = new StitchToolClient({ apiKey: "AQ.Ab8RN6KOhXRUJhyZd2GEiLQmyn1WeVbg1DldKp-FYpGzF6UQPA" });

async function main() {
  console.log("Creando proyecto...");
  const proj = await stitch.createProject("AgDemo2");
  const projectId = proj.projectId || proj.id;
  console.log("Project ID:", projectId);

  // Generate directly and log FULL raw
  console.log("\nGenerando pantalla...");
  const raw = await client.callTool("generate_screen_from_text", {
    projectId,
    prompt: "A stunning hero section for an agricultural company with green colors, a field background, and a CTA button"
  });

  // Save full response to file
  fs.writeFileSync("stitch_raw_response.json", JSON.stringify(raw, null, 2));
  console.log("Respuesta completa guardada en stitch_raw_response.json");

  // Show structure
  console.log("\nEstructura del outputComponents[0]:");
  const comp = raw.outputComponents[0];
  console.log("Keys:", Object.keys(comp));

  if (comp.design) {
    console.log("design keys:", Object.keys(comp.design));
    if (comp.design.screens) {
      console.log("screens:", comp.design.screens.length);
      console.log("screen[0] keys:", Object.keys(comp.design.screens[0]));
    }
  }

  // Check for screens in other locations
  const compStr = JSON.stringify(comp);
  if (compStr.includes('"name"')) {
    const names = compStr.match(/"name":\s*"[^"]+"/g);
    console.log("\nAll 'name' fields:", names?.slice(0,5));
  }
}

main().catch(e => {
  console.error("Error:", e.message);
  fs.writeFileSync("stitch_error.txt", e.message + "\n" + JSON.stringify(e, null, 2));
});
