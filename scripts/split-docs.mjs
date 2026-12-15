#!/usr/bin/env node

import fs from "node:fs";
import path from "node:path";

const protocolPath = path.resolve("docs/protocol.json");
const outputDir = path.resolve("docs/protocol_split");

fs.mkdirSync(outputDir, { recursive: true });

const protocol = JSON.parse(fs.readFileSync(protocolPath, "utf8"));
const categoryFiles = {
  enums: { enums: protocol.enums },
  events: { events: protocol.events },
};

for (const request of protocol.requests) {
  const category = request.category;
  if (!categoryFiles[category]) {
    categoryFiles[category] = { requests: [] };
  }
  categoryFiles[category].requests.push(request);
}

for (const [category, data] of Object.entries(categoryFiles)) {
  const outPath = path.join(outputDir, `${category.replace(/ /g, "_")}.json`);
  fs.writeFileSync(outPath, JSON.stringify(data, null, 2), "utf8");
  console.log(`Created ${outPath}`);
}

console.log("Protocol split complete!");
