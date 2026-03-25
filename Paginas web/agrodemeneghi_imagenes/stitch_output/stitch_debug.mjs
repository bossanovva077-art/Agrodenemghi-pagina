import { StitchToolClient } from "@google/stitch-sdk";

const client = new StitchToolClient({ apiKey: "AQ.Ab8RN6KOhXRUJhyZd2GEiLQmyn1WeVbg1DldKp-FYpGzF6UQPA" });

async function main() {
  // List tools
  const { tools } = await client.listTools();
  console.log("Tools disponibles:");
  for (const t of tools) {
    console.log("  -", t.name, ":", t.description?.slice(0,80));
  }

  // Try creating project
  console.log("\nCreando proyecto...");
  const proj = await client.callTool("create_project", { name: "AgroDemeneghi Test" });
  console.log("Proyecto:", JSON.stringify(proj, null, 2).slice(0, 500));

  const projectId = proj.name?.replace("projects/", "") || proj.projectId || proj.id;
  console.log("Project ID:", projectId);

  // Try generating a simple screen
  console.log("\nGenerando pantalla...");
  const screen = await client.callTool("generate_screen_from_text", {
    projectId,
    prompt: "A simple green agricultural website hero section with title and button"
  });
  console.log("Screen raw:", JSON.stringify(screen, null, 2).slice(0, 1000));
}

main().catch(e => {
  console.error("Error:", e.message);
  console.error(e);
});
