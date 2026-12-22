// Usage: node check_scene.cjs /path/to/kyst-standalone.html
// Requires Playwright on Node's module search path and a Chromium install.
// npm install --no-save playwright; npx playwright install chromium
// Optional: CHROMIUM_PATH=/path/to/chromium; CHROMIUM_ARGS_JSON='["--single-process"]'
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const { createHash } = require('node:crypto');
const { access } = require('node:fs/promises');
const { resolve } = require('node:path');
const { pathToFileURL } = require('node:url');

async function check() {
  if (!process.argv[2]) throw new Error('Pass the exported, standalone HTML file as the first argument.');
  const path = resolve(process.argv[2]);
  await access(path);
  const url = pathToFileURL(path).href;
  const args = JSON.parse(process.env.CHROMIUM_ARGS_JSON || '[]');
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH || undefined, headless: true, args
  });
  const report = { browser: browser.version() };
  const external = new Set(), faults = [];

  async function openPage(options, setup) {
    const context = await browser.newContext(options);
    await context.setOffline(true);
    context.on('request', req => { if (/^https?:/.test(req.url())) external.add(req.url()); });
    const page = await context.newPage();
    page.on('pageerror', error => faults.push(String(error)));
    if (setup) await page.addInitScript(setup);
    await page.goto(url);
    return page;
  }
  async function checkPoster(page) {
    await page.locator('#poster').waitFor({ state: 'visible' });
    assert.ok(await page.locator('#poster').evaluate(img => img.complete && img.naturalWidth > 0), 'Poster should decode');
    assert.equal(await page.locator('.toolbar').isVisible(), false);
    assert.equal(await page.locator('.finishes').isVisible(), false);
  }
  try {
    const page = await openPage({viewport:{width:1320,height:860}, deviceScaleFactor:1, reducedMotion:'reduce'});
    const canvas = page.locator('#scene');
    await page.waitForSelector('#scene[data-frames]');
    await page.waitForTimeout(350);
    report.steadyFrame = await canvas.evaluate(el => ({...el.dataset}));
    const frames = await canvas.getAttribute('data-frames');
    await page.waitForTimeout(750);
    assert.equal(await canvas.getAttribute('data-frames'), frames);
    report.idleObservationMs = 750;

    const frameHash = async () => {
      await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
      const png = await page.locator('.frame').screenshot();
      return createHash('sha256').update(png).digest('hex');
    };
    const press = name => page.getByRole('button', { name, exact: true }).click();
    const front = await frameHash();
    await press('Side'); const side = await frameHash(); assert.notEqual(side, front);
    await press('Detail'); const detail = await frameHash();
    assert.notEqual(detail, front); assert.notEqual(detail, side);
    await press('Front'); assert.equal(await frameHash(), front);
    await press('Smoked'); assert.notEqual(await frameHash(), front);
    await press('Natural'); assert.equal(await frameHash(), front);
    report.cameraAndFinish = 'distinct view/finish frames and pixel-identical front/natural reset';

    await canvas.focus();
    await page.keyboard.press('ArrowRight');
    assert.equal(await page.locator('[data-view][aria-pressed=true]').count(), 0);
    assert.match(await page.locator('#status').textContent(), /15 degrees/);
    await page.keyboard.press('Home');
    assert.equal(await page.locator('[data-view=front]').getAttribute('aria-pressed'), 'true');
    await page.locator('h1').click();
    assert.equal(await frameHash(),front);
    const box = await canvas.boundingBox();
    await page.mouse.move(box.x + 80, box.y + 100); await page.mouse.down();
    await page.mouse.move(box.x + 95, box.y + 100, {steps:3});
    // A second finger lifting must not terminate an active primary drag.
    await canvas.dispatchEvent('pointerup',{pointerId:99,isPrimary:false,pointerType:'touch'});
    const beforeMove = await frameHash();
    await page.mouse.move(box.x + 160, box.y + 100, {steps:4}); await page.mouse.up();
    assert.notEqual(await frameHash(), beforeMove);
    assert.equal(await page.locator('[data-view][aria-pressed=true]').count(), 0);
    report.input = 'arrow/Home and drag continue to work after a secondary pointer releases';

    await press('Front');
    await page.setViewportSize({width:390,height:844});
    await page.waitForTimeout(100);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    for (const name of ['Front', 'Side', 'Detail', 'Natural', 'Smoked']) {
      const bounds = await page.getByRole('button',{name,exact:true}).boundingBox();
      assert.ok(bounds && bounds.height >= 44 && bounds.width >= 44);
    }
    report.mobile = '390×844, no horizontal overflow, five controls at least 44×44 CSS pixels';

    await page.evaluate(() => {
      window.contextLossProbe = document.querySelector('#scene').getContext('webgl2').getExtension('WEBGL_lose_context');
      if (!window.contextLossProbe) throw new Error('WEBGL_lose_context extension is unavailable');
      window.contextLossProbe.loseContext();
    });
    await checkPoster(page);
    await page.waitForTimeout(250);
    await page.evaluate(() => window.contextLossProbe.restoreContext());
    await canvas.waitFor({state:'visible'});
    await page.locator('.toolbar').waitFor({state:'visible'});
    report.contextRecovery = 'poster on loss, interactive controls on restore';

    const noWebGL = await openPage({}, () => {
      const getContext = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function(type,...rest) {
        if (type === 'webgl2') return null;
        return getContext.call(this,type,...rest);
      };
    });
    await checkPoster(noWebGL);
    const noScript = await openPage({javaScriptEnabled:false});
    await checkPoster(noScript);
    assert.ok(await noScript.getByRole('heading',{name:'Kyst'}).isVisible());
    report.fallback = 'poster and description available without WebGL2 or JavaScript';
    assert.deepEqual([...external],[]);
    assert.deepEqual(faults,[]);
    report.externalHttpRequests = [...external]; report.unhandledPageErrors = faults;
    console.log(JSON.stringify(report,null,2));
  } finally {
    await browser.close();
  }
}

check().catch(error => {console.error(error);process.exitCode=1;});
