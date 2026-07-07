// Playwright smoke test for jesus-buddy PWA
import { chromium } from "playwright-core";

const BASE = "http://localhost:8123";
const shots = new URL("./shots", import.meta.url).pathname;
import { mkdirSync } from "node:fs";
mkdirSync(shots, { recursive: true });

const fail = (m) => { console.error("FAIL:", m); process.exitCode = 1; };
const ok = (m) => console.log("PASS:", m);

const browser = await chromium.launch({ executablePath: "/opt/pw-browsers/chromium" });
const page = await browser.newPage({ viewport: { width: 420, height: 900 } });
page.on("pageerror", (e) => fail("page error: " + e.message));

await page.goto(BASE, { waitUntil: "networkidle" });
(await page.title()).includes("Jesus Buddy") ? ok("page loads, title correct") : fail("title");

// 1) Bring It flow (stubbed API → renderGuidance path)
await page.fill("#situation", "I'm anxious about a big decision at work");
await page.click("#bringBtn");
await page.waitForSelector("#guidanceOut .card", { timeout: 5000 });
const g = await page.textContent("#guidanceOut");
g.includes("Philippians 4:6") && g.includes("The Cross Speaks to This") && g.includes("merimna")
  ? ok("guidance renders (anchor, cross, greek note)") : fail("guidance content: " + g.slice(0, 200));
await page.waitForSelector("#smsLink");
const sms = await page.getAttribute("#smsLink", "href");
sms.startsWith("sms:?&body=") ? ok("group-text sms link built") : fail("sms link: " + sms);
await page.screenshot({ path: shots + "/1-bring-it.png", fullPage: false });

// 2) Bible reader: Books → Genesis → Chapter 1
await page.click('.tab[data-tab="bible"]');
await page.waitForSelector("#bibleView .cell");
const books = await page.$$eval("#bibleView .cell", (els) => els.length);
books === 66 ? ok("66 books render") : fail("book count " + books);
await page.click('#bibleView .cell:has-text("Genesis")');
await page.waitForSelector(".grid.ch .cell");
await page.click('.grid.ch .cell >> nth=0');
await page.waitForSelector(".bible-verse");
const v1 = await page.textContent(".bible-verse >> nth=0");
v1.includes("In the beginning God created") ? ok("Genesis 1:1 renders") : fail("Gen 1:1: " + v1);
await page.screenshot({ path: shots + "/2-bible.png" });

// chapter nav next
await page.click('button:has-text("Ch 2 →")');
await page.waitForFunction(() => document.querySelector("#bibleCrumb").textContent.includes("Chapter 2"));
ok("chapter next-nav works");

// 3) Weekly tab (stubbed API)
await page.click('.tab[data-tab="weekly"]');
await page.waitForSelector(".weekly-text", { timeout: 5000 });
const w = await page.textContent("#weeklyOut");
w.includes("Galatians 6:9") && w.includes("Talk It Through") ? ok("weekly verse renders") : fail("weekly: " + w.slice(0, 200));
await page.screenshot({ path: shots + "/3-weekly.png" });

// 4) Offline topical fallback: block the API and re-run Bring It
await page.route("**/api/guidance", (r) => r.abort());
await page.click('.tab[data-tab="bring"]');
await page.fill("#situation", "I am afraid and full of fear about my health");
await page.click("#bringBtn");
await page.waitForSelector("#offlineOut .card", { timeout: 5000 });
const off = await page.textContent("#offlineOut");
off.includes("Pointed to the Word") && off.includes("KJV") ? ok("offline topical fallback renders KJV verses") : fail("offline: " + off.slice(0, 200));
await page.screenshot({ path: shots + "/4-offline-fallback.png" });

// 5) Service worker registered
const sw = await page.evaluate(async () => !!(await navigator.serviceWorker.getRegistration()));
sw ? ok("service worker registered") : fail("no service worker");

await browser.close();
console.log(process.exitCode ? "SMOKE: FAILURES" : "SMOKE: ALL PASS");
