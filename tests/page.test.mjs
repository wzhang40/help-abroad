// Checks index.html's safety rules, its data, and that the README and TUTORIAL still match.
// No browser or network needed. Run from the project folder: npm test
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { checkPage } from "./page-check.mjs";

const read = (name) => readFileSync(new URL("../" + name, import.meta.url), "utf8");
const html = read("index.html");
const readme = read("README.md");
const tutorial = read("TUTORIAL.md");
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const embedded = JSON.parse(html.match(/<script type="application\/json" id="data">([\s\S]*?)<\/script>/)[1]);
const data = JSON.parse(read("data/data.json"));
const spot = JSON.parse(read("tests/spot-checks.json"));

test("the page passes every page-check rule, with nothing allowed as an exception", () => {
  const failed = checkPage(html, []).filter((r) => !r.ok);
  assert.deepEqual(failed, []);
});

test("the script asks the browser for nothing and never turns text into HTML", () => {
  const found = script.match(/localStorage|sessionStorage|indexedDB|document\.cookie|clipboard|geolocation|Notification|getUserMedia|innerHTML|outerHTML|insertAdjacentHTML|document\.write|eval\(|new Function|fetch\(|XMLHttpRequest|WebSocket|sendBeacon/g);
  assert.equal(found, null);
});

test("the data inside index.html is exactly data/data.json", () => {
  assert.deepEqual(embedded, data);
});

test("every place has an English and a Chinese name, and every entry belongs to a listed place", () => {
  for (const [code, n] of Object.entries(data.places)) {
    assert.match(code, /^[A-Z]{2}$/);
    assert.ok(n.en && n.zh, code);
  }
  for (const part of ["emergency", "us", "cn"]) {
    for (const code of Object.keys(data[part])) assert.ok(data.places[code], `${part} ${code}`);
  }
});

test("every source link points at the official site it claims", () => {
  const hosts = { emergency: /^https:\/\/www\.gov\.uk\/foreign-travel-advice\/[a-z-]+\/getting-help$/,
    us: /^https:\/\/cadataapi\.state\.gov\/api\/CountryTravelInformation\/[A-Z0-9]{2}$/,
    cn: /^https:\/\/www\.mfa\.gov\.cn\/web\/gjhdq_676201\/gj_676203\// };
  for (const [part, pattern] of Object.entries(hosts)) {
    for (const [code, e] of Object.entries(data[part])) {
      assert.match(e.url, pattern, `${part} ${code}`);
      for (const m of e.missions || []) assert.match(m.url, pattern, `${part} ${code} ${m.title}`);
    }
  }
  assert.match(data.hotlines.cn.url, /^https:\/\/cs\.mfa\.gov\.cn\//);
  assert.match(data.hotlines.us.url, hosts.us);
});

test("the dates the data was copied are real dates, and every entry has its update date", () => {
  for (const k of ["uk", "us", "cn"]) assert.match(data.checked[k], /^20\d\d-\d\d-\d\d$/);
  for (const e of Object.values(data.emergency)) assert.match(e.updated, /^20\d\d-\d\d-\d\d$/);
  for (const e of Object.values(data.us)) assert.match(e.updated, /^[A-Z][a-z]+ \d{1,2}, 20\d\d$/);
});

test("spot checks typed by hand from the official pages match the data", () => {
  // tests/spot-checks.json was typed separately from reading the official pages in a browser.
  for (const s of spot.checks) {
    const entry = s.part === "cn"
      ? data.cn[s.place].missions.find((m) => m.title === s.mission).lines
      : s.part === "us" ? data.us[s.place].posts.flat(2)
      : s.part === "us-dial" ? data.us[s.place].dial
      : data.emergency[s.place].lines;
    assert.ok(entry.some((line) => line.includes(s.text)), `${s.part} ${s.place}: "${s.text}"`);
  }
  assert.ok(data.hotlines.cn.text.includes("+86-10-12308"));
  assert.ok(data.hotlines.us.text.includes("1-888-407-4747") && data.hotlines.us.text.includes("1-202-501-4444"));
});

test("the README states the coverage the data actually has", () => {
  const missions = Object.values(data.cn).reduce((n, e) => n + e.missions.length, 0);
  const withMissions = Object.values(data.cn).filter((e) => e.missions.length).length;
  const counts = {
    places: Object.keys(data.places).length,
    emergency: Object.values(data.emergency).filter((e) => e.lines.length).length,
    dial: Object.values(data.us).filter((e) => e.dial.length).length,
    us: Object.keys(data.us).length,
    missions, withMissions,
  };
  const line = `${counts.places} places; emergency numbers from GOV.UK for ${counts.emergency}, from the State Department for ${counts.dial}; US embassy records for ${counts.us}; ${counts.missions} Chinese embassies, consulates and offices in ${counts.withMissions}`;
  assert.ok(readme.includes(line), `README should say:\n${line}`);
  assert.ok(readme.includes(`emergency numbers ${data.checked.uk}, US ${data.checked.us}, China ${data.checked.cn}`));
});

test("every code excerpt in TUTORIAL.md matches the lines of index.html it names", () => {
  // "..." alone on a line stands for any number of lines; inside a line, for anything on that line.
  const lines = html.split("\n");
  const escape = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const pattern = /\*\*index\.html lines (\d+)-(\d+)[^\n]*\*\*\n\n```\w*\n([\s\S]*?)\n```/g;
  let excerpts = 0;
  for (const [, from, to, code] of tutorial.matchAll(pattern)) {
    excerpts++;
    const actual = lines.slice(from - 1, to).join("\n");
    const expected = new RegExp("^" + code.split("\n").map((line) =>
      line === "..." ? "(?:[^\\n]*\\n)*?[^\\n]*" : line.split("...").map(escape).join("[^\\n]*")).join("\\n") + "$");
    assert.match(actual, expected, `TUTORIAL.md excerpt for lines ${from}-${to}`);
  }
  assert.ok(excerpts >= 4, "TUTORIAL.md should have at least 4 excerpts");
});
