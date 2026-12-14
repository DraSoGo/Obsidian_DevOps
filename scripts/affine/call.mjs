// Usage: node call.mjs <tool> <json-args | ->   ("-" reads JSON args from stdin); "--list" lists tools
import { Client } from "/app/node_modules/@modelcontextprotocol/sdk/dist/esm/client/index.js";
import { StdioClientTransport } from "/app/node_modules/@modelcontextprotocol/sdk/dist/esm/client/stdio.js";
import fs from "node:fs";
const [tool, raw = "{}"] = process.argv.slice(2);
const args = tool === "--list" ? {} : JSON.parse(raw === "-" ? fs.readFileSync(0, "utf8") : raw);
const t = new StdioClientTransport({ command: "node", args: ["/app/node_modules/affine-mcp-server/dist/index.js"], env: process.env, stderr: "ignore" });
const c = new Client({ name: "devops-sync", version: "1.0.0" });
await c.connect(t);
if (tool === "--list") {
  const r = await c.listTools();
  console.log(r.tools.map(x => x.name + " :: " + JSON.stringify(x.inputSchema?.properties ?? {})).join("\n"));
} else {
  const r = await c.callTool({ name: tool, arguments: args }, undefined, { timeout: 300000 });
  for (const p of r.content ?? []) if (p.type === "text") console.log(p.text);
  if (r.isError) process.exitCode = 1;
}
await c.close();
