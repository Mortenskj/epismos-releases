#!/usr/bin/env node
// statusMOS browser probe of ONE page: network requests before a consent choice, and content without JavaScript.
//
//   node browser_probe.cjs https://example.com/ [--reject '#selector'] [--accept '#selector']
//                          [--settle 3000] [--block-third-party]
//
// It opens the page as an ordinary visitor in a new, empty profile per step. --reject and --accept click the site's own
// button. --block-third-party records requests to other hosts and stops them before they leave the browser, except one
// that the site's own address redirects to another host: that is recorded but still sent. Scripts that a blocked script
// would have loaded are then not seen.
// Needs an existing Playwright with Chromium (set STATUSMOS_PLAYWRIGHT to the module path if it is not found).
// Without it, or if the page does not load, every control is NOT_RUN. It never answers PASS for something it did not see.
// Observed requests are not a legal conclusion about consent.
//
// Exit: 0 every control passed, 2 a FAIL, 3 something NOT_RUN, 4 REVIEW needed, 1 bad arguments.

// shortcut: a short host list, not a full blocklist. A host that is not here becomes REVIEW, never PASS.
const TRACKERS = ['google-analytics.com', 'analytics.google.com', 'googletagmanager.com', 'doubleclick.net',
  'googleadservices.com', 'googlesyndication.com', 'connect.facebook.net', 'hotjar.com', 'hotjar.io', 'clarity.ms',
  'bat.bing.com', 'snap.licdn.com', 'px.ads.linkedin.com', 'analytics.tiktok.com', 'ads-twitter.com', 'ads.x.com',
  'analytics.twitter.com', 'ct.pinterest.com', 'sc-static.net', 'tr.snapchat.com', 'segment.io', 'segment.com',
  'mixpanel.com', 'amplitude.com', 'fullstory.com', 'mouseflow.com', 'matomo.cloud', 'plausible.io', 'posthog.com',
  'hs-analytics.net', 'hsadspixel.net', 'criteo.com', 'criteo.net', 'taboola.com', 'outbrain.com', 'quantserve.com',
  'scorecardresearch.com', 'siteimproveanalytics.com', 'siteimproveanalytics.io', 'cloudflareinsights.com', 'adform.net'];
// Trackers known by path: on a shared host, or passed through the site's own host.
const TRACKER_PATHS = [/^https?:\/\/(www\.)?facebook\.com\/tr\b/, /\/(g|j|r)\/collect\?(.*&)?tid=/, /\/matomo\.php\b/, /\/gtm\.js\?(.*&)?id=GTM-/];

const under = (host, domain) => host === domain || host.endsWith('.' + domain);
const site = host => host.replace(/^www\./, '');

function parse(argv) {
  const options = {settle: 3000};
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--block-third-party') options.block = true;
    else if (['--accept', '--reject', '--settle'].includes(argv[i])) {
      const name = argv[i].slice(2);
      if (argv[i + 1] === undefined) throw Error(argv[i] + ' needs a value');
      options[name] = argv[++i];
    } else if (!options.url && !argv[i].startsWith('--')) options.url = argv[i];
    else throw Error('unknown argument: ' + argv[i]);
  }
  options.settle = Number(options.settle);
  if (!(options.settle >= 0 && options.settle <= 60000)) throw Error('--settle takes 0 to 60000 milliseconds');
  if (!/^https?:\/\//.test(options.url || '')) throw Error('give one http(s) address; serve a local package first');
  return options;
}

function loaded(response) { // an error page sends few requests, which would look like a good result
  if (!response || !response.ok()) throw Error('the page answered ' + (response ? response.status() : 'nothing'));
}

async function open(browser, options, settings = {}) {
  const context = await browser.newContext(settings);
  const own = new Set([site(new URL(options.url).hostname)]);
  const seen = [], visited = [];
  const foreign = url => { const {hostname} = new URL(url); return ![...own].some(host => under(hostname, host)); };
  context.on('request', request => {
    if (!/^https?:/.test(request.url())) return;
    seen.push(request.url());
    if (request.isNavigationRequest() && !request.frame().parentFrame()) visited.push(request.url());
  });
  if (options.block) await context.route(/^https?:/, route => foreign(route.request().url()) ? route.abort() : route.continue());
  if (options.block) await context.routeWebSocket(/^wss?:/, socket => {
    seen.push(socket.url()); // a routed socket gives no 'websocket' event
    if (foreign(socket.url())) socket.close(); else socket.connectToServer();
  });
  const page = await context.newPage();
  page.on('websocket', socket => seen.push(socket.url()));
  const response = await page.goto(options.url, {waitUntil: 'load', timeout: 30000});
  loaded(response);
  own.add(site(new URL(response.url()).hostname)); // the address may redirect to the site's real host
  const wait = async () => {
    await page.waitForTimeout(options.settle);
    if (foreign(visited.at(-1))) throw Error('the page sent the visitor to another site; probe that address instead');
  };
  const settle = async () => {
    await wait();
    await page.mouse.wheel(0, 1200); // many sites hold trackers back until the first scroll
    await wait();
  };
  const report = from => {
    const result = {trackers: new Set(), third_party_hosts: new Set()};
    for (const url of seen.slice(from)) {
      const {hostname, pathname} = new URL(url);
      if (TRACKERS.some(domain => under(hostname, domain)) || TRACKER_PATHS.some(rule => rule.test(url))) {
        result.trackers.add(hostname + pathname); // no query: it carries visitor identifiers
      } else if (foreign(url)) result.third_party_hosts.add(hostname);
    }
    return {trackers: [...result.trackers].sort(), third_party_hosts: [...result.third_party_hosts].sort()};
  };
  return {context, page, seen, wait, settle, report};
}

