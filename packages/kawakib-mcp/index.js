#!/usr/bin/env bun
/**
 * Zero-Clone Remote MCP Server for Kawakib 3D Game Assets Database (v2.5.0)
 * Talks directly to https://game-assets-database.vercel.app/api/* and downloads
 * only the specific .glb / .wav assets your AI agent requests — no 800 MB clone needed!
 */
import fs from "node:fs";
import path from "node:path";
import readline from "node:readline";

const API_BASE = process.env.KAWAKIB_API_BASE || "https://game-assets-database.vercel.app";

const TOOLS = [
  {
    name: "search_models",
    description: "Search 700 commercial-safe 3D game models (Godot/Three.js/Unity/Unreal/Blender) by keyword, style, kind, era, tag, VRAM budget, or quality score.",
    inputSchema: {
      type: "object",
      properties: {
        q: { type: "string" }, style: { type: "string" }, kind: { type: "string" },
        era: { type: "string" }, tag: { type: "string" }, max_vram: { type: "number" },
        min_score: { type: "number" }, limit: { type: "integer" },
      },
    },
  },
  {
    name: "build_game_cast",
    description: "1-sentence AI Game Cast Builder: turns any game pitch into a style/era/VRAM-budgeted cast with direct GLB download URLs.",
    inputSchema: {
      type: "object",
      properties: { prompt: { type: "string" }, budget: { type: "number" } },
      required: ["prompt"],
    },
  },
  {
    name: "get_model_lineage",
    description: "Get a model's origin tree and swap equivalents across Realistic/Cartoon/Anime styles or Past/Present/Future eras.",
    inputSchema: {
      type: "object",
      properties: { id: { type: "string" }, to_style: { type: "string" }, to_era: { type: "string" } },
      required: ["id"],
    },
  },
  {
    name: "search_kit_pieces",
    description: "Search all 4,905 individual modular kit pieces by keyword, kit name, style, or tag.",
    inputSchema: {
      type: "object",
      properties: { q: { type: "string" }, kit: { type: "string" }, style: { type: "string" }, limit: { type: "integer" } },
    },
  },
  {
    name: "find_similar_visual",
    description: "Find visually similar 3D models by color palette and silhouette embedding.",
    inputSchema: {
      type: "object",
      properties: { id: { type: "string" }, limit: { type: "integer" } },
      required: ["id"],
    },
  },
  {
    name: "list_materials",
    description: "Browse tileable CC0 PBR material sets (albedo, normal, roughness/ORM) with direct download URLs.",
    inputSchema: { type: "object", properties: { q: { type: "string" } } },
  },
  {
    name: "list_sounds",
    description: "Browse all 33 CC0 game SFX (.wav) with duration, category, and direct download URLs.",
    inputSchema: { type: "object", properties: { q: { type: "string" } } },
  },
  {
    name: "download_asset",
    description: "Download a specific Kawakib .glb model (or .wav sound) directly from CDN into a local target folder — zero repo clone needed.",
    inputSchema: {
      type: "object",
      properties: {
        url: { type: "string", description: "Direct glb_url or wav_url returned by search_models / build_game_cast / list_sounds." },
        output_path: { type: "string", description: "Destination local file path." },
      },
      required: ["url", "output_path"],
    },
  },
];

async function getJson(ep, params = {}) {
  const qs = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) {
    if (v !== undefined && v !== null && v !== "") qs.set(k, String(v));
  }
  const url = `${API_BASE}${ep}${qs.toString() ? "?" + qs.toString() : ""}`;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status} from ${url}`);
  return await res.json();
}

async function callTool(name, args = {}) {
  if (name === "search_models") return await getJson("/api/search", args);
  if (name === "build_game_cast") return await getJson("/api/cast", args);
  if (name === "get_model_lineage") return await getJson("/api/lineage", args);
  if (name === "search_kit_pieces") return await getJson("/api/pieces", args);
  if (name === "find_similar_visual") return await getJson("/api/similar", args);
  if (name === "list_materials") return await getJson("/api/materials", args);
  if (name === "list_sounds") return await getJson("/api/sounds", args);
  if (name === "download_asset") {
    const res = await fetch(args.url);
    if (!res.ok) throw new Error(`Download failed (${res.status}): ${args.url}`);
    const buf = Buffer.from(await res.arrayBuffer());
    fs.mkdirSync(path.dirname(path.resolve(args.output_path)), { recursive: true });
    fs.writeFileSync(args.output_path, buf);
    return { ok: true, saved_to: path.resolve(args.output_path), bytes: buf.length };
  }
  throw new Error(`Unknown tool: ${name}`);
}

const rl = readline.createInterface({ input: process.stdin, terminal: false });
const send = (obj) => process.stdout.write(JSON.stringify(obj) + "\n");

rl.on("line", async (line) => {
  if (!line.trim()) return;
  let req;
  try { req = JSON.parse(line); } catch { return; }
  const { id, method, params = {} } = req;
  if (method === "initialize") {
    send({ jsonrpc: "2.0", id, result: { protocolVersion: "2024-11-05", capabilities: { tools: {} }, serverInfo: { name: "kawakib-remote-mcp", version: "2.5.0" } } });
  } else if (method === "tools/list") {
    send({ jsonrpc: "2.0", id, result: { tools: TOOLS } });
  } else if (method === "tools/call") {
    try {
      const data = await callTool(params.name, params.arguments || {});
      send({ jsonrpc: "2.0", id, result: { isError: false, content: [{ type: "text", text: JSON.stringify(data, null, 2) }] } });
    } catch (err) {
      send({ jsonrpc: "2.0", id, result: { isError: true, content: [{ type: "text", text: String(err) }] } });
    }
  } else if (id !== undefined) {
    send({ jsonrpc: "2.0", id, error: { code: -32601, message: `Unknown method: ${method}` } });
  }
});
