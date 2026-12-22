// The browser launch shared by every script in this studio, so a check runs wherever a render does.
// Prefer an installed Chrome (GPU, H.264). ANIMOS_BROWSER_CHANNEL=msedge picks Edge instead. Without
// either, fall back to Playwright's own Chromium (`npx playwright-core install chromium`), which may
// render WebGL in software and may lack H.264 encoding; render.mjs and capture.mjs then pick VP9/AV1.
import { chromium } from 'playwright-core';

const gpuArgs = [...(process.platform === 'win32' ? ['--use-angle=d3d11'] : []), '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'];
const executablePath = process.env.ANIMOS_BROWSER_EXECUTABLE;
export async function launchBrowser() {
  if (executablePath) return chromium.launch({ executablePath, args: gpuArgs });
  try {
    return await chromium.launch({ channel: process.env.ANIMOS_BROWSER_CHANNEL ?? 'chrome', args: gpuArgs });
  } catch (channelError) {
    try {
      return await chromium.launch({ args: gpuArgs });
    } catch (chromiumError) {
      throw new Error('No usable browser. Set ANIMOS_BROWSER_EXECUTABLE to a Chromium executable, install Chrome, or run "npx playwright-core install chromium".\n' +
        channelError.message + '\n' + chromiumError.message);
    }
  }
}