const judge = found => found.trackers.length ? 'FAIL' : found.third_party_hosts.length ? 'REVIEW' : 'PASS';

async function beforeConsent(browser, options) {
  const view = await open(browser, options);
  await view.settle();
  const found = view.report(0);
  const cookies = (await view.context.cookies()).map(cookie => cookie.name + ' @ ' + cookie.domain).sort();
  return {status: judge(found), ...found, cookies};
}

async function afterChoice(browser, options, selector, reload) {
  const view = await open(browser, options);
  await view.settle();
  const from = view.seen.length;
  await view.page.locator(selector).first().click({timeout: 5000});
  await view.settle();
  if (reload) { // a rejection must also hold on the next page view
    loaded(await view.page.reload({waitUntil: 'load', timeout: 30000}));
    await view.settle();
  }
  return view.report(from);
}

async function withoutJavascript(browser, options) {
  const read = async settings => {
    const {page, wait} = await open(browser, options, settings);
    await wait();
    return page.evaluate(() => ({
      text: (document.querySelector('main') || document.body).innerText.toLowerCase(),
      h1: [...document.querySelectorAll('h1')].map(node => node.innerText.trim().toLowerCase()).find(Boolean) || '',
    }));
  };
  const words = text => new Set(text.match(/[\p{L}\p{N}]+/gu) || []);
  const rendered = await read({}), served = await read({javaScriptEnabled: false});
  const all = [...words(rendered.text)], kept = words(served.text);
  if (!all.length) return {status: 'NOT_RUN', reason: 'the rendered page has no visible text to compare'};
  const share = all.filter(word => kept.has(word)).length / all.length;
  const sameH1 = rendered.h1 === served.h1;
  return {status: share >= 0.5 && sameH1 ? 'PASS' : 'REVIEW', share_of_words_without_javascript: Number(share.toFixed(2)), h1_same: sameH1};
}

async function main() {
  const options = parse(process.argv.slice(2));
  const steps = [['requests_before_consent', browser => beforeConsent(browser, options)]];
  if (options.reject) steps.push(['requests_after_reject', async browser => {
    const found = await afterChoice(browser, options, options.reject, true);
    return {status: judge(found), ...found};
  }]);
  if (options.accept) steps.push(['requests_after_accept', async browser => // shows what consent switches on; not a pass or fail
    ({status: 'OBSERVED', ...await afterChoice(browser, options, options.accept, false)})]);
  steps.push(['content_without_javascript', browser => withoutJavascript(browser, options)]);

  let browser, missing;
  try {
    let playwright;
    if (process.env.STATUSMOS_PLAYWRIGHT) playwright = require(process.env.STATUSMOS_PLAYWRIGHT);
    else try { playwright = require('playwright'); } catch { playwright = require('playwright-core'); }
    browser = await playwright.chromium.launch();
  } catch (error) { missing = 'no usable browser: ' + String(error.message).split('\n')[0]; }

  const controls = [];
  for (const [control, step] of steps) {
    let result;
    try { result = missing ? {status: 'NOT_RUN', reason: missing} : await step(browser); }
    catch (error) { result = {status: 'NOT_RUN', reason: String(error.message).split('\n')[0]}; }
    controls.push({control, ...result});
  }
  const version = browser && browser.version();
  if (browser) await browser.close();
  const notRun = ['other pages of the site', 'legal assessment of consent'];
  if (!options.reject) notRun.push('requests after reject (give --reject)');
  if (!options.accept) notRun.push('requests after accept (give --accept)');
  console.log(JSON.stringify({url: options.url, time: new Date().toISOString(), browser: version || null,
    third_party_blocked: Boolean(options.block), controls, not_run: notRun}, null, 2));
  const has = status => controls.some(control => control.status === status);
  process.exitCode = has('FAIL') ? 2 : has('NOT_RUN') ? 3 : has('REVIEW') ? 4 : 0;
}

main().catch(error => { console.error(error.message); process.exitCode = 1; });
