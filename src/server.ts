import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { OBSWebSocketClient, SERVER_VERSION } from "./client.js";
import * as tools from "./tools/index.js";
import { ToolFilterOptions } from "./filter.js";
import { registerResources } from "./resources.js";
import { registerPrompts } from "./prompts.js";

// Create the OBS WebSocket client
const obsClient = new OBSWebSocketClient(
  process.env.OBS_WEBSOCKET_URL || "ws://localhost:4455",
  process.env.OBS_WEBSOCKET_PASSWORD || process.env.OBS_WS_PASSWORD || null
);

// Create the MCP server
export const server = new McpServer({
  name: "obs-mcp",
  version: SERVER_VERSION,
});

export let serverConnected = false;
export let obsConnected = false;
let reconnectTimer: NodeJS.Timeout | null = null;
let reconnectAttempts = 0;
let isConnecting = false;
const RECONNECT_INTERVAL = 5000;
const MAX_BACKOFF_INTERVAL = 30000; // Max 30 seconds between attempts

const logger = {
  log: (message: string) => console.error(message),
  error: (message: string) => console.error(message),
  debug: (message: string) => console.error(message),
};

// Function to attempt OBS connection
async function attemptOBSConnection(): Promise<void> {
  if (isConnecting || obsClient.isConnected()) {
    obsConnected = obsClient.isConnected();
    return;
  }
  isConnecting = true;
  try {
    logger.log("Attempting to connect to OBS WebSocket...");

    const connectionPromise = obsClient.connect();
    const timeoutPromise = new Promise((_, reject) => {
      setTimeout(() => reject(new Error("Connection timeout after 10 seconds")), 10000);
    });

    await Promise.race([connectionPromise, timeoutPromise]);
    logger.log("Connected to OBS WebSocket server");
    obsConnected = true;
    reconnectAttempts = 0;

    if (reconnectTimer) {
      clearTimeout(reconnectTimer);
      reconnectTimer = null;
    }
  } catch (obsError) {
    const errorMessage = obsError instanceof Error ? obsError.message : String(obsError);
    logger.error(`Failed to connect to OBS WebSocket: ${errorMessage}`);

    if (reconnectAttempts === 0) {
      logger.error("The server will continue running without OBS connection.");
      logger.error("Make sure OBS Studio is running with WebSocket enabled on port 4455");
      logger.error("You can also set OBS_WEBSOCKET_URL and OBS_WEBSOCKET_PASSWORD environment variables");
      logger.error("The server will attempt to reconnect automatically...");
    }

    obsConnected = false;
    reconnectAttempts++;

    const backoffInterval = Math.min(
      RECONNECT_INTERVAL * Math.pow(1.5, Math.min(reconnectAttempts, 4)),
      MAX_BACKOFF_INTERVAL
    );
    scheduleReconnection(backoffInterval);
  } finally {
    isConnecting = false;
  }
}

// Schedule a single reconnection attempt with backoff
function scheduleReconnection(interval: number = RECONNECT_INTERVAL): void {
  if (reconnectTimer) {
    clearTimeout(reconnectTimer);
  }

  logger.debug(`Will retry connection in ${(interval / 1000).toFixed(1)} seconds...`);

  reconnectTimer = setTimeout(async () => {
    reconnectTimer = null;
    if (!obsConnected) {
      logger.log(`Reconnection attempt ${reconnectAttempts + 1}...`);
      await attemptOBSConnection();
    }
  }, interval);
}

// Set up server startup logic
export async function startServer(filterOptions?: ToolFilterOptions) {
  try {
    // Initialize all tools with the OBS client
    await tools.initialize(server, obsClient, filterOptions);
    logger.log("Initialized MCP tools");

    // Register MCP resources & prompts
    registerResources(server, obsClient);
    logger.log("Registered MCP resources");
    registerPrompts(server);
    logger.log("Registered MCP prompts");

    // Listen for disconnects once (respecting CloseCode 4011 SessionInvalidated)
    obsClient.on("disconnected", (info?: { code?: number; reason?: string; sessionInvalidated?: boolean }) => {
      obsConnected = false;
      if (info?.sessionInvalidated) {
        logger.error("OBS WebSocket session invalidated (close code 4011). Automatic reconnection disabled per protocol.");
        return;
      }
      logger.log("OBS WebSocket disconnected, will attempt to reconnect...");
      scheduleReconnection(RECONNECT_INTERVAL);
    });

    // Connect the MCP server to stdio transport
    const transport = new StdioServerTransport();
    await server.connect(transport);
    logger.log("OBS MCP Server running on stdio");

    serverConnected = true;

    // Try to connect to OBS WebSocket (but don't fail if it's not available)
    await attemptOBSConnection();

    // Set up graceful shutdown
    process.on("SIGINT", handleShutdown);
    process.on("SIGTERM", handleShutdown);

    logger.log("Server startup complete");

    if (obsConnected) {
      logger.log("✅ OBS WebSocket: Connected");
    } else {
      logger.log("❌ OBS WebSocket: Disconnected (will retry automatically)");
    }

  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : String(error);
    logger.error(`Error starting server: ${errorMessage}`);
    if (error instanceof Error && error.stack) {
      logger.error(`Stack trace: ${error.stack}`);
    }
    process.exit(1);
  }
}

// Handle graceful shutdown
async function handleShutdown() {
  logger.log("Shutting down...");

  if (reconnectTimer) {
    clearTimeout(reconnectTimer);
    reconnectTimer = null;
  }

  if (obsConnected) {
    obsClient.disconnect();
  }

  process.exit(0);
}

export { obsClient };