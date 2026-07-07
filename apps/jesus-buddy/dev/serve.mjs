// Local dev server: static files + stubbed /api endpoints (shape-identical to the Netlify functions)
import http from "node:http";
import { readFile } from "node:fs/promises";
import { join, extname } from "node:path";

const ROOT = new URL("..", import.meta.url).pathname;
const MIME = { ".html": "text/html", ".json": "application/json", ".js": "text/javascript", ".webmanifest": "application/manifest+json", ".png": "image/png" };

const GUIDANCE = {
  topic: "Anxiety About the Future",
  anchor: { text: "Be anxious for nothing, but in everything by prayer and supplication, with thanksgiving, let your requests be made known to God;", ref: "Philippians 4:6", why: "This verse anchors your situation because it commands prayer as the direct replacement for anxiety." },
  framework: { name: "The Philippians 4 Peace Method", explanation: "Pray first, give thanks in the middle of it, and let God's peace guard your heart and mind." },
  originalLanguage: { word: "μεριμνάω", translit: "merimnaō", language: "Greek", meaning: "to be pulled in different directions — divided care; the command is to stop being divided by worry." },
  supporting: [
    { text: "Casting all your care upon Him, for He cares for you.", ref: "1 Peter 5:7", application: "Hand this specific worry to Him tonight by name." },
    { text: "Trust in the LORD with all your heart, and lean not on your own understanding;", ref: "Proverbs 3:5", application: "Stop rehearsing outcomes you cannot control." }
  ],
  warnings: [
    { pitfall: "Worry disguised as planning", explanation: "Rehearsing fear is not preparation.", ref: "Matthew 6:34" }
  ],
  actions: [
    { step: "Write the worry down and pray it out loud once a day this week.", ref: "Philippians 4:6" },
    { step: "Tell one brother what you're carrying before Sunday.", ref: "Galatians 6:2" }
  ],
  cross: "At the Cross, Christ took your sin in substitution, His blood covered it, and the empty tomb proves the debt is paid — your future is already secured in Him.",
  gospel: "If you have never trusted Him: believe that Christ died for your sins and rose again, and call on Him today.",
  prayer: "Lord, I hand You this worry by name. Guard my heart and mind in Christ Jesus. Amen.",
  heavy: false,
  groupText: "Hey brothers — carrying some anxiety about the future and I'd value prayer this week. Phil 4:6 is where I'm camping."
};

const WEEKLY = {
  text: "And let us not grow weary while doing good, for in due season we shall reap if we do not lose heart.",
  ref: "Galatians 6:9",
  rally: "This week we refuse to quit — the harvest is coming.",
  questions: ["Where are you most tempted to lose heart right now?", "What does 'due season' require of us this week?", "Who can you encourage before Sunday?"],
  crossLine: "The Cross is proof God finishes what He starts — the Resurrection is the due season of all due seasons.",
  setAt: new Date().toISOString()
};

http.createServer(async (req, res) => {
  const url = new URL(req.url, "http://localhost");
  if (url.pathname === "/api/guidance" && req.method === "POST") {
    res.writeHead(200, { "Content-Type": "application/json" });
    return res.end(JSON.stringify(GUIDANCE));
  }
  if (url.pathname === "/api/weekly") {
    res.writeHead(200, { "Content-Type": "application/json" });
    return res.end(JSON.stringify(req.method === "POST" ? { ...WEEKLY, setAt: new Date().toISOString() } : WEEKLY));
  }
  let path = url.pathname === "/" ? "/index.html" : url.pathname;
  try {
    const body = await readFile(join(ROOT, path));
    res.writeHead(200, { "Content-Type": MIME[extname(path)] || "application/octet-stream" });
    res.end(body);
  } catch {
    res.writeHead(404); res.end("not found");
  }
}).listen(8123, () => console.log("serving on http://localhost:8123"));
