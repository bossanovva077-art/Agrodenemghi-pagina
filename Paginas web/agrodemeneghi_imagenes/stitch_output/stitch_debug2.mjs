import { stitch, StitchToolClient } from "@google/stitch-sdk";

process.env.STITCH_API_KEY = "AQ.Ab8RN6KOhXRUJhyZd2GEiLQmyn1WeVbg1DldKp-FYpGzF6UQPA";

const client = new StitchToolClient({ apiKey: "AQ.Ab8RN6KOhXRUJhyZd2GEiLQmyn1WeVbg1DldKp-FYpGzF6UQPA" });

async function main() {
  // Create project first
  console.log("Creando proyecto...");
  let projectId;
  try {
    const proj = await stitch.createProject("AgDemo");
    projectId = proj.projectId || proj.id;
    console.log("Project ID:", projectId);
  } catch(e) {
    console.log("Error creando proyecto:", e.message);
    // Try listing existing projects
    const projects = await stitch.projects();
    console.log("Proyectos existentes:", projects.length);
    if (projects.length > 0) {
      projectId = projects[0].projectId || projects[0].id;
      console.log("Usando proyecto existente:", projectId);
    }
  }

  if (!projectId) {
    console.log("No hay project ID, saliendo");
    return;
  }

  // Generate directly and log raw
  console.log("\nLlamando generate_screen_from_text directamente...");
  try {
    const raw = await client.callTool("generate_screen_from_text", {
      projectId,
      prompt: "A simple green button"
    });
    console.log("RAW RESPONSE keys:", Object.keys(raw));
    console.log("RAW RESPONSE:", JSON.stringify(raw, null, 2).slice(0, 2000));
  } catch(e) {
    console.log("Error:", e.message);
    console.log("Full error:", JSON.stringify(e, null, 2));
  }
}

main().catch(console.error);
