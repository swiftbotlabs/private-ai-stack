import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const t = new StdioClientTransport({ command: "node", args: ["server.mjs"] });
const c = new Client({ name: "agent", version: "0.1.0" }, { capabilities: {} });
await c.connect(t);
const { tools } = await c.listTools();
console.log("MCP tools available to the agent:", tools.map(x => x.name).join(", "));
const call = async (name, args) => {
  const r = await c.callTool({ name, arguments: args });
  console.log(`  → ${name}(${JSON.stringify(args)}): ${r.content[0].text}`);
};
await call("fetch_url", { url: "https://example.com" });            // web / browser tool
await call("git_status", { path: "/data/aistack-demo/repo" });      // git tool
await call("list_dir", { path: "/data/aistack-demo/repo/agent-output" }); // filesystem tool
await c.close();
console.log("MCP demo done — 3 tools called from the client.");
