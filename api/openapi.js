export default function handler(_req, res) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Content-Type", "application/json");
  res.status(200).json({
    openapi: "3.1.0",
    info: {
      title: "Kawakib 3D Game Assets Database API",
      version: "2.5.0",
      description: "Public REST API for searching 700 commercial-safe 3D game models, 4,905 modular kit pieces, PBR materials, 33 CC0 game sounds, AI game casts, model lineage/multiverse swaps, and visual similarity.",
    },
    servers: [{ url: "https://game-assets-database.vercel.app" }],
    paths: {
      "/api/search": { get: { summary: "Search 700 3D models by text, tag, style, kind, era, VRAM, and quality score" } },
      "/api/cast": { get: { summary: "Build a VRAM-budgeted 3D game cast from a 1-sentence game prompt" } },
      "/api/lineage": { get: { summary: "Get model origin tree and cross-style/cross-era swap matches" } },
      "/api/pieces": { get: { summary: "Search all 4,905 individual modular kit pieces" } },
      "/api/similar": { get: { summary: "Find visually similar 3D models by palette and silhouette embedding" } },
      "/api/materials": { get: { summary: "Browse tileable CC0 PBR material sets (albedo, normal, roughness)" } },
      "/api/sounds": { get: { summary: "Browse all 33 CC0 game SFX (.wav) with duration & category" } },
    },
  });
}
