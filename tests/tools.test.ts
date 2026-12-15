import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import * as tools from '../src/tools/index.js';
import { OBSWebSocketClient, SERVER_VERSION } from '../src/client.js';
import { parseFilterOptions, isCategoryEnabled, normalizeCategory } from '../src/filter.js';

describe('Tools Registration & Dynamic Filtering', () => {
  const client = new OBSWebSocketClient('ws://localhost:4455', null);

  it('registers all default granular tools without errors', async () => {
    const server = new McpServer({ name: 'obs-mcp-test', version: '1.0.0' });
    await expect(tools.initialize(server, client)).resolves.not.toThrow();
  });

  it('registers only filtered categories when specified', async () => {
    const server = new McpServer({ name: 'obs-mcp-test', version: '1.0.0' });
    const options = {
      categories: new Set<'scenes' | 'record'>(['scenes', 'record']),
      mode: 'granular' as const,
    };
    await expect(tools.initialize(server, client, options)).resolves.not.toThrow();
  });

  it('registers compound tools when compound mode is active', async () => {
    const server = new McpServer({ name: 'obs-mcp-test', version: '1.0.0' });
    const options = {
      categories: new Set<'compound'>(['compound']),
      mode: 'compound' as const,
    };
    await expect(tools.initialize(server, client, options)).resolves.not.toThrow();
  });
});

describe('Filter Options Parser', () => {
  const originalEnv = { ...process.env };

  beforeEach(() => {
    delete process.env.OBS_MCP_MODULES;
    delete process.env.OBS_MCP_CATEGORIES;
    delete process.env.OBS_MCP_MODE;
  });

  afterEach(() => {
    process.env = { ...originalEnv };
  });

  it('parses --categories=scenes,inputs,record', () => {
    const options = parseFilterOptions(['--categories=scenes,inputs,record']);
    expect(options.categories).not.toBeNull();
    expect(options.categories?.has('scenes')).toBe(true);
    expect(options.categories?.has('inputs')).toBe(true);
    expect(options.categories?.has('record')).toBe(true);
    expect(options.categories?.has('streaming')).toBe(false);
  });

  it('parses --modules flag with separate arguments', () => {
    const options = parseFilterOptions(['--modules', 'scenes', 'record']);
    expect(options.categories?.has('scenes')).toBe(true);
    expect(options.categories?.has('record')).toBe(true);
  });

  it('parses --compound flag', () => {
    const options = parseFilterOptions(['--compound']);
    expect(options.mode).toBe('compound');
    expect(isCategoryEnabled('compound', options)).toBe(true);
    expect(isCategoryEnabled('scenes', options)).toBe(false);
  });

  it('normalizes aliases correctly', () => {
    expect(normalizeCategory('scene_items')).toBe('scene-items');
    expect(normalizeCategory('sceneitems')).toBe('scene-items');
    expect(normalizeCategory('audio')).toBe('inputs');
    expect(normalizeCategory('stream')).toBe('streaming');
    expect(normalizeCategory('recording')).toBe('record');
  });

  it('reads OBS_MCP_MODULES environment variable', () => {
    process.env.OBS_MCP_MODULES = 'scenes,streaming';
    const options = parseFilterOptions([]);
    expect(options.categories?.has('scenes')).toBe(true);
    expect(options.categories?.has('streaming')).toBe(true);
    expect(options.categories?.has('record')).toBe(false);
  });

  it('reads OBS_MCP_MODE environment variable', () => {
    process.env.OBS_MCP_MODE = 'compound';
    const options = parseFilterOptions([]);
    expect(options.mode).toBe('compound');
    expect(isCategoryEnabled('compound', options)).toBe(true);
  });
});

describe('Protocol & OBS Studio 33 Fixes', () => {
  it('uses canonical GetSourceFilterKindList, GetSourceFilterDefaultSettings, and parameterCategory in compound tools', async () => {
    const server = new McpServer({ name: 'obs-mcp-test', version: '1.0.0' });
    const client = new OBSWebSocketClient('ws://localhost:4455', null);
    const sendSpy = vi.spyOn(client, 'sendRequest').mockResolvedValue({});

    const toolsMap: Record<string, Function> = {};
    vi.spyOn(server, 'tool').mockImplementation((name: string, _desc: any, _schema: any, cb: any) => {
      toolsMap[name] = cb;
      return {} as any;
    });

    await tools.initialize(server, client, { categories: new Set(['compound']), mode: 'compound' });

    await toolsMap['obs_manage_filters']({ action: 'list_kinds' });
    expect(sendSpy).toHaveBeenCalledWith('GetSourceFilterKindList');

    await toolsMap['obs_manage_filters']({ action: 'get_default_settings', filterKind: 'color_filter' });
    expect(sendSpy).toHaveBeenCalledWith('GetSourceFilterDefaultSettings', { filterKind: 'color_filter' });

    await toolsMap['obs_manage_config']({
      action: 'get_profile_parameter',
      parameterCategory: 'Video',
      parameterName: 'BaseCX',
    });
    expect(sendSpy).toHaveBeenCalledWith('GetProfileParameter', {
      parameterCategory: 'Video',
      parameterName: 'BaseCX',
    });

    await toolsMap['obs_manage_general']({ action: 'status' });
    const statusRes = await toolsMap['obs_manage_general']({ action: 'status' });
    expect(JSON.parse(statusRes.content[0].text).serverVersion).toBe(SERVER_VERSION);
  });

  it('supports extended obs_transform_info fields and 16384px video resolution in granular tools', async () => {
    const server = new McpServer({ name: 'obs-mcp-test', version: '1.0.0' });
    const client = new OBSWebSocketClient('ws://localhost:4455', null);
    const sendSpy = vi.spyOn(client, 'sendRequest').mockResolvedValue({});

    const toolsMap: Record<string, Function> = {};
    vi.spyOn(server, 'tool').mockImplementation((name: string, _desc: any, _schema: any, cb: any) => {
      toolsMap[name] = cb;
      return {} as any;
    });

    await tools.initialize(server, client, {
      categories: new Set(['scene-items', 'config']),
      mode: 'granular',
    });

    await toolsMap['obs-set-scene-item-transform']({
      sceneName: 'Main',
      sceneItemId: 1,
      boundsType: 'OBS_BOUNDS_SCALE_INNER',
      boundsWidth: 1920,
      boundsHeight: 1080,
      cropToBounds: true,
      alignment: 5,
    });
    expect(sendSpy).toHaveBeenCalledWith('SetSceneItemTransform', {
      sceneName: 'Main',
      sceneUuid: undefined,
      sceneItemId: 1,
      sceneItemTransform: {
        boundsType: 'OBS_BOUNDS_SCALE_INNER',
        boundsWidth: 1920,
        boundsHeight: 1080,
        cropToBounds: true,
        alignment: 5,
      },
    });

    await toolsMap['obs-set-video-settings']({
      baseWidth: 7680,
      baseHeight: 4320,
    });
    expect(sendSpy).toHaveBeenCalledWith('SetVideoSettings', {
      baseWidth: 7680,
      baseHeight: 4320,
    });
  });
});
