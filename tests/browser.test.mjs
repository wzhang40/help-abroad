// Checks the page in real browser engines, driven by Playwright.
// Run: npm install && npx playwright install && npm run test:browser
// Choose engines with ENGINES=chromium,firefox,webkit (default: all three).
// If Playwright's own browsers can't be downloaded: CHROMIUM_PATH=$(which google-chrome) ENGINES=chromium
import { describe, test, before, after } from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import { readFileSync } from "node:fs";
import { fileURLToPath, pathToFileURL } from "node:url";
import * as playwright from "playwright";

const PAGE_PATH = fileURLToPath(new URL("../index.html", import.meta.url));
const ENGINES = (process.env.ENGINES || "chromium,firefox,webkit").split(",");
const FILE_URL = pathToFileURL(PAGE_PATH).href;
const DATA = JSON.parse(readFileSync(new URL("../data/data.json", import.meta.url), "utf8"));

// A small local web server that serves only the page, and remembers every request.
const serverRequests = [];
const server = http.createServer((request, response) => {
  serverRequests.push(request.url);
  if (request.url === "/") {
    response.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
    response.end(readFileSync(PAGE_PATH));
  } else {
    response.writeHead(404);
    response.end();
  }
});
let HTTP_URL;
before(async () => {
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  HTTP_URL = `http://127.0.0.1:${server.address().port}/`;
});
after(() => server.close());

// Runs before the page's own script: records policy violations, and can remove what
// iPhone Lockdown Mode turns off.
function initScript({ lockdown }) {
  window.__problems = [];
  document.addEventListener("securitypolicyviolation", (e) => {
    if (!e.blockedURI.endsWith("/favicon.ico")) window.__problems.push(`policy: ${e.violatedDirective} ${e.blockedURI}`);
  });
  if (lockdown) {
    for (const name of ["WebAssembly", "WebGLRenderingContext", "WebGL2RenderingContext", "AudioContext", "webkitAudioContext", "FontFace"]) {
      delete window[name];
    }
  }
}

async function openPage(browser, { url = FILE_URL, width = 390, height = 844, lockdown = false } = {}) {
  const context = await browser.newContext({ viewport: { width, height } });
  const page = await context.newPage();
  await page.addInitScript(initScript, { lockdown });
  const problems = [];
  const requests = [];
  const faviconBlocked = (text) => text.includes("FaviconLoader") && text.includes("/favicon.ico");
  page.on("console", (m) => { if (m.type() === "error" && !faviconBlocked(m.text())) problems.push("console: " + m.text()); });
  page.on("pageerror", (e) => problems.push("error: " + e.message));
  page.on("dialog", (d) => { problems.push("dialog: " + d.message()); d.dismiss(); });
  page.on("request", (r) => requests.push(r.url()));
  await page.goto(url);
  await page.waitForFunction(() => document.getElementById("here").options.length > 1);
  return { page, context, problems, requests };
}

async function choose(page, home, here) {
  await page.selectOption("#home", home);
  await page.selectOption("#here", here);
  return page.locator("#result").innerText();
}

async function finish({ page, context, problems }) {
  problems.push(...(await page.evaluate(() => window.__problems)));
  await context.close();
  assert.deepEqual(problems, []);
}

