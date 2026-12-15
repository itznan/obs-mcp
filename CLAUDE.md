# OBS-MCP Development Guidelines

## Build and Development Commands
- Build: `npm run build` — Compiles TypeScript from `src/` to `build/` and sets executable permissions on `build/index.js`
- Start: `npm run start` — Runs the compiled Node.js MCP server for OBS Studio
- Test: `npm test` — Runs the Vitest suite in `tests/`
- Split Protocol Docs: `npm run split-docs` — Splits `docs/protocol.json` into `docs/protocol_split/*.json` via `scripts/split-docs.mjs`

## Project Structure
- `src/` — TypeScript runtime (`index.ts`, `server.ts`, `client.ts`, `filter.ts`, `safety.ts`, `screenshot-util.ts`, `resources.ts`, `prompts.ts`)
- `src/tools/` — Modular granular OBS WebSocket tool categories (`13` modules) plus consolidated `compound.ts`
- `tests/` — Vitest unit and parity suites (`*.test.ts`)
- `scripts/` — Node.js maintenance scripts (`split-docs.mjs`)
- `docs/` — OBS WebSocket v5 protocol schema (`protocol.json`, `protocol.md`, `protocol_split/`)

## Code Style Guidelines
- **Imports**: Node16 ES modules with `.js` extensions in TypeScript relative import paths
- **Formatting**: 2-space indentation, semicolons
- **Types**: Strict TypeScript typing with interfaces, enums, and Zod input schemas
- **Error Handling**: Wrap with `try`/`catch` blocks using `error instanceof Error ? error.message : String(error)`
- **Logging**: Write non-protocol diagnostics to `stderr` (`console.error`), never `stdout` (MCP stdio transport)
- **Naming Conventions**: `camelCase` for variables/functions, `PascalCase` for classes/interfaces
