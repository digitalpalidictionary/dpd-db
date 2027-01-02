import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';

const LOCAL = 'http://127.0.0.1:8080';
const WEB = 'https://dpdict.net';
let localRunning: boolean;
let probes: ReturnType<typeof vi.fn>;
let getApiBaseUrl: () => Promise<string>;

function setOnline(online: boolean) {
  Object.defineProperty(navigator, 'onLine', { value: online, configurable: true });
}

beforeEach(async () => {
  vi.spyOn(console, 'log').mockImplementation(() => {});
  localRunning = false;
  probes = vi.fn(async (url: string) => {
    if (localRunning && url.startsWith(LOCAL)) return { ok: true, status: 200 };
    throw new TypeError('Failed to fetch');
  });
  vi.stubGlobal('fetch', probes);
  vi.resetModules(); // the answer is remembered in the module
  ({ getApiBaseUrl } = await import('@/utils/api'));
  vi.stubGlobal('window', undefined); // as in the background script
});

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  setOnline(true);
});

describe('getApiBaseUrl', () => {
  it('online, remembers that there is no local server', async () => {
    expect(await getApiBaseUrl()).toBe(WEB);
    const before = probes.mock.calls.length;
    localRunning = true;
    expect(await getApiBaseUrl()).toBe(WEB);
    expect(probes.mock.calls.length).toBe(before);
  });

  it('offline, looks for a local server again', async () => {
    expect(await getApiBaseUrl()).toBe(WEB);
    setOnline(false);
    localRunning = true;
    expect(await getApiBaseUrl()).toBe(LOCAL);
  });

  it('offline, remembers the local server it found', async () => {
    setOnline(false);
    localRunning = true;
    expect(await getApiBaseUrl()).toBe(LOCAL);
    const before = probes.mock.calls.length;
    expect(await getApiBaseUrl()).toBe(LOCAL);
    expect(probes.mock.calls.length).toBe(before);
  });
});