for (const engine of ENGINES) {
  describe(engine, () => {
    let browser;
    before(async () => {
      const options = engine === "chromium" && process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {};
      browser = await playwright[engine].launch(options);
    });
    after(() => browser?.close());

    test("lists every place, and starts on a Chinese citizen in New Zealand", async () => {
      const t = await openPage(browser);
      const options = await t.page.$$eval("#here option", (os) => os.map((o) => o.value));
      assert.equal(options[0], "");
      assert.equal(options.length - 1, Object.keys(DATA.places).length);
      assert.equal(await t.page.inputValue("#home"), "cn");
      assert.equal(await t.page.inputValue("#here"), "NZ");
      const text = await t.page.locator("#result").innerText();
      for (const want of ["Emergency numbers in New Zealand", "Telephone: 111", "驻新西兰大使馆", "驻奥克兰总领事馆", "+86-10-12308"]) {
        assert.ok(text.includes(want), want);
      }
      await t.page.selectOption("#here", "");
      assert.equal(await t.page.locator("#result").innerText(), "");
      await finish(t);
    });

    test("US citizen in France: emergency numbers, both sources, the embassy and the 24-hour line", async () => {
      const t = await openPage(browser);
      const text = await choose(t.page, "us", "FR");
      for (const want of ["Police: 17", "Dial 15 to connect to emergency medical services", "U.S. Embassy Paris",
        "2 Avenue Gabriel", "1-888-407-4747", "Source: UK FCDO travel advice", DATA.checked.uk]) {
        assert.ok(text.includes(want), want);
      }
      const links = await t.page.$$eval("#result a", (as) => as.map((a) => [a.href, a.rel]));
      assert.ok(links.length >= 3);
      for (const [href, rel] of links) {
        assert.match(href, /^https:\/\//);
        assert.equal(rel, "noopener noreferrer");
      }
      assert.ok(links.some(([h]) => h === "https://www.gov.uk/foreign-travel-advice/france/getting-help"));
      await finish(t);
    });

    test("Chinese citizen in France: the embassy, its consulates and the 12308 hotline", async () => {
      const t = await openPage(browser);
      const text = await choose(t.page, "cn", "FR");
      for (const want of ["驻法兰西共和国大使馆", "领保求助电话：153758840", "驻里昂总领事馆（法国）", "+86-10-12308", "Police: 17"]) {
        assert.ok(text.includes(want), want);
      }
      const missions = DATA.cn.FR.missions.length;
      assert.equal(await t.page.locator("#result h3").count(), missions + 2);  // + the US sentences + the hotline
      await finish(t);
    });

    test("every combination of citizenship and place shows something, without errors", async () => {
      const t = await openPage(browser);
      for (const home of ["us", "cn", ""]) {
        await t.page.selectOption("#home", home);
        for (const code of Object.keys(DATA.places)) {
          await t.page.selectOption("#here", code);
          const text = await t.page.locator("#result").innerText();
          assert.ok(text.includes(DATA.places[code].en), `${home} ${code}`);
        }
      }
      await finish(t);
    });

    test("a website published as http is shown as text, not as a link", async () => {
      const t = await openPage(browser);
      const text = await choose(t.page, "us", "VN");
      assert.ok(text.includes("http://vn.usembassy.gov/"));
      const hrefs = await t.page.$$eval("#result a", (as) => as.map((a) => a.href));
      assert.ok(hrefs.length > 0 && hrefs.every((h) => h.startsWith("https://")), hrefs.join(" "));
      await finish(t);
    });

    test("places with no entry say so, and your own country says so", async () => {
      const t = await openPage(browser);
      assert.ok((await choose(t.page, "cn", "VA")).includes("lists no Chinese embassy or consulate here"));
      assert.ok((await choose(t.page, "us", "US")).includes("You are in your own country"));
      assert.ok((await choose(t.page, "cn", "CN")).includes("You are in your own country"));
      assert.ok((await choose(t.page, "", "FR")).includes("Choose your citizenship"));
      await finish(t);
    });

    test("loads nothing and sends nothing, from a file or a web server", async () => {
      for (const url of [FILE_URL, HTTP_URL]) {
        serverRequests.length = 0;
        const t = await openPage(browser, { url });
        await choose(t.page, "cn", "US");
        await choose(t.page, "us", "JP");
        const others = t.requests.filter((r) => r !== url && !r.endsWith("/favicon.ico"));
        assert.deepEqual(others, [], url);
        if (url === HTTP_URL) assert.deepEqual(serverRequests.filter((r) => r !== "/favicon.ico"), ["/"]);
        await finish(t);
      }
    });

    test("works with what iPhone Lockdown Mode turns off, and on a wide screen", async () => {
      const t = await openPage(browser, { lockdown: true, width: 1280, height: 800 });
      assert.ok((await choose(t.page, "us", "TH")).includes("Tourist police: 1155"));
      await finish(t);
    });
  });
}
