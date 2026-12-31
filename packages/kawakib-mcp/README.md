# `kawakib-mcp` — Zero-Clone Remote MCP Server for 700 3D Game Assets

Connect any AI coding agent (Antigravity, Cursor, Claude Code, Windsurf) to **Kawakib** without cloning the 800 MB repository:

```json
{
  "mcpServers": {
    "kawakib": {
      "command": "bun",
      "args": ["packages/kawakib-mcp/index.js"]
    }
  }
}
```

Streams metadata from `https://game-assets-database.vercel.app/api/*` and downloads only the exact `.glb` models, PBR materials, or `.wav` SFX your agent selects.
