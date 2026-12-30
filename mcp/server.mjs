import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { ListToolsRequestSchema, CallToolRequestSchema } from "@modelcontextprotocol/sdk/types.js";
import { execFileSync } from "node:child_process";
import { readdirSync } from "node:fs";

const TOOLS = [
  { name: "fetch_url", description: "Fetch a web page and return its <title> and length (a browser/web tool).",
    inputSchema: { type: "object", properties: { url: { type: "string" } }, required: ["url"] } },
  { name: "git_status", description: "Return `git status --short` for a repo path.",
    inputSchema: { type: "object", properties: { path: { type: "string" } }, required: ["path"] } },
  { name: "list_dir", description: "List files in a directory (filesystem tool).",
    inputSchema: { type: "object", properties: { path: { type: "string" } }, required: ["path"] } },
];
const srv = new Server({ name: "stack-tools", version: "0.1.0" }, { capabilities: { tools: {} } });
srv.setRequestHandler(ListToolsRequestSchema, async () => ({ tools: TOOLS }));
srv.setRequestHandler(CallToolRequestSchema, async (r) => {
  const { name, arguments: a } = r.params;
  try {
    if (name === "fetch_url") {
      const res = await fetch(a.url, { headers: { "User-Agent": "Mozilla/5.0" } });
      const t = await res.text();
      const title = (t.match(/<title[^>]*>([^<]*)<\/title>/i) || [,"(none)"])[1].trim();
      return { content: [{ type: "text", text: `status ${res.status} · title "${title}" · ${t.length} bytes` }] };
    }
    if (name === "git_status") {
      const out = execFileSync("git", ["-C", a.path, "status", "--short"], { encoding: "utf8" }) || "(clean)";
      return { content: [{ type: "text", text: out.trim() || "(clean working tree)" }] };
    }
    if (name === "list_dir") {
      return { content: [{ type: "text", text: readdirSync(a.path).join("  ") }] };
    }
  } catch (e) { return { content: [{ type: "text", text: "error: " + e.message }], isError: true }; }
  return { content: [{ type: "text", text: "unknown tool" }], isError: true };
});
await srv.connect(new StdioServerTransport());
