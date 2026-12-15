import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { OBSWebSocketClient } from "../client.js";
import { z } from "zod";

export async function initialize(server: McpServer, client: OBSWebSocketClient): Promise<void> {
  // GetSourceFilterKindList tool
  server.tool(
    "obs-get-filter-kind-list",
    "Gets an array of all available source filter kinds",
    {},
    async () => {
      try {
        const response = await client.sendRequest("GetSourceFilterKindList");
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
              text: `Error getting filter kind list: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // GetSourceFilterList tool
  server.tool(
    "obs-get-source-filter-list",
    "Gets an array of all of a source's filters",
    {
      sourceName: z.string().optional().describe("Name of the source"),
      sourceUuid: z.string().optional().describe("UUID of the source")
    },
    async ({ sourceName, sourceUuid }) => {
      try {
        if (!sourceName && !sourceUuid) throw new Error("Either sourceName or sourceUuid is required");
        const response = await client.sendRequest("GetSourceFilterList", { sourceName, sourceUuid });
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
              text: `Error getting source filter list: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // GetSourceFilterDefaultSettings tool
  server.tool(
    "obs-get-filter-default-settings",
    "Gets the default settings for a filter kind",
    {
      filterKind: z.string().describe("Filter kind to get the default settings for")
    },
    async ({ filterKind }) => {
      try {
        const response = await client.sendRequest("GetSourceFilterDefaultSettings", { filterKind });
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
              text: `Error getting filter default settings: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // CreateSourceFilter tool
  server.tool(
    "obs-create-source-filter",
    "Creates a new filter, adding it to the specified source",
    {
      sourceName: z.string().optional().describe("Name of the source to add the filter to"),
      sourceUuid: z.string().optional().describe("UUID of the source to add the filter to"),
      filterName: z.string().describe("Name of the new filter to be created"),
      filterKind: z.string().describe("The kind of filter to be created (e.g., color_filter, chroma_key_filter, gain_filter, noise_suppress_filter, compressor_filter, crop_filter)"),
      filterSettings: z.record(z.any()).optional().describe("Settings object to initialize the filter with")
    },
    async ({ sourceName, sourceUuid, filterName, filterKind, filterSettings }) => {
      try {
        if (!sourceName && !sourceUuid) throw new Error("Either sourceName or sourceUuid is required");
        const requestParams: Record<string, any> = { sourceName, sourceUuid, filterName, filterKind };
        if (filterSettings !== undefined) {
          requestParams.filterSettings = filterSettings;
        }

        await client.sendRequest("CreateSourceFilter", requestParams);
        return {
          content: [
            {
              type: "text",
              text: `Successfully created filter '${filterName}' of kind '${filterKind}' on source '${sourceName || sourceUuid}'`
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error creating source filter: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // RemoveSourceFilter tool
  server.tool(
    "obs-remove-source-filter",
    "Removes a filter from a source",
    {
      sourceName: z.string().optional().describe("Name of the source the filter is on"),
      sourceUuid: z.string().optional().describe("UUID of the source the filter is on"),
      filterName: z.string().describe("Name of the filter to remove")
    },
    async ({ sourceName, sourceUuid, filterName }) => {
      try {
        if (!sourceName && !sourceUuid) throw new Error("Either sourceName or sourceUuid is required");
        await client.sendRequest("RemoveSourceFilter", { sourceName, sourceUuid, filterName });
        return {
          content: [
            {
              type: "text",
              text: `Successfully removed filter '${filterName}' from source '${sourceName || sourceUuid}'`
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error removing source filter: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // SetSourceFilterName tool
  server.tool(
    "obs-set-source-filter-name",
    "Sets the name of a source filter (rename)",
    {
      sourceName: z.string().optional().describe("Name of the source the filter is on"),
      sourceUuid: z.string().optional().describe("UUID of the source the filter is on"),
      filterName: z.string().describe("Current name of the filter"),
      newFilterName: z.string().describe("New name for the filter")
    },
    async ({ sourceName, sourceUuid, filterName, newFilterName }) => {
      try {
        if (!sourceName && !sourceUuid) throw new Error("Either sourceName or sourceUuid is required");
        await client.sendRequest("SetSourceFilterName", { sourceName, sourceUuid, filterName, newFilterName });
        return {
          content: [
            {
              type: "text",
              text: `Successfully renamed filter '${filterName}' to '${newFilterName}' on source '${sourceName || sourceUuid}'`
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error renaming source filter: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // GetSourceFilter tool
  server.tool(
    "obs-get-source-filter",
    "Gets the info for a specific source filter",
    {
      sourceName: z.string().optional().describe("Name of the source"),
      sourceUuid: z.string().optional().describe("UUID of the source"),
      filterName: z.string().describe("Name of the filter")
    },
    async ({ sourceName, sourceUuid, filterName }) => {
      try {
        if (!sourceName && !sourceUuid) throw new Error("Either sourceName or sourceUuid is required");
        const response = await client.sendRequest("GetSourceFilter", { sourceName, sourceUuid, filterName });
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
              text: `Error getting source filter info: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // SetSourceFilterIndex tool
  server.tool(
    "obs-set-source-filter-index",
    "Sets the index position of a filter on a source",
    {
      sourceName: z.string().optional().describe("Name of the source the filter is on"),
      sourceUuid: z.string().optional().describe("UUID of the source the filter is on"),
      filterName: z.string().describe("Name of the filter"),
      filterIndex: z.number().min(0).describe("New index position of the filter")
    },
    async ({ sourceName, sourceUuid, filterName, filterIndex }) => {
      try {
        if (!sourceName && !sourceUuid) throw new Error("Either sourceName or sourceUuid is required");
        await client.sendRequest("SetSourceFilterIndex", { sourceName, sourceUuid, filterName, filterIndex });
        return {
          content: [
            {
              type: "text",
              text: `Successfully set filter '${filterName}' to index ${filterIndex} on source '${sourceName || sourceUuid}'`
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error setting source filter index: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // SetSourceFilterSettings tool
  server.tool(
    "obs-set-source-filter-settings",
    "Sets the settings of a source filter",
    {
      sourceName: z.string().optional().describe("Name of the source the filter is on"),
      sourceUuid: z.string().optional().describe("UUID of the source the filter is on"),
      filterName: z.string().describe("Name of the filter to set the settings of"),
      filterSettings: z.record(z.any()).describe("Object of settings to apply"),
      overlay: z.boolean().optional().describe("True to apply settings on top of existing ones, False to reset to defaults first")
    },
    async ({ sourceName, sourceUuid, filterName, filterSettings, overlay }) => {
      try {
        if (!sourceName && !sourceUuid) throw new Error("Either sourceName or sourceUuid is required");
        const requestParams: Record<string, any> = { sourceName, sourceUuid, filterName, filterSettings };
        if (overlay !== undefined) {
          requestParams.overlay = overlay;
        }

        await client.sendRequest("SetSourceFilterSettings", requestParams);
        return {
          content: [
            {
              type: "text",
              text: `Successfully updated settings for filter '${filterName}' on source '${sourceName || sourceUuid}'`
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error setting source filter settings: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );

  // SetSourceFilterEnabled tool
  server.tool(
    "obs-set-source-filter-enabled",
    "Sets the enable state of a source filter",
    {
      sourceName: z.string().optional().describe("Name of the source the filter is on"),
      sourceUuid: z.string().optional().describe("UUID of the source the filter is on"),
      filterName: z.string().describe("Name of the filter"),
      filterEnabled: z.boolean().describe("New enable state of the filter")
    },
    async ({ sourceName, sourceUuid, filterName, filterEnabled }) => {
      try {
        if (!sourceName && !sourceUuid) throw new Error("Either sourceName or sourceUuid is required");
        await client.sendRequest("SetSourceFilterEnabled", { sourceName, sourceUuid, filterName, filterEnabled });
        return {
          content: [
            {
              type: "text",
              text: `Successfully ${filterEnabled ? "enabled" : "disabled"} filter '${filterName}' on source '${sourceName || sourceUuid}'`
            }
          ]
        };
      } catch (error) {
        return {
          content: [
            {
              type: "text",
              text: `Error setting source filter enabled state: ${error instanceof Error ? error.message : String(error)}`
            }
          ],
          isError: true
        };
      }
    }
  );
}