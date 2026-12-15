import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { OBSWebSocketClient, SERVER_VERSION } from "../client.js";
import { z } from "zod";

export async function initialize(server: McpServer, client: OBSWebSocketClient): Promise<void> {
  // Get server status
  server.tool(
    "obs-get-status",
    "Get the current status of the OBS MCP server and OBS connection",
    {},
    async () => {
      const status = client.getConnectionStatus();
      const obsConnected = client.isConnected();

      const statusInfo = {
        server: {
          name: "obs-mcp",
          version: SERVER_VERSION,
          status: "running"
        },
        obs: {
          connected: obsConnected,
          url: status.url,
          hasPassword: status.hasPassword,
          identified: status.identified,
          obsStudioVersion: status.obsStudioVersion,
          obsWebSocketVersion: status.obsWebSocketVersion,
          rpcVersion: status.rpcVersion,
          sessionInvalidated: status.sessionInvalidated,
          sceneCollectionChanging: status.sceneCollectionChanging
        },
        timestamp: new Date().toISOString()
      };

      return {
        content: [
          {
            type: "text",
            text: JSON.stringify(statusInfo, null, 2)
          }
        ]
      };
    }
  );

  // Get OBS version info
  server.tool(
    "obs-get-version",
    "Get OBS Studio version information",
    {},
    async () => {
      if (!client.isConnected()) {
        return {
          content: [
            {
              type: "text",
              text: "Not connected to OBS WebSocket"
            }
          ],
          isError: true
        };
      }

      try {
        const version = await client.sendRequest("GetVersion");
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(version, null, 2)
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Failed to get OBS version: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // Test OBS connection
  server.tool(
    "obs-test-connection",
    "Test the connection to OBS WebSocket",
    {},
    async () => {
      if (!client.isConnected()) {
        return {
          content: [
            {
              type: "text",
              text: "Not connected to OBS WebSocket"
            }
          ],
          isError: true
        };
      }

      try {
        // Try a simple request to test the connection
        await client.sendRequest("GetVersion");
        return {
          content: [
            {
              type: "text",
              text: "Connection test successful - OBS is responding"
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Connection test failed: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // GetStats tool
  server.tool(
    "obs-get-stats",
    "Gets statistics about OBS, obs-websocket, and the current session",
    {},
    async () => {
      try {
        const stats = await client.sendRequest("GetStats");
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(stats, null, 2)
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error getting stats: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // BroadcastCustomEvent tool
  server.tool(
    "obs-broadcast-custom-event",
    "Broadcasts a CustomEvent to all WebSocket clients",
    {
      eventData: z.record(z.any()).describe("Data payload to emit to all receivers")
    },
    async ({ eventData }) => {
      try {
        await client.sendRequest("BroadcastCustomEvent", { eventData });
        return {
          content: [
            {
              type: "text",
              text: "Custom event broadcast successfully"
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error broadcasting custom event: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // CallVendorRequest tool
  server.tool(
    "obs-call-vendor-request",
    "Call a request registered to a vendor",
    {
      vendorName: z.string().describe("Name of the vendor to use"),
      requestType: z.string().describe("The request type to call"),
      requestData: z.record(z.any()).optional().describe("Object containing appropriate request data")
    },
    async ({ vendorName, requestType, requestData }) => {
      try {
        const params: Record<string, any> = {
          vendorName,
          requestType
        };

        if (requestData !== undefined) {
          params.requestData = requestData;
        }

        const response = await client.sendRequest("CallVendorRequest", params);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(response, null, 2)
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error calling vendor request: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // GetHotkeyList tool
  server.tool(
    "obs-get-hotkey-list",
    "Gets an array of all hotkey names in OBS",
    {},
    async () => {
      try {
        const hotkeyList = await client.sendRequest("GetHotkeyList");
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(hotkeyList, null, 2)
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error getting hotkey list: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // TriggerHotkeyByName tool
  server.tool(
    "obs-trigger-hotkey-by-name",
    "Triggers a hotkey using its name",
    {
      hotkeyName: z.string().describe("Name of the hotkey to trigger"),
      contextName: z.string().optional().describe("Name of context of the hotkey to trigger")
    },
    async ({ hotkeyName, contextName }) => {
      try {
        const params: Record<string, any> = { hotkeyName };

        if (contextName !== undefined) {
          params.contextName = contextName;
        }

        await client.sendRequest("TriggerHotkeyByName", params);
        return {
          content: [
            {
              type: "text",
              text: `Successfully triggered hotkey: ${hotkeyName}`
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error triggering hotkey: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // TriggerHotkeyByKeySequence tool
  server.tool(
    "obs-trigger-hotkey-by-key-sequence",
    "Triggers a hotkey using a sequence of keys (see OBS libobs/obs-hotkeys.h for OBS_KEY_* IDs)",
    {
      keyId: z.string().optional().describe("The OBS key ID to use (e.g., 'OBS_KEY_A', 'OBS_KEY_F1')"),
      keyModifiers: z.object({
        shift: z.boolean().optional().describe("Press Shift"),
        control: z.boolean().optional().describe("Press CTRL"),
        alt: z.boolean().optional().describe("Press ALT"),
        command: z.boolean().optional().describe("Press CMD (Mac)")
      }).optional().describe("Object containing key modifiers to apply")
    },
    async ({ keyId, keyModifiers }) => {
      try {
        const params: Record<string, any> = {};

        if (keyId !== undefined) {
          params.keyId = keyId;
        }

        if (keyModifiers !== undefined) {
          params.keyModifiers = keyModifiers;
        }

        await client.sendRequest("TriggerHotkeyByKeySequence", params);
        return {
          content: [
            {
              type: "text",
              text: "Hotkey triggered by key sequence successfully"
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error triggering hotkey by key sequence: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // ExecuteBatch tool
  server.tool(
    "obs-execute-batch",
    "Executes multiple OBS WebSocket requests atomically as a batch (OpCode 8 RequestBatch)",
    {
      requests: z.array(
        z.object({
          requestType: z.string().describe("The OBS WebSocket request type"),
          requestId: z.string().optional().describe("Optional custom request identifier"),
          requestData: z.record(z.any()).optional().describe("Request payload parameters")
        })
      ).describe("Ordered array of requests to execute in this batch"),
      haltOnFailure: z.boolean().optional().describe("Stop executing subsequent requests if one fails (default false)"),
      executionType: z.enum(["SerialRealtime", "SerialFrame", "Parallel"]).optional().describe("Batch execution strategy (default SerialRealtime)"),
      confirm: z.boolean().optional().describe("Confirmation flag if batch contains destructive actions under OBS_PROTECT_DESTRUCTIVE")
    },
    async ({ requests, haltOnFailure, executionType, confirm }) => {
      try {
        const result = await client.sendRequestBatch(requests, {
          haltOnFailure,
          executionType,
          confirm
        });
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(result, null, 2)
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error executing request batch: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // GetRecentEvents tool
  server.tool(
    "obs-get-recent-events",
    "Get recent OBS events captured in the real-time circular ring buffer",
    {
      limit: z.number().optional().describe("Maximum number of recent events to return (default 20, max 100)"),
      eventType: z.string().optional().describe("Filter events by type substring (e.g., 'SceneChanged', 'MuteStateChanged')")
    },
    async ({ limit, eventType }) => {
      try {
        const events = client.getRecentEvents(limit ?? 20, eventType);
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify({
                total: events.length,
                events
              }, null, 2)
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error getting recent events: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // Sleep tool
  server.tool(
    "obs-sleep",
    "Sleeps for a time duration or number of frames (intended for RequestBatch SerialRealtime or SerialFrame modes)",
    {
      sleepMillis: z.number().min(0).max(50000).optional().describe("Number of milliseconds to sleep for (0-50000, SerialRealtime mode)"),
      sleepFrames: z.number().min(0).max(10000).optional().describe("Number of frames to sleep for (0-10000, SerialFrame mode)")
    },
    async ({ sleepMillis, sleepFrames }) => {
      try {
        const params: Record<string, any> = {};

        if (sleepMillis !== undefined) {
          params.sleepMillis = sleepMillis;
        }

        if (sleepFrames !== undefined) {
          params.sleepFrames = sleepFrames;
        }

        await client.sendRequest("Sleep", params);
        return {
          content: [
            {
              type: "text",
              text: "Sleep operation completed successfully"
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error during sleep operation: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );
}
