from fastapi import APIRouter
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse


router = APIRouter()

APP_TITLE = "AI Earnings Reader"
APP_DESCRIPTION = (
    "A cleaner way to discover companies, fetch public filings, and read "
    "earnings briefs with a structured narrative instead of raw filing text."
)
FAVICON_SVG = (
    "data:image/svg+xml;utf8,"
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>"
    "<rect width='64' height='64' rx='18' fill='%230e6d62'/>"
    "<text x='50%' y='56%' dominant-baseline='middle' text-anchor='middle' "
    "font-family='Segoe UI, Arial, sans-serif' font-size='28' font-weight='700' "
    "fill='white'>AI</text></svg>"
)
SITE_MANIFEST = {
    "name": APP_TITLE,
    "short_name": "Earnings Reader",
    "description": APP_DESCRIPTION,
    "start_url": "/",
    "display": "standalone",
    "background_color": "#fcfaf6",
    "theme_color": "#0e6d62",
    "icons": [
        {
            "src": FAVICON_SVG,
            "sizes": "64x64",
            "type": "image/svg+xml",
            "purpose": "any",
        }
    ],
}

INTERACTION_BLOCK_LINK_ONLY = """    a, button {
      transition: transform 160ms ease, box-shadow 160ms ease, background 160ms ease, border-color 160ms ease, color 160ms ease;
    }
    a:hover, button:hover {
      transform: translateY(-1px);
    }
    a:focus-visible, button:focus-visible {
      outline: 3px solid rgba(14, 109, 98, 0.18);
      outline-offset: 2px;
    }"""

INTERACTION_BLOCK_LINK_INPUT_ACCENT = """    a, button, input {
      transition: transform 160ms ease, box-shadow 160ms ease, background 160ms ease, border-color 160ms ease, color 160ms ease;
    }
    a:hover, button:hover {
      transform: translateY(-1px);
    }
    a:focus-visible, button:focus-visible, input:focus-visible {
      outline: 3px solid rgba(14, 109, 98, 0.18);
      outline-offset: 2px;
    }"""

INTERACTION_BLOCK_LINK_INPUT_WORKSPACE = """    a, button, input {
      transition: transform 160ms ease, box-shadow 160ms ease, background 160ms ease, border-color 160ms ease, color 160ms ease;
    }
    a:hover, button:hover {
      transform: translateY(-1px);
    }
    a:focus-visible, button:focus-visible, input:focus-visible {
      outline: 3px solid rgba(16, 105, 95, 0.18);
      outline-offset: 2px;
    }"""

FOOTER_CSS_BLUR = """    .product-footer {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      padding: 18px 22px;
      border-radius: 22px;
      border: 1px solid var(--line);
      background: rgba(255, 252, 247, 0.78);
      box-shadow: var(--shadow);
      backdrop-filter: blur(14px);
    }
    .footer-links {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    .footer-link {
      padding: 9px 12px;
      border-radius: 999px;
      text-decoration: none;
      font-size: 13px;
      font-weight: 700;
      color: var(--muted);
      background: var(--accent-soft);
    }"""

FOOTER_CSS_NO_BLUR = """    .product-footer {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      padding: 18px 22px;
      border-radius: 22px;
      border: 1px solid var(--line);
      background: rgba(255, 252, 247, 0.78);
      box-shadow: var(--shadow);
    }
    .footer-links {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    .footer-link {
      padding: 9px 12px;
      border-radius: 999px;
      text-decoration: none;
      font-size: 13px;
      font-weight: 700;
      color: var(--muted);
      background: var(--accent-soft);
    }"""


def _dedupe_block(page: str, block: str) -> str:
    repeated = f"{block}\n{block}"
    while repeated in page:
        page = page.replace(repeated, block)
    return page


def _normalize_page(page: str) -> str:
    blocks = [
        INTERACTION_BLOCK_LINK_ONLY,
        INTERACTION_BLOCK_LINK_INPUT_ACCENT,
        INTERACTION_BLOCK_LINK_INPUT_WORKSPACE,
        FOOTER_CSS_BLUR,
        FOOTER_CSS_NO_BLUR,
    ]
    for block in blocks:
        page = _dedupe_block(page, block)
    return page


LANDING_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AI Earnings Reader</title>
  <meta name="description" content="Discover public companies, fetch filings, and read financial briefs in a cleaner, more intuitive format." />
  <meta name="theme-color" content="#0e6d62" />
  <meta property="og:title" content="AI Earnings Reader" />
  <meta property="og:description" content="Discover public companies, fetch filings, and read financial briefs in a cleaner, more intuitive format." />
  <meta property="og:type" content="website" />
  <meta name="twitter:card" content="summary" />
  <meta name="twitter:title" content="AI Earnings Reader" />
  <meta name="twitter:description" content="Discover public companies, fetch filings, and read financial briefs in a cleaner, more intuitive format." />
  <link rel="icon" href="data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='18' fill='%230e6d62'/><text x='50%' y='56%' dominant-baseline='middle' text-anchor='middle' font-family='Segoe UI, Arial, sans-serif' font-size='28' font-weight='700' fill='white'>AI</text></svg>" />
  <link rel="manifest" href="/site.webmanifest" />
  <style>
    :root {
      --bg: #f6f1e8;
      --panel: rgba(255, 252, 247, 0.92);
      --line: rgba(60, 45, 25, 0.10);
      --text: #1f1711;
      --muted: #6d5c4d;
      --accent: #0d6b60;
      --accent-soft: rgba(13, 107, 96, 0.08);
      --warm: #d9793f;
      --shadow: 0 24px 64px rgba(52, 36, 18, 0.12);
      --radius: 28px;
    }
    * { box-sizing: border-box; }
    a, button {
      transition: transform 160ms ease, box-shadow 160ms ease, background 160ms ease, border-color 160ms ease, color 160ms ease;
    }
    a:hover, button:hover {
      transform: translateY(-1px);
    }
    a:focus-visible, button:focus-visible {
      outline: 3px solid rgba(14, 109, 98, 0.18);
      outline-offset: 2px;
    }
    a, button {
      transition: transform 160ms ease, box-shadow 160ms ease, background 160ms ease, border-color 160ms ease, color 160ms ease;
    }
    a:hover, button:hover {
      transform: translateY(-1px);
    }
    a:focus-visible, button:focus-visible {
      outline: 3px solid rgba(14, 109, 98, 0.18);
      outline-offset: 2px;
    }
    a, button, input {
      transition: transform 160ms ease, box-shadow 160ms ease, background 160ms ease, border-color 160ms ease, color 160ms ease;
    }
    a:hover, button:hover {
      transform: translateY(-1px);
    }
    a:focus-visible, button:focus-visible, input:focus-visible {
      outline: 3px solid rgba(14, 109, 98, 0.18);
      outline-offset: 2px;
    }
    a, button, input {
      transition: transform 160ms ease, box-shadow 160ms ease, background 160ms ease, border-color 160ms ease, color 160ms ease;
    }
    a:hover, button:hover {
      transform: translateY(-1px);
    }
    a:focus-visible, button:focus-visible, input:focus-visible {
      outline: 3px solid rgba(16, 105, 95, 0.18);
      outline-offset: 2px;
    }
    body {
      margin: 0;
      font-family: Georgia, "Times New Roman", serif;
      color: var(--text);
      background:
        radial-gradient(circle at top left, rgba(217, 121, 63, 0.15), transparent 26%),
        radial-gradient(circle at 85% 14%, rgba(13, 107, 96, 0.10), transparent 22%),
        linear-gradient(180deg, #fcfaf6 0%, var(--bg) 100%);
    }
    a { color: inherit; }
    .page {
      max-width: 1220px;
      margin: 0 auto;
      padding: 24px;
      display: grid;
      gap: 24px;
    }
    .nav, .hero, .section {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      backdrop-filter: blur(14px);
    }
    .nav {
      padding: 18px 22px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
    }
    .brand {
      display: flex;
      gap: 14px;
      align-items: center;
      font-weight: 700;
      letter-spacing: -0.02em;
    }
    .brand-mark {
      width: 44px;
      height: 44px;
      border-radius: 14px;
      display: grid;
      place-items: center;
      color: #fff;
      font-family: "Segoe UI", sans-serif;
      background: linear-gradient(135deg, var(--accent) 0%, #083f3a 100%);
    }
    .nav-links, .hero-actions, .catalog-grid, .step-grid, .quick-grid, .chip-row {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
    }
    .nav-link, .button, .chip {
      text-decoration: none;
      border-radius: 999px;
      padding: 11px 16px;
      font-family: "Segoe UI", sans-serif;
      font-size: 14px;
      font-weight: 700;
    }
    .nav-link, .chip {
      color: var(--muted);
      background: var(--accent-soft);
    }
    .button-primary {
      color: #fff;
      background: linear-gradient(135deg, var(--accent) 0%, #083f3a 100%);
    }
    .button-secondary {
      color: #7d3e1c;
      background: rgba(217, 121, 63, 0.12);
    }
    .hero {
      padding: 42px;
      display: grid;
      grid-template-columns: 1.08fr 0.92fr;
      gap: 28px;
      align-items: stretch;
    }
    .hero-copy {
      display: grid;
      gap: 18px;
      align-content: center;
    }
    .eyebrow {
      display: inline-flex;
      width: fit-content;
      padding: 8px 12px;
      border-radius: 999px;
      color: var(--accent);
      background: var(--accent-soft);
      font-family: "Segoe UI", sans-serif;
      font-weight: 700;
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
    }
    h1 {
      margin: 0;
      font-size: clamp(44px, 6vw, 76px);
      line-height: 0.95;
      letter-spacing: -0.06em;
    }
    h2 {
      margin: 0;
      font-size: 30px;
      letter-spacing: -0.04em;
    }
    h3 {
      margin: 0;
      font-size: 19px;
      letter-spacing: -0.02em;
    }
    p {
      margin: 0;
      color: var(--muted);
      line-height: 1.75;
      font-size: 17px;
    }
    .hero-panel, .quick-card, .catalog-card, .step-card {
      border: 1px solid rgba(60, 45, 25, 0.08);
      border-radius: 24px;
      background: rgba(255, 255, 255, 0.70);
    }
    .hero-panel {
      padding: 24px;
      display: grid;
      gap: 18px;
      align-content: start;
    }
    .metric-list {
      display: grid;
      gap: 12px;
    }
    .metric-row {
      padding: 14px 16px;
      border-radius: 18px;
      background: rgba(255, 255, 255, 0.74);
      border: 1px solid rgba(60, 45, 25, 0.08);
    }
    .metric-row strong {
      display: block;
      margin-bottom: 6px;
      font-family: "Segoe UI", sans-serif;
      font-size: 17px;
    }
    .section {
      padding: 26px;
      display: grid;
      gap: 18px;
    }
    .section-head {
      display: flex;
      justify-content: space-between;
      gap: 16px;
      align-items: end;
    }
    .quick-card, .catalog-card, .step-card {
      padding: 22px;
    }
    .quick-grid .quick-card,
    .step-grid .step-card {
      flex: 1 1 240px;
      display: grid;
      gap: 10px;
    }
    .step-no {
      width: 36px;
      height: 36px;
      border-radius: 999px;
      display: grid;
      place-items: center;
      color: var(--accent);
      background: var(--accent-soft);
      font-family: "Segoe UI", sans-serif;
      font-weight: 800;
    }
    .catalog-card {
      flex: 1 1 360px;
      display: grid;
      gap: 14px;
    }
    .badge {
      width: fit-content;
      padding: 7px 12px;
      border-radius: 999px;
      font-family: "Segoe UI", sans-serif;
      font-size: 12px;
      font-weight: 700;
    }
    .badge.live {
      color: var(--accent);
      background: var(--accent-soft);
    }
    .badge.planned {
      color: #8a431f;
      background: rgba(217, 121, 63, 0.12);
    }
    .company-list {
      display: grid;
      gap: 10px;
    }
    .company-item {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      padding: 12px 14px;
      border-radius: 18px;
      background: rgba(255, 255, 255, 0.84);
      border: 1px solid rgba(60, 45, 25, 0.07);
    }
    .company-item strong {
      display: block;
      margin-bottom: 4px;
      font-family: "Segoe UI", sans-serif;
      font-size: 15px;
    }
    .tiny {
      color: var(--muted);
      font-family: "Segoe UI", sans-serif;
      font-size: 13px;
      line-height: 1.6;
    }
    @media (max-width: 920px) {
      .hero {
        grid-template-columns: 1fr;
        padding: 28px;
      }
      .nav, .section-head {
        flex-direction: column;
        align-items: flex-start;
      }
    }
    @media (max-width: 640px) {
      .page { padding: 16px; }
      h1 { font-size: 42px; }
    }
  </style>
</head>
<body>
  <main class="page">
    <nav class="nav">
      <div class="brand">
        <div class="brand-mark">AI</div>
        <div>AI Earnings Reader</div>
      </div>
      <div class="nav-links">
        <a class="nav-link" href="/discover">Discover</a>
        <a class="nav-link" href="/workspace">Workspace</a>
        <a class="nav-link" href="/docs" target="_blank">API Docs</a>
      </div>
    </nav>

    <section class="hero">
      <div class="hero-copy">
        <span class="eyebrow">For Investors and Curious Readers</span>
        <h1>Read earnings with more clarity and far less noise.</h1>
        <p>
          Start from recommended companies, fetch the latest filing, and move straight into a cleaner
          earnings brief built from public SEC data. The homepage stays simple; the deeper workflow lives inside the workspace.
        </p>
        <div class="hero-actions">
          <a class="button button-primary" href="/discover">Discover Companies</a>
          <a class="button button-secondary" href="#catalog">Browse Companies</a>
        </div>
      </div>

      <aside class="hero-panel">
        <h2>Why it feels lighter</h2>
        <div class="chip-row">
          <span class="chip">Public filings</span>
          <span class="chip">Free core metrics</span>
          <span class="chip">Readable briefs</span>
          <span class="chip">China ADR coverage</span>
        </div>
        <div class="metric-list">
          <div class="metric-row">
            <strong>Cleaner starting point</strong>
            <span class="tiny">Users do not need to know tickers before they begin.</span>
          </div>
          <div class="metric-row">
            <strong>Lower-cost architecture</strong>
            <span class="tiny">The product starts from SEC data and rule-based briefs before using expensive model workflows.</span>
          </div>
          <div class="metric-row">
            <strong>Built for a public launch</strong>
            <span class="tiny">The homepage introduces the product, while the workspace can keep growing into a multi-page app.</span>
          </div>
        </div>
      </aside>
    </section>

    <section class="section">
      <div class="section-head">
        <div>
          <h2>How it works</h2>
          <p>Three steps are already live today, with broader company coverage and deeper analysis coming next.</p>
        </div>
      </div>
      <div class="step-grid">
        <div class="step-card">
          <div class="step-no">1</div>
          <h3>Choose a company</h3>
          <p>Start from a curated recommendation or type the ticker you already follow.</p>
        </div>
        <div class="step-card">
          <div class="step-no">2</div>
          <h3>Fetch a filing</h3>
          <p>Select 10-Q, 10-K, 20-F, 6-K, or 8-K and pull the latest public disclosure into the workspace.</p>
        </div>
        <div class="step-card">
          <div class="step-no">3</div>
          <h3>Read the brief</h3>
          <p>The app surfaces core metrics and turns them into a more usable first-pass reading experience.</p>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <div>
          <h2>Quick starting points</h2>
          <p>Begin with familiar names that make earnings reading easier for first-time users.</p>
        </div>
      </div>
      <div class="quick-grid">
        <div class="quick-card">
          <h3>NVIDIA</h3>
          <p>A strong starting point for AI infrastructure, growth, and market attention.</p>
          <a class="button button-primary" href="/company/NVDA">Open NVDA</a>
        </div>
        <div class="quick-card">
          <h3>Apple</h3>
          <p>A clean first example for readers who want a familiar business and easy-to-follow filings.</p>
          <a class="button button-primary" href="/company/AAPL">Open AAPL</a>
        </div>
        <div class="quick-card">
          <h3>Alibaba</h3>
          <p>A practical China-linked name that already works through SEC filings today.</p>
          <a class="button button-primary" href="/company/BABA">Open BABA</a>
        </div>
      </div>
    </section>

    <section id="catalog" class="section">
      <div class="section-head">
        <div>
          <h2>Recommendation Catalog</h2>
          <p>Groups are clearly labeled so users can tell what is already live and what is still on the roadmap.</p>
        </div>
        <a class="button button-secondary" href="/workspace">Go to Workspace</a>
      </div>
      <div id="catalogGrid" class="catalog-grid"></div>
    </section>
  </main>

  <script>
    function companyLink(ticker, availability) {
      if (availability !== "live") return "";
      return `/company/${encodeURIComponent(ticker)}`;
    }

    async function loadCatalog() {
      const grid = document.getElementById("catalogGrid");
      try {
        const response = await fetch("/companies/catalog");
        const groups = await response.json();
        grid.innerHTML = "";
        groups.forEach((group) => {
          const card = document.createElement("article");
          card.className = "catalog-card";
          const badgeClass = group.availability === "live" ? "badge live" : "badge planned";
          const badgeText = group.availability === "live" ? "Live now" : "Planned";
          card.innerHTML = `
            <div class="${badgeClass}">${badgeText}</div>
            <div>
              <h3>${group.title}</h3>
              <p>${group.description}</p>
            </div>
            <div class="company-list">
              ${group.companies.map((company) => `
                <div class="company-item">
                  <div>
                    <strong>${company.name}</strong>
                    <div class="tiny">${company.region} / ${company.market} / ${company.tag}</div>
                  </div>
                  <div>
                    ${group.availability === "live"
                      ? `<a class="button button-secondary" href="${companyLink(company.ticker, group.availability)}">${company.ticker}</a>`
                      : `<span class="chip">${company.ticker}</span>`}
                  </div>
                </div>
              `).join("")}
            </div>
          `;
          grid.appendChild(card);
        });
      } catch (error) {
        grid.innerHTML = '<div class="tiny">The recommendation catalog is unavailable right now. Please try again in a moment.</div>';
      }
    }

    loadCatalog();
  </script>
</body>
</html>
"""


WORKSPACE_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Workspace | AI Earnings Reader</title>
  <meta name="description" content="Fetch the latest filing, save companies to a watchlist, and generate structured earnings briefs from one focused workspace." />
  <meta name="theme-color" content="#10695f" />
  <meta property="og:title" content="Workspace | AI Earnings Reader" />
  <meta property="og:description" content="Fetch filings, save a watchlist, and turn disclosures into readable briefs." />
  <meta property="og:type" content="website" />
  <meta name="twitter:card" content="summary" />
  <meta name="twitter:title" content="Workspace | AI Earnings Reader" />
  <meta name="twitter:description" content="Fetch filings, save a watchlist, and turn disclosures into readable briefs." />
  <link rel="icon" href="data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='18' fill='%230e6d62'/><text x='50%' y='56%' dominant-baseline='middle' text-anchor='middle' font-family='Segoe UI, Arial, sans-serif' font-size='28' font-weight='700' fill='white'>AI</text></svg>" />
  <link rel="manifest" href="/site.webmanifest" />
  <style>
    :root {
      --bg: #f4efe7;
      --panel: rgba(255, 252, 247, 0.95);
      --line: rgba(67, 52, 34, 0.10);
      --text: #1f1711;
      --muted: #6e5b4b;
      --accent: #10695f;
      --accent-soft: rgba(16, 105, 95, 0.08);
      --secondary-soft: rgba(29, 56, 91, 0.08);
      --warm-soft: rgba(225, 124, 70, 0.12);
      --shadow: 0 24px 64px rgba(55, 37, 18, 0.12);
      --radius: 26px;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", sans-serif;
      color: var(--text);
      background:
        radial-gradient(circle at top left, rgba(225, 124, 70, 0.16), transparent 30%),
        radial-gradient(circle at 84% 14%, rgba(16, 105, 95, 0.10), transparent 24%),
        linear-gradient(180deg, #fcfaf6 0%, var(--bg) 100%);
    }
    .page {
      max-width: 1400px;
      margin: 0 auto;
      padding: 24px;
      display: grid;
      gap: 20px;
    }
    .topbar, .hero, .card {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      backdrop-filter: blur(14px);
    }
    .topbar {
      padding: 16px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
      font-weight: 700;
    }
    .brand-mark {
      width: 40px;
      height: 40px;
      border-radius: 12px;
      display: grid;
      place-items: center;
      color: white;
      background: linear-gradient(135deg, var(--accent) 0%, #08463f 100%);
    }
    .nav-links {
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      align-items: center;
    }
    .nav-links a {
      text-decoration: none;
      color: var(--muted);
      font-weight: 700;
    }
    .journey {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }
    .journey-step {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 9px 12px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.72);
      border: 1px solid rgba(71, 54, 34, 0.08);
      color: var(--muted);
      font-size: 13px;
      font-weight: 700;
    }
    .journey-step.active {
      color: var(--accent);
      background: var(--accent-soft);
      border-color: rgba(14, 109, 98, 0.14);
    }
    .journey-no {
      width: 22px;
      height: 22px;
      border-radius: 999px;
      display: grid;
      place-items: center;
      background: rgba(29, 56, 91, 0.08);
      color: #1d385b;
      font-size: 12px;
      font-weight: 800;
    }
    .journey-step.active .journey-no {
      background: white;
      color: var(--accent);
    }
    .next-step {
      padding: 14px 16px;
      border-radius: 18px;
      border: 1px solid rgba(16, 105, 95, 0.12);
      background: var(--accent-soft);
      display: grid;
      gap: 6px;
    }
    .next-step strong {
      font-size: 14px;
      color: var(--accent);
    }
    .hero {
      padding: 28px;
      display: grid;
      gap: 18px;
    }
    h1, h2, h3, h4 {
      margin: 0;
      letter-spacing: -0.03em;
    }
    h1 {
      font-family: Georgia, "Times New Roman", serif;
      font-size: 36px;
    }
    p, .tiny {
      margin: 0;
      color: var(--muted);
      line-height: 1.7;
    }
    .notice {
      padding: 14px 16px;
      border-radius: 16px;
      display: none;
      font-size: 14px;
      line-height: 1.6;
    }
    .notice.error {
      color: #7a2219;
      background: rgba(209, 72, 54, 0.10);
    }
    .notice.message {
      color: var(--accent);
      background: var(--accent-soft);
    }
    .stats {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 14px;
    }
    .stat, .list-item, .recommend-card, .preview-card, .metric-pill {
      border-radius: 18px;
      border: 1px solid rgba(67, 52, 34, 0.08);
      background: rgba(255, 255, 255, 0.76);
    }
    .stat {
      padding: 16px;
    }
    .stat label {
      display: block;
      margin-bottom: 8px;
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .stat strong {
      font-size: 28px;
    }
    .workspace-shell {
      display: grid;
      grid-template-columns: minmax(0, 1.18fr) 340px;
      gap: 20px;
      align-items: start;
    }
    .sidebar, .main-stack {
      display: grid;
      gap: 20px;
    }
    .sidebar {
      position: sticky;
      top: 24px;
    }
    .card {
      padding: 22px;
      display: grid;
      gap: 16px;
      align-content: start;
    }
    .section-head {
      display: grid;
      gap: 8px;
    }
    .tab-row, .button-row, .pill-row, .checkbox-grid, .row, .preview-meta {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }
    .kicker {
      color: var(--accent);
      font-size: 12px;
      font-weight: 800;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }
    .row {
      justify-content: space-between;
      align-items: flex-start;
    }
    .tab, .pill, .button {
      border: 0;
      border-radius: 999px;
      font: inherit;
      font-weight: 700;
    }
    .tab, .pill {
      padding: 8px 12px;
      font-size: 13px;
    }
    .tab {
      cursor: pointer;
      color: var(--accent);
      background: var(--accent-soft);
    }
    .tab.active {
      color: white;
      background: linear-gradient(135deg, var(--accent) 0%, #08463f 100%);
    }
    .pill {
      display: inline-flex;
      align-items: center;
      color: #1d385b;
      background: var(--secondary-soft);
    }
    .recommend-grid {
      display: grid;
      gap: 10px;
    }
    .recommend-card {
      padding: 14px;
      display: grid;
      gap: 10px;
    }
    .recommend-card h4 {
      font-size: 16px;
    }
    .recommend-actions {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }
    .mini-button {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 9px 12px;
      border-radius: 12px;
      text-decoration: none;
      font-size: 13px;
      font-weight: 700;
      border: 1px solid rgba(67, 52, 34, 0.10);
      background: white;
      color: var(--text);
      cursor: pointer;
    }
    .mini-button.primary {
      background: var(--accent-soft);
      color: var(--accent);
      border-color: rgba(16, 105, 95, 0.12);
    }
    .list {
      display: grid;
      gap: 12px;
    }
    .list-item {
      padding: 16px;
      display: grid;
      gap: 10px;
    }
    .list-item strong {
      display: block;
      margin-bottom: 4px;
    }
    .flow-grid {
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: 20px;
    }
    .step-block {
      display: grid;
      gap: 12px;
      padding: 16px;
      border-radius: 20px;
      border: 1px solid rgba(67, 52, 34, 0.08);
      background: rgba(255, 255, 255, 0.72);
    }
    .stack {
      display: grid;
      gap: 14px;
    }
    .input {
      width: 100%;
      border-radius: 16px;
      border: 1px solid rgba(67, 52, 34, 0.12);
      background: rgba(255, 255, 255, 0.92);
      padding: 14px 16px;
      font: inherit;
    }
    .checkbox-pill {
      display: inline-flex;
      gap: 8px;
      align-items: center;
      padding: 10px 14px;
      border-radius: 999px;
      border: 1px solid rgba(67, 52, 34, 0.12);
      background: white;
    }
    .button {
      width: 100%;
      padding: 14px 18px;
      cursor: pointer;
    }
    .button.primary {
      color: white;
      background: linear-gradient(135deg, var(--accent) 0%, #08463f 100%);
    }
    .button.secondary {
      color: #7b3e1c;
      background: var(--warm-soft);
    }
    .button.ghost {
      color: var(--accent);
      background: var(--accent-soft);
    }
    .button:disabled, .mini-button:disabled {
      opacity: 0.6;
      cursor: wait;
    }
    .metric-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    .summary-card {
      display: grid;
      gap: 16px;
      padding: 18px;
      border-radius: 20px;
      border: 1px solid rgba(67, 52, 34, 0.08);
      background: rgba(255, 255, 255, 0.76);
    }
    .summary-top {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      align-items: flex-start;
    }
    .summary-title {
      display: grid;
      gap: 6px;
    }
    .summary-title strong {
      font-size: 24px;
      letter-spacing: -0.04em;
    }
    .summary-copy {
      color: var(--muted);
      line-height: 1.7;
    }
    .summary-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    .ghost-link {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 42px;
      padding: 10px 14px;
      border-radius: 14px;
      border: 1px solid rgba(67, 52, 34, 0.10);
      background: white;
      color: var(--text);
      font-size: 13px;
      font-weight: 700;
      text-decoration: none;
      cursor: pointer;
    }
    .ghost-link.disabled {
      pointer-events: none;
      opacity: 0.55;
    }
    .selection-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px;
    }
    .selection-item {
      padding: 14px;
      border-radius: 18px;
      border: 1px solid rgba(67, 52, 34, 0.08);
      background: rgba(255, 255, 255, 0.82);
      display: grid;
      gap: 6px;
    }
    .selection-item label {
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .selection-item strong {
      font-size: 20px;
      letter-spacing: -0.03em;
    }
    .metric-pill {
      padding: 10px 12px;
      font-size: 13px;
      font-weight: 700;
      color: #27415f;
    }
    .preview-card {
      overflow: hidden;
    }
    .preview-head {
      padding: 18px 20px;
      border-bottom: 1px solid rgba(67, 52, 34, 0.08);
      display: grid;
      gap: 10px;
    }
    .preview-body {
      padding: 20px;
      display: grid;
      gap: 14px;
    }
    .preview-summary {
      font-family: Georgia, "Times New Roman", serif;
      font-size: 22px;
      line-height: 1.55;
      letter-spacing: -0.02em;
      display: -webkit-box;
      -webkit-line-clamp: 4;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
    .preview-grid, .tables-grid {
      display: grid;
      gap: 14px;
    }
    .preview-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .preview-stat, .preview-section {
      padding: 16px;
      border-radius: 18px;
      border: 1px solid rgba(67, 52, 34, 0.08);
      background: rgba(255, 255, 255, 0.82);
    }
    .preview-stat label {
      display: block;
      margin-bottom: 6px;
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .preview-stat strong {
      display: block;
      font-size: 22px;
      margin-bottom: 6px;
    }
    .preview-section h4 {
      margin: 0 0 8px;
      font-size: 15px;
    }
    .preview-section ul {
      margin: 0;
      padding-left: 18px;
      line-height: 1.7;
      color: #35281c;
      font-size: 14px;
    }
    .preview-empty, .empty-state {
      padding: 16px;
      border-radius: 18px;
      border: 1px dashed rgba(67, 52, 34, 0.12);
      background: rgba(255, 255, 255, 0.56);
      color: var(--muted);
      line-height: 1.7;
    }
    .state-card {
      padding: 16px;
      border-radius: 18px;
      border: 1px solid rgba(67, 52, 34, 0.10);
      background: rgba(255, 255, 255, 0.76);
      color: var(--muted);
      line-height: 1.7;
    }
    .state-card.loading {
      border-color: rgba(29, 56, 91, 0.10);
      background: rgba(29, 56, 91, 0.05);
      color: #1d385b;
    }
    .state-card.error {
      border-color: rgba(209, 72, 54, 0.12);
      background: rgba(209, 72, 54, 0.08);
      color: #7a2219;
    }
    .tables-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .library-tabs {
      display: inline-flex;
      gap: 8px;
      padding: 6px;
      border-radius: 999px;
      background: rgba(16, 105, 95, 0.06);
      width: fit-content;
    }
    .library-tab {
      border: 0;
      border-radius: 999px;
      padding: 10px 14px;
      background: transparent;
      color: var(--muted);
      font: inherit;
      font-weight: 700;
      cursor: pointer;
    }
    .library-tab.active {
      background: white;
      color: var(--text);
      box-shadow: 0 10px 28px rgba(55, 37, 18, 0.10);
    }
    .library-pane {
      display: none;
    }
    .library-pane.active {
      display: grid;
    }
    .product-footer {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      padding: 18px 22px;
      border-radius: 22px;
      border: 1px solid var(--line);
      background: rgba(255, 252, 247, 0.78);
      box-shadow: var(--shadow);
      backdrop-filter: blur(14px);
    }
    .footer-links {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    .footer-link {
      padding: 9px 12px;
      border-radius: 999px;
      text-decoration: none;
      font-size: 13px;
      font-weight: 700;
      color: var(--muted);
      background: var(--accent-soft);
    }
    @media (max-width: 1180px) {
      .workspace-shell, .flow-grid {
        grid-template-columns: 1fr;
      }
      .sidebar {
        position: static;
      }
    }
    @media (max-width: 760px) {
      .page { padding: 16px; }
      .stats, .preview-grid, .selection-grid { grid-template-columns: 1fr; }
      .topbar { flex-direction: column; align-items: flex-start; }
    }
  </style>
</head>
<body>
  <main class="page">
    <nav class="topbar">
      <div class="brand">
        <div class="brand-mark">AI</div>
        <div>AI Earnings Reader</div>
      </div>
      <div class="nav-links">
        <a href="/">Home</a>
        <a href="/discover">Discover</a>
        <a href="/docs" target="_blank">API Docs</a>
      </div>
    </nav>

    <div class="journey">
      <div class="journey-step"><span class="journey-no">1</span>Discover</div>
      <div class="journey-step"><span class="journey-no">2</span>Choose company</div>
      <div class="journey-step active"><span class="journey-no">3</span>Fetch filing</div>
      <div class="journey-step"><span class="journey-no">4</span>Read brief</div>
    </div>

    <div class="next-step">
      <strong>Next step</strong>
      <div class="tiny">Use Discover or the watchlist to load a ticker, fetch a filing, then open the brief preview or reader.</div>
    </div>

    <section class="hero">
      <div class="section-head">
        <h1>Workspace</h1>
        <p>Use the workspace for filing operations only. Discovery stays in the sidebar, and the brief stays in a focused preview panel.</p>
      </div>
      <div id="messageBox" class="notice message"></div>
      <div id="errorBox" class="notice error"></div>
      <div class="stats">
        <div class="stat">
          <label>Tracked companies</label>
          <strong id="companyCount">0</strong>
        </div>
        <div class="stat">
          <label>Imported filings</label>
          <strong id="filingCount">0</strong>
        </div>
        <div class="stat">
          <label>Saved briefs</label>
          <strong id="reportCount">0</strong>
        </div>
      </div>
    </section>

    <section class="workspace-shell">
      <div class="main-stack">
        <article class="card">
          <div class="section-head">
            <h2>Current Workflow</h2>
            <p class="tiny">Keep one company and one next action in focus. The workspace should feel calm even when the data gets deep.</p>
          </div>
          <div class="summary-card">
            <div class="summary-top">
              <div class="summary-title">
                <div class="kicker">Selection</div>
                <strong id="selectedTickerLabel">No ticker selected</strong>
              </div>
              <span id="selectedTickerPill" class="pill">Awaiting input</span>
            </div>
            <div id="actionSummaryText" class="summary-copy">Choose a company from the right side or type one below. Then fetch a filing, preview the brief, and open the full reader only when you want the long read.</div>
            <div class="selection-grid">
              <div class="selection-item">
                <label>Selected forms</label>
                <strong id="selectedFormsText">10-Q, 10-K, 20-F, 6-K</strong>
              </div>
              <div class="selection-item">
                <label>Primary next step</label>
                <strong id="nextActionLabel">Fetch a filing</strong>
              </div>
            </div>
            <div class="summary-actions">
              <a id="openCompanyLink" class="ghost-link disabled" href="#" aria-disabled="true">Open company page</a>
              <a id="openWorkspaceReaderLink" class="ghost-link disabled" href="#" aria-disabled="true">Open latest reader</a>
            </div>
          </div>
        </article>

        <div class="flow-grid">
          <article class="card">
            <div class="section-head">
              <h2>Filing Workflow</h2>
              <p class="tiny">One job per step. Pick the company first, fetch the filing second, and only save to the watchlist if you want it later.</p>
            </div>
            <div class="stack">
              <section class="step-block">
                <div class="section-head">
                  <div class="kicker">Step 1</div>
                  <h3>Select a company</h3>
                </div>
                <input id="tickerInput" class="input" placeholder="Enter a ticker such as NVDA, BABA, BIDU, or PDD" />
                <div id="selectionHint" class="tiny">No ticker selected yet. Use Discover on the left or type one directly.</div>
              </section>

              <section class="step-block">
                <div class="section-head">
                  <div class="kicker">Step 2</div>
                  <h3>Fetch a filing</h3>
                </div>
                <div class="checkbox-grid">
                  <label class="checkbox-pill"><input type="checkbox" value="10-Q" checked /> 10-Q</label>
                  <label class="checkbox-pill"><input type="checkbox" value="10-K" checked /> 10-K</label>
                  <label class="checkbox-pill"><input type="checkbox" value="20-F" checked /> 20-F</label>
                  <label class="checkbox-pill"><input type="checkbox" value="6-K" checked /> 6-K</label>
                  <label class="checkbox-pill"><input type="checkbox" value="8-K" /> 8-K</label>
                </div>
                <button id="fetchBtn" class="button primary">Fetch latest filing</button>
                <button id="refreshBtn" class="button secondary">Sync workspace</button>
              </section>

              <section class="step-block">
                <div class="section-head">
                  <div class="kicker">Step 3</div>
                  <h3>Save to watchlist</h3>
                </div>
                <input id="newTickerInput" class="input" placeholder="Save a ticker for faster access later" />
                <button id="addTickerBtn" class="button ghost">Add company</button>
              </section>
            </div>
          </article>

          <article class="card preview-card">
            <div class="preview-head">
              <div class="section-head">
                <h2>Brief Preview</h2>
                <p class="tiny">A compact reading layer. The full brief still lives in Reader View.</p>
              </div>
              <div id="previewTitle"><strong>No brief selected yet</strong></div>
              <div id="previewMeta" class="preview-meta"></div>
              <div id="previewSummary" class="preview-summary">Generate or open a brief to see the cleaner reading experience.</div>
              <div id="previewActions" class="button-row"></div>
            </div>
            <div class="preview-body">
              <div id="previewCards" class="preview-grid"></div>
              <div id="previewSections" class="preview-grid">
                <div class="preview-empty">The preview stays intentionally compact. Use the filing list below to generate or reopen a brief.</div>
              </div>
            </div>
          </article>
        </div>

        <article class="card">
          <div class="section-head">
            <h2>Matched metrics</h2>
            <p class="tiny">These appear after a filing is matched with free companyfacts data.</p>
          </div>
          <div id="metricPills" class="metric-pills"></div>
        </article>

        <article class="card">
          <div class="row">
            <div class="section-head">
              <h2>Library</h2>
              <p class="tiny">Imported filings and saved briefs live in one place, so the workspace stays calmer.</p>
            </div>
            <div class="library-tabs" id="libraryTabs">
              <button type="button" class="library-tab active" data-pane="filings">Imported filings</button>
              <button type="button" class="library-tab" data-pane="reports">Saved briefs</button>
            </div>
          </div>
          <div class="tables-grid">
            <div id="filingPane" class="library-pane active">
              <div id="filingList" class="list"></div>
            </div>
            <div id="reportPane" class="library-pane">
              <div id="reportList" class="list"></div>
            </div>
          </div>
        </article>
      </div>

      <aside class="sidebar">
        <article class="card">
          <div class="section-head">
            <h2>Discover</h2>
            <p class="tiny">Pick a company without sending a request yet. This area only prepares the workflow.</p>
          </div>
          <div id="catalogTabs" class="tab-row"></div>
          <div id="recommendGrid" class="recommend-grid"></div>
        </article>

        <article class="card">
          <div class="section-head">
            <h2>Watchlist</h2>
            <p class="tiny">Tracked companies stay here for quick reuse.</p>
          </div>
          <div id="companyList" class="list"></div>
        </article>
      </aside>
    </section>

    <footer class="product-footer">
      <div class="tiny">Use the workflow to fetch a filing, preview the brief, then move into the full reader only when you want the complete narrative.</div>
      <div class="footer-links">
        <a class="footer-link" href="/discover">Discover</a>
        <a class="footer-link" href="/docs" target="_blank">API Docs</a>
        <a class="footer-link" href="/health">Health</a>
      </div>
    </footer>
  </main>

  <script>
    let activeReport = null;
    let catalogGroups = [];
    let activeCatalogSlug = "";
    let activeLibraryPane = "filings";

    const tickerInputEl = document.getElementById("tickerInput");
    const newTickerEl = document.getElementById("newTickerInput");
    const companyListEl = document.getElementById("companyList");
    const filingListEl = document.getElementById("filingList");
    const reportListEl = document.getElementById("reportList");
    const metricPillsEl = document.getElementById("metricPills");
    const recommendGridEl = document.getElementById("recommendGrid");
    const catalogTabsEl = document.getElementById("catalogTabs");
    const messageBoxEl = document.getElementById("messageBox");
    const errorBoxEl = document.getElementById("errorBox");
    const selectionHintEl = document.getElementById("selectionHint");
    const selectedTickerLabelEl = document.getElementById("selectedTickerLabel");
    const selectedTickerPillEl = document.getElementById("selectedTickerPill");
    const selectedFormsTextEl = document.getElementById("selectedFormsText");
    const nextActionLabelEl = document.getElementById("nextActionLabel");
    const actionSummaryTextEl = document.getElementById("actionSummaryText");
    const openCompanyLinkEl = document.getElementById("openCompanyLink");
    const openWorkspaceReaderLinkEl = document.getElementById("openWorkspaceReaderLink");

    function showBox(el, text) {
      el.textContent = text;
      el.style.display = text ? "block" : "none";
    }

    function renderWorkspaceState(el, text, tone = "default") {
      if (tone === "default") {
        el.innerHTML = `<div class="empty-state">${text}</div>`;
        return;
      }
      el.innerHTML = `<div class="state-card ${tone}">${text}</div>`;
    }

    function setMessage(text) {
      showBox(messageBoxEl, text);
      showBox(errorBoxEl, "");
    }

    function setError(text) {
      showBox(errorBoxEl, text);
    }

    function updateSelectionHint() {
      const ticker = tickerInputEl.value.trim().toUpperCase();
      selectionHintEl.textContent = ticker
        ? `Selected ticker: ${ticker}. Choose filing types below, then fetch the latest filing.`
        : "No ticker selected yet. Use Discover on the left or type one directly.";
      updateWorkflowSummary();
    }

    function setLinkState(el, href, enabled) {
      if (!enabled) {
        el.href = "#";
        el.classList.add("disabled");
        el.setAttribute("aria-disabled", "true");
        return;
      }
      el.href = href;
      el.classList.remove("disabled");
      el.setAttribute("aria-disabled", "false");
    }

    function updateWorkflowSummary() {
      const ticker = tickerInputEl.value.trim().toUpperCase();
      const selectedForms = Array.from(document.querySelectorAll('input[type="checkbox"]:checked')).map((item) => item.value);
      selectedTickerLabelEl.textContent = ticker || "No ticker selected";
      selectedTickerPillEl.textContent = ticker || "Awaiting input";
      selectedFormsTextEl.textContent = selectedForms.length ? selectedForms.join(", ") : "No forms selected";

      if (!ticker) {
        nextActionLabelEl.textContent = "Choose a company";
        actionSummaryTextEl.textContent = "Start with a company on the right or type a ticker manually. Once a ticker is loaded, this area will point you to the clearest next action.";
        setLinkState(openCompanyLinkEl, "#", false);
      } else if (selectedForms.length === 0) {
        nextActionLabelEl.textContent = "Choose filing types";
        actionSummaryTextEl.textContent = `You selected ${ticker}, but there are no filing types checked. Pick at least one form before trying to fetch a disclosure.`;
        setLinkState(openCompanyLinkEl, `/company/${encodeURIComponent(ticker)}`, true);
      } else {
        nextActionLabelEl.textContent = "Fetch latest filing";
        actionSummaryTextEl.textContent = `${ticker} is ready for the workflow. Fetch the latest matching filing first, then preview the brief in this page before opening the full reader.`;
        setLinkState(openCompanyLinkEl, `/company/${encodeURIComponent(ticker)}`, true);
      }

      setLinkState(openWorkspaceReaderLinkEl, activeReport ? `/report-view/${activeReport.id}` : "#", Boolean(activeReport));
    }

    function switchLibraryPane(pane) {
      activeLibraryPane = pane;
      document.querySelectorAll(".library-tab").forEach((button) => {
        button.classList.toggle("active", button.dataset.pane === pane);
      });
      document.getElementById("filingPane").classList.toggle("active", pane === "filings");
      document.getElementById("reportPane").classList.toggle("active", pane === "reports");
    }

    function setButtonBusy(button, busy, idleLabel, busyLabel) {
      if (!button) return;
      button.disabled = busy;
      button.textContent = busy ? busyLabel : idleLabel;
    }

    async function api(url, options) {
      const response = await fetch(url, {
        headers: { "Content-Type": "application/json" },
        ...options
      });
      if (!response.ok) {
        const payload = await response.json().catch(() => ({}));
        throw new Error(payload.detail || "Request failed");
      }
      return response.json();
    }

    function escapeHtml(text) {
      return String(text)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
    }

    function renderMetrics(metrics) {
      metricPillsEl.innerHTML = "";
      if (!metrics || metrics.length === 0) {
        metricPillsEl.innerHTML = '<div class="empty-state">Metric cards will appear after companyfacts is matched.</div>';
        return;
      }
      metrics.forEach((metric) => {
        const pill = document.createElement("div");
        pill.className = "metric-pill";
        pill.textContent = `${metric.display_name} ${metric.value}`;
        metricPillsEl.appendChild(pill);
      });
    }

    function renderPreview(reader) {
      const titleEl = document.getElementById("previewTitle");
      const metaEl = document.getElementById("previewMeta");
      const summaryEl = document.getElementById("previewSummary");
      const cardsEl = document.getElementById("previewCards");
      const sectionsEl = document.getElementById("previewSections");
      const actionsEl = document.getElementById("previewActions");

      if (!reader) {
        titleEl.innerHTML = "<strong>No brief selected yet</strong>";
        metaEl.innerHTML = "";
        summaryEl.textContent = "Generate or open a brief to see the cleaner reading experience.";
        cardsEl.innerHTML = "";
        sectionsEl.innerHTML = '<div class="preview-empty">The preview stays intentionally compact. Use the filing list below to generate or reopen a brief.</div>';
        actionsEl.innerHTML = "";
        updateWorkflowSummary();
        return;
      }

      titleEl.innerHTML = `<strong>${escapeHtml(reader.title)}</strong>`;
      metaEl.innerHTML = `
        <span class="pill">${escapeHtml(reader.ticker)} / ${escapeHtml(reader.form_type)}</span>
        <span class="pill">Report #${escapeHtml(reader.id)}</span>
      `;
      summaryEl.textContent = reader.summary;
      cardsEl.innerHTML = (reader.cards || []).slice(0, 4).map((card) => `
        <div class="preview-stat">
          <label>${escapeHtml(card.title)}</label>
          <strong>${escapeHtml(card.value)}</strong>
          <div class="tiny">${escapeHtml(card.note)}</div>
        </div>
      `).join("");
      sectionsEl.innerHTML = (reader.sections || []).slice(0, 2).map((section) => `
        <section class="preview-section">
          <h4>${escapeHtml(section.title)}</h4>
          <ul>
            ${(section.bullets || []).slice(0, 2).map((bullet) => `<li>${escapeHtml(bullet)}</li>`).join("")}
          </ul>
        </section>
      `).join("");
      actionsEl.innerHTML = `<a class="mini-button primary" href="/report-view/${reader.id}">Open Reader View</a>`;
      updateWorkflowSummary();
    }

    async function loadReaderPreview(reportId) {
      const reader = await api(`/reports/${reportId}/reader`);
      activeReport = reader;
      renderPreview(reader);
    }

    function renderCatalogTabs() {
      catalogTabsEl.innerHTML = "";
      catalogGroups.forEach((group) => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = `tab${group.slug === activeCatalogSlug ? " active" : ""}`;
        button.textContent = group.title;
        button.addEventListener("click", () => {
          activeCatalogSlug = group.slug;
          renderCatalogTabs();
          renderRecommendGrid();
        });
        catalogTabsEl.appendChild(button);
      });
    }

    function renderRecommendGrid() {
      recommendGridEl.innerHTML = "";
      const activeGroup = catalogGroups.find((group) => group.slug === activeCatalogSlug) || catalogGroups[0];
      if (!activeGroup) return;
      activeCatalogSlug = activeGroup.slug;

      activeGroup.companies.forEach((company) => {
        const card = document.createElement("div");
        card.className = "recommend-card";
        const isLive = activeGroup.availability === "live";
        card.innerHTML = `
          <div class="row">
            <h4>${escapeHtml(company.name)}</h4>
            <span class="pill">${escapeHtml(company.ticker)}</span>
          </div>
          <div class="tiny">${escapeHtml(company.region)} / ${escapeHtml(company.market)} / ${escapeHtml(company.tag)}</div>
          <div class="recommend-actions">
            <button type="button" class="mini-button primary" ${isLive ? "" : "disabled"} data-prefill="${escapeHtml(company.ticker)}">Use in workflow</button>
            <a class="mini-button" href="/company/${encodeURIComponent(company.ticker)}">View company</a>
          </div>
        `;
        recommendGridEl.appendChild(card);
      });

      recommendGridEl.querySelectorAll("[data-prefill]").forEach((button) => {
        button.addEventListener("click", () => {
          const ticker = button.getAttribute("data-prefill");
          tickerInputEl.value = ticker;
          newTickerEl.value = ticker;
          updateSelectionHint();
          setMessage(`Ticker loaded: ${ticker}. The next best action is fetching the latest filing.`);
        });
      });
    }

    async function loadCatalog() {
      renderWorkspaceState(recommendGridEl, "Loading starter companies...", "loading");
      catalogGroups = await api("/companies/catalog");
      activeCatalogSlug = catalogGroups[0]?.slug || "";
      renderCatalogTabs();
      renderRecommendGrid();
    }

    async function refreshAll() {
      renderWorkspaceState(companyListEl, "Loading watchlist...", "loading");
      renderWorkspaceState(filingListEl, "Loading imported filings...", "loading");
      renderWorkspaceState(reportListEl, "Loading saved briefs...", "loading");
      renderWorkspaceState(metricPillsEl, "Loading matched metrics...", "loading");
      try {
        const [companies, filings, reports] = await Promise.all([
          api("/companies"),
          api("/filings"),
          api("/reports")
        ]);

        document.getElementById("companyCount").textContent = companies.length;
        document.getElementById("filingCount").textContent = filings.length;
        document.getElementById("reportCount").textContent = reports.length;
        const reportByFilingId = new Map(reports.map((report) => [report.filing_id, report]));

        companyListEl.innerHTML = companies.length ? "" : '<div class="empty-state">No companies yet. Add one explicitly or start from Discover.</div>';
        companies.forEach((company) => {
          const item = document.createElement("div");
          item.className = "list-item";
          item.innerHTML = `
            <div class="row">
              <strong>${company.ticker}</strong>
              <span class="pill">${company.cik}</span>
            </div>
            <div>${company.name}</div>
            <div class="button-row">
              <a class="mini-button" href="/company/${encodeURIComponent(company.ticker)}">View company</a>
            </div>
          `;
          companyListEl.appendChild(item);
        });

        filingListEl.innerHTML = filings.length ? "" : '<div class="empty-state">Imported filings will appear here.</div>';
        filings.slice(0, 6).forEach((filing) => {
          const existingReport = reportByFilingId.get(filing.id);
          const item = document.createElement("div");
          item.className = "list-item";
          item.innerHTML = `
            <div class="row">
              <strong>${filing.form_type}</strong>
              <span class="pill">${filing.status}</span>
            </div>
            <div class="tiny">Filing date ${filing.filing_date || "Unknown"}</div>
            <div class="tiny">Reporting period ${filing.report_date || "Unknown"}</div>
            <div class="button-row">
              <button class="mini-button primary" data-analyze="${filing.id}" data-report-id="${existingReport ? existingReport.id : ""}">${existingReport ? "Preview brief" : "Generate brief"}</button>
              <a class="mini-button" href="${filing.filing_url}" target="_blank">Source</a>
            </div>
          `;
          filingListEl.appendChild(item);
        });

        filingListEl.querySelectorAll("[data-analyze]").forEach((button) => {
          button.addEventListener("click", async () => {
            const filingId = button.getAttribute("data-analyze");
            const existingReportId = button.getAttribute("data-report-id");
            try {
              if (existingReportId) {
                setButtonBusy(button, true, "Preview brief", "Loading...");
                await loadReaderPreview(existingReportId);
                setMessage(`Loaded saved brief for filing ${filingId}.`);
              } else {
                setButtonBusy(button, true, "Generate brief", "Generating...");
                const result = await api(`/filings/${filingId}/analyze`, { method: "POST" });
                setMessage(`Brief created: ${result.title}`);
                renderMetrics(result.metrics);
                await refreshAll();
                await loadReaderPreview(result.report_id);
              }
            } catch (error) {
              setError(error.message || "Failed to generate the brief");
            } finally {
              setButtonBusy(button, false, existingReportId ? "Preview brief" : "Generate brief", existingReportId ? "Loading..." : "Generating...");
            }
          });
        });

        reportListEl.innerHTML = reports.length ? "" : '<div class="empty-state">Saved briefs will appear here.</div>';
        reports.slice(0, 6).forEach((report) => {
          const item = document.createElement("div");
          item.className = "list-item";
          item.innerHTML = `
            <div class="row">
              <strong>${report.title}</strong>
              <span class="pill">#${report.id}</span>
            </div>
            <div class="tiny">${report.summary}</div>
            <div class="button-row">
              <button class="mini-button primary" data-preview-report="${report.id}">Preview in workspace</button>
              <a class="mini-button" href="/report-view/${report.id}">Open reader</a>
            </div>
          `;
          reportListEl.appendChild(item);
        });

        reportListEl.querySelectorAll("[data-preview-report]").forEach((button) => {
          button.addEventListener("click", async () => {
            const reportId = button.getAttribute("data-preview-report");
            try {
              setButtonBusy(button, true, "Preview in workspace", "Loading...");
              await loadReaderPreview(reportId);
              switchLibraryPane("reports");
              setMessage(`Loaded brief preview for report #${reportId}.`);
            } catch (error) {
              setError(error.message || "Failed to load the preview");
            } finally {
              setButtonBusy(button, false, "Preview in workspace", "Loading...");
            }
          });
        });

        if (!activeReport && reports[0]) {
          await loadReaderPreview(reports[0].id);
        }
      } catch (error) {
        setError(error.message || "Failed to load the workspace");
        renderWorkspaceState(companyListEl, "The watchlist could not be loaded right now.", "error");
        renderWorkspaceState(filingListEl, "Imported filings could not be loaded right now.", "error");
        renderWorkspaceState(reportListEl, "Saved briefs could not be loaded right now.", "error");
        renderWorkspaceState(metricPillsEl, "Matched metrics could not be loaded right now.", "error");
      }
    }

    async function applyQueryPreset() {
      const params = new URLSearchParams(window.location.search);
      const presetTicker = params.get("ticker");
      if (!presetTicker) return;
      tickerInputEl.value = presetTicker.toUpperCase();
      newTickerEl.value = presetTicker.toUpperCase();
      if (params.get("autofocus") === "1") {
        tickerInputEl.focus();
      }
      updateSelectionHint();
      setMessage(`Ticker loaded: ${presetTicker.toUpperCase()}. The next best action is fetching the latest filing.`);
    }

    document.getElementById("addTickerBtn").addEventListener("click", async () => {
      const ticker = newTickerEl.value.trim().toUpperCase();
      const button = document.getElementById("addTickerBtn");
      if (!ticker) {
        setError("Enter a ticker before adding a company to the watchlist.");
        return;
      }
      try {
        setButtonBusy(button, true, "Add company", "Adding...");
        const company = await api("/companies/watchlist", {
          method: "POST",
          body: JSON.stringify({ ticker })
        });
        setMessage(`Added to watchlist: ${company.ticker} / ${company.name}`);
        tickerInputEl.value = company.ticker;
        newTickerEl.value = "";
        await refreshAll();
      } catch (error) {
        setError(error.message || "Failed to add the company");
      } finally {
        setButtonBusy(button, false, "Add company", "Adding...");
      }
    });

    document.getElementById("refreshBtn").addEventListener("click", async () => {
      const button = document.getElementById("refreshBtn");
      try {
        setButtonBusy(button, true, "Sync workspace", "Syncing...");
        await refreshAll();
        setMessage("Workspace synced.");
      } catch (error) {
        setError(error.message || "Failed to refresh the workspace");
      } finally {
        setButtonBusy(button, false, "Sync workspace", "Syncing...");
      }
    });

    document.getElementById("fetchBtn").addEventListener("click", async () => {
      const ticker = tickerInputEl.value.trim().toUpperCase();
      const forms = Array.from(document.querySelectorAll('input[type="checkbox"]:checked')).map((item) => item.value);
      const button = document.getElementById("fetchBtn");
      if (!ticker) {
        setError("Enter a ticker before fetching a filing.");
        return;
      }
      if (forms.length === 0) {
        setError("Select at least one filing type before fetching.");
        return;
      }
      try {
        setButtonBusy(button, true, "Fetch latest filing", "Fetching...");
        const query = new URLSearchParams({ ticker });
        forms.forEach((form) => query.append("form_types", form));
        const result = await api(`/filings/fetch?${query.toString()}`, { method: "POST" });
        setMessage(`Fetched the latest ${result.filing.form_type} for ${ticker}.`);
        renderMetrics(result.metrics);
        await refreshAll();
      } catch (error) {
        setError(error.message || "Failed to fetch the filing");
      } finally {
        setButtonBusy(button, false, "Fetch latest filing", "Fetching...");
      }
    });

    document.querySelectorAll(".library-tab").forEach((button) => {
      button.addEventListener("click", () => {
        switchLibraryPane(button.dataset.pane);
      });
    });

    tickerInputEl.addEventListener("input", updateSelectionHint);
    document.querySelectorAll('input[type="checkbox"]').forEach((checkbox) => {
      checkbox.addEventListener("change", updateWorkflowSummary);
    });
    tickerInputEl.addEventListener("keydown", (event) => {
      if (event.key === "Enter") {
        document.getElementById("fetchBtn").click();
      }
    });
    newTickerEl.addEventListener("keydown", (event) => {
      if (event.key === "Enter") {
        document.getElementById("addTickerBtn").click();
      }
    });

    Promise.all([loadCatalog(), refreshAll()])
      .then(applyQueryPreset)
      .catch((error) => {
        setError(error.message || "Failed to initialize the page");
      });

    renderPreview(null);
    renderMetrics([]);
    updateSelectionHint();
    updateWorkflowSummary();
    switchLibraryPane(activeLibraryPane);
  </script>
</body>
</html>
"""


DISCOVER_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Discover | AI Earnings Reader</title>
  <meta name="description" content="Explore recommended companies, browse themes like AI and China ADRs, and start from the easiest filing workflows." />
  <meta name="theme-color" content="#0e6d62" />
  <meta property="og:title" content="Discover | AI Earnings Reader" />
  <meta property="og:description" content="Browse curated companies, themes, and the easiest starting points for public filings." />
  <meta property="og:type" content="website" />
  <meta name="twitter:card" content="summary" />
  <meta name="twitter:title" content="Discover | AI Earnings Reader" />
  <meta name="twitter:description" content="Browse curated companies, themes, and the easiest starting points for public filings." />
  <link rel="icon" href="data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='18' fill='%230e6d62'/><text x='50%' y='56%' dominant-baseline='middle' text-anchor='middle' font-family='Segoe UI, Arial, sans-serif' font-size='28' font-weight='700' fill='white'>AI</text></svg>" />
  <link rel="manifest" href="/site.webmanifest" />
  <style>
    :root {
      --bg: #f5efe4;
      --panel: rgba(255, 252, 247, 0.94);
      --line: rgba(71, 54, 34, 0.10);
      --text: #201711;
      --muted: #6e5b4b;
      --accent: #0e6d62;
      --accent-soft: rgba(14, 109, 98, 0.08);
      --warm: #e17c46;
      --shadow: 0 24px 64px rgba(55, 37, 18, 0.12);
      --radius: 26px;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", sans-serif;
      color: var(--text);
      background:
        radial-gradient(circle at top left, rgba(225, 124, 70, 0.15), transparent 28%),
        radial-gradient(circle at 84% 16%, rgba(14, 109, 98, 0.10), transparent 24%),
        linear-gradient(180deg, #fcfaf6 0%, var(--bg) 100%);
    }
    .page {
      max-width: 1240px;
      margin: 0 auto;
      padding: 24px;
      display: grid;
      gap: 20px;
    }
    .nav, .hero, .section {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      backdrop-filter: blur(14px);
    }
    .nav {
      padding: 16px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
      font-weight: 700;
    }
    .brand-mark {
      width: 40px;
      height: 40px;
      border-radius: 12px;
      display: grid;
      place-items: center;
      color: white;
      background: linear-gradient(135deg, var(--accent) 0%, #094843 100%);
    }
    .row, .pill-row, .chip-row, .starter-grid {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }
    .nav a, .button, .chip, .filter {
      text-decoration: none;
      font-size: 14px;
      font-weight: 700;
    }
    .nav a {
      color: var(--muted);
    }
    .button, .chip, .filter {
      border: 0;
      border-radius: 999px;
      padding: 11px 16px;
      cursor: pointer;
    }
    .journey {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }
    .journey-step {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 9px 12px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.72);
      border: 1px solid rgba(71, 54, 34, 0.08);
      color: var(--muted);
      font-size: 13px;
      font-weight: 700;
    }
    .journey-step.active {
      color: var(--accent);
      background: var(--accent-soft);
      border-color: rgba(14, 109, 98, 0.14);
    }
    .journey-no {
      width: 22px;
      height: 22px;
      border-radius: 999px;
      display: grid;
      place-items: center;
      background: rgba(29, 56, 91, 0.08);
      color: #1d385b;
      font-size: 12px;
      font-weight: 800;
    }
    .journey-step.active .journey-no {
      background: white;
      color: var(--accent);
    }
    .button.primary {
      color: white;
      background: linear-gradient(135deg, var(--accent) 0%, #094843 100%);
    }
    .button.secondary, .chip, .filter {
      color: #1d385b;
      background: rgba(29, 56, 91, 0.08);
    }
    .filter.active {
      color: white;
      background: linear-gradient(135deg, var(--accent) 0%, #094843 100%);
    }
    .hero {
      padding: 28px;
      display: grid;
      gap: 16px;
    }
    .eyebrow {
      color: var(--accent);
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }
    h1, h2, h3 {
      margin: 0;
      letter-spacing: -0.03em;
    }
    h1 {
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(38px, 5vw, 60px);
      line-height: 0.98;
    }
    p, .tiny {
      margin: 0;
      color: var(--muted);
      line-height: 1.7;
    }
    .search-box {
      display: grid;
      gap: 12px;
    }
    .control-panel {
      padding: 18px;
      border-radius: 22px;
      border: 1px solid rgba(71, 54, 34, 0.08);
      background: rgba(255, 255, 255, 0.80);
      display: grid;
      gap: 14px;
    }
    .hero-grid {
      display: grid;
      grid-template-columns: minmax(0, 1.05fr) 320px;
      gap: 18px;
      align-items: start;
    }
    .hero-panel,
    .starter-card,
    .featured-card,
    .result-card {
      border: 1px solid rgba(71, 54, 34, 0.08);
      background: rgba(255, 255, 255, 0.78);
    }
    .hero-panel {
      padding: 18px;
      border-radius: 22px;
      display: grid;
      gap: 12px;
    }
    .hero-panel strong {
      display: block;
      font-size: 28px;
      letter-spacing: -0.04em;
    }
    .search-row {
      display: grid;
      grid-template-columns: 1fr auto auto;
      gap: 12px;
    }
    .input {
      border-radius: 18px;
      border: 1px solid rgba(71, 54, 34, 0.12);
      background: rgba(255, 255, 255, 0.9);
      padding: 15px 16px;
      font: inherit;
    }
    .section {
      padding: 24px;
      display: grid;
      gap: 16px;
    }
    .signal-strip {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 14px;
    }
    .signal-item {
      padding: 18px;
      border-radius: 20px;
      border: 1px solid rgba(71, 54, 34, 0.08);
      background: rgba(255, 255, 255, 0.78);
      display: grid;
      gap: 8px;
    }
    .signal-item strong {
      font-size: 22px;
      letter-spacing: -0.03em;
    }
    .section-head {
      display: flex;
      justify-content: space-between;
      gap: 16px;
      align-items: end;
    }
    .starter-grid,
    .topic-grid {
      align-items: stretch;
    }
    .starter-card {
      flex: 1 1 240px;
      padding: 18px;
      border-radius: 20px;
      display: grid;
      gap: 10px;
    }
    .starter-card h3 {
      font-size: 18px;
    }
    .topic-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
    }
    .topic-card {
      padding: 18px;
      border-radius: 20px;
      border: 1px solid rgba(71, 54, 34, 0.08);
      background: rgba(255, 255, 255, 0.78);
      display: grid;
      gap: 12px;
    }
    .topic-card.active {
      border-color: rgba(14, 109, 98, 0.16);
      background: rgba(14, 109, 98, 0.08);
    }
    .topic-card h3 {
      font-size: 20px;
    }
    .topic-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    .featured-result,
    .result-grid {
      display: grid;
      gap: 14px;
    }
    .featured-result {
      display: none;
    }
    .featured-result.active {
      display: grid;
    }
    .featured-card {
      padding: 22px;
      border-radius: 22px;
      display: grid;
      gap: 14px;
    }
    .featured-card h3 {
      font-size: 28px;
      letter-spacing: -0.04em;
    }
    .result-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .result-card {
      padding: 18px;
      border-radius: 20px;
      display: grid;
      gap: 12px;
    }
    .status-note {
      padding: 14px 16px;
      border-radius: 16px;
      display: none;
      font-size: 14px;
      line-height: 1.6;
      color: var(--accent);
      background: var(--accent-soft);
    }
    .badge {
      display: inline-flex;
      width: fit-content;
      padding: 6px 10px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 700;
      background: rgba(29, 56, 91, 0.08);
      color: #1d385b;
    }
    .badge.live {
      color: var(--accent);
      background: var(--accent-soft);
    }
    .badge.planned {
      color: #8a431f;
      background: rgba(225, 124, 70, 0.12);
    }
    .meta {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    .meta span {
      display: inline-flex;
      padding: 6px 10px;
      border-radius: 999px;
      background: rgba(29, 56, 91, 0.08);
      color: #1d385b;
      font-size: 12px;
      font-weight: 700;
    }
    .state-card,
    .empty-state {
      padding: 18px;
      border-radius: 18px;
      border: 1px dashed rgba(71, 54, 34, 0.12);
      background: rgba(255, 255, 255, 0.56);
      color: var(--muted);
      line-height: 1.7;
    }
    .state-card.loading {
      border-style: solid;
      border-color: rgba(29, 56, 91, 0.10);
      background: rgba(29, 56, 91, 0.05);
      color: #1d385b;
    }
    .state-card.error {
      border-style: solid;
      border-color: rgba(209, 72, 54, 0.12);
      background: rgba(209, 72, 54, 0.08);
      color: #7a2219;
    }
    .product-footer {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      padding: 18px 22px;
      border-radius: 22px;
      border: 1px solid var(--line);
      background: rgba(255, 252, 247, 0.78);
      box-shadow: var(--shadow);
    }
    .footer-links {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    .footer-link {
      padding: 9px 12px;
      border-radius: 999px;
      text-decoration: none;
      font-size: 13px;
      font-weight: 700;
      color: var(--muted);
      background: var(--accent-soft);
    }
    .product-footer {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      padding: 18px 22px;
      border-radius: 22px;
      border: 1px solid var(--line);
      background: rgba(255, 252, 247, 0.78);
      box-shadow: var(--shadow);
      backdrop-filter: blur(14px);
    }
    .footer-links {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    .footer-link {
      padding: 9px 12px;
      border-radius: 999px;
      text-decoration: none;
      font-size: 13px;
      font-weight: 700;
      color: var(--muted);
      background: var(--accent-soft);
    }
    .product-footer {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      padding: 18px 22px;
      border-radius: 22px;
      border: 1px solid var(--line);
      background: rgba(255, 252, 247, 0.78);
      box-shadow: var(--shadow);
      backdrop-filter: blur(14px);
    }
    .footer-links {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    .footer-link {
      padding: 9px 12px;
      border-radius: 999px;
      text-decoration: none;
      font-size: 13px;
      font-weight: 700;
      color: var(--muted);
      background: var(--accent-soft);
    }
    @media (max-width: 980px) {
      .hero-grid, .topic-grid, .signal-strip { grid-template-columns: 1fr; }
      .result-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (max-width: 760px) {
      .page { padding: 16px; }
      .result-grid, .search-row, .topic-grid, .signal-strip { grid-template-columns: 1fr; }
      .nav, .section-head { flex-direction: column; align-items: flex-start; }
    }
  </style>
</head>
<body>
  <main class="page">
    <nav class="nav">
      <div class="brand">
        <div class="brand-mark">AI</div>
        <div>AI Earnings Reader</div>
      </div>
      <div class="row">
        <a href="/">Home</a>
        <a href="/workspace">Workspace</a>
      </div>
    </nav>

    <div class="journey">
      <div class="journey-step active"><span class="journey-no">1</span>Discover</div>
      <div class="journey-step"><span class="journey-no">2</span>Choose company</div>
      <div class="journey-step"><span class="journey-no">3</span>Fetch filing</div>
      <div class="journey-step"><span class="journey-no">4</span>Read brief</div>
    </div>

    <div class="next-step">
      <strong>Next step</strong>
      <div class="tiny">Search for a company you recognize, open the company page for context, or jump straight into the workspace if a live match already looks right.</div>
    </div>

    <section class="hero">
      <div class="eyebrow">Search and discovery</div>
      <div class="hero-grid">
        <div class="search-box">
          <h1>Find a company before you know the ticker.</h1>
          <p>
            Search by company name, ticker, region, market, or theme. This page is designed to feel like a public product entrance, not a hidden tools page.
          </p>
          <div class="control-panel">
            <div id="searchStatus" class="status-note"></div>
            <div class="search-row">
              <input id="searchInput" class="input" placeholder="Search Apple, NVIDIA, China, EV, cloud, HKEX..." />
              <button id="searchBtn" class="button primary">Search</button>
              <button id="resetBtn" class="button secondary" type="button">Reset</button>
            </div>
            <div class="chip-row">
              <button class="chip" data-query="AI">AI</button>
              <button class="chip" data-query="China">China</button>
              <button class="chip" data-query="EV">EV</button>
              <button class="chip" data-query="Cloud">Cloud</button>
              <button class="chip" data-query="Apple">Apple</button>
              <button class="chip" data-query="Alibaba">Alibaba</button>
            </div>
            <div id="filters" class="pill-row">
              <button class="filter active" data-availability="">All</button>
              <button class="filter" data-availability="live">Live now</button>
              <button class="filter" data-availability="planned">Planned</button>
            </div>
          </div>
        </div>

        <aside class="hero-panel">
          <div class="eyebrow">Best for first-time users</div>
          <strong>Start with companies that already have readable briefs.</strong>
          <p class="tiny">Live names with stored filings or briefs should usually win over perfect name matches that are still only in the planned catalog.</p>
          <div class="meta">
            <span>Live coverage first</span>
            <span>Readable brief preferred</span>
            <span>Theme search supported</span>
          </div>
        </aside>
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <div>
          <h2>Start With The Clearest Path</h2>
          <p>These lanes are prioritized because they already lead to a stronger in-product reading experience.</p>
        </div>
      </div>
      <div class="signal-strip">
        <article class="signal-item">
          <div class="eyebrow">Live first</div>
          <strong>Companies with active filing fetch</strong>
          <p class="tiny">These are the fastest way from search to a real brief, because the import workflow is already connected.</p>
        </article>
        <article class="signal-item">
          <div class="eyebrow">Best onboarding</div>
          <strong>China ADRs and US large caps</strong>
          <p class="tiny">They tend to combine recognizable names, better filing coverage, and a smoother first-use experience.</p>
        </article>
        <article class="signal-item">
          <div class="eyebrow">Deeper reading</div>
          <strong>Historical periods are available</strong>
          <p class="tiny">Once you enter a live company page, you can move beyond the latest filing and compare earlier disclosures too.</p>
        </article>
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <div>
          <h2>Suggested starting points</h2>
          <p>Popular lanes for new users who want a quick way into the product.</p>
        </div>
      </div>
      <div class="starter-grid">
        <article class="starter-card">
          <h3>AI leaders</h3>
          <p class="tiny">Start with businesses where users are already curious about growth, chips, and cloud demand.</p>
          <div class="row">
            <button class="chip" data-query="NVIDIA">NVIDIA</button>
            <button class="chip" data-query="Microsoft">Microsoft</button>
            <button class="chip" data-query="AI">AI</button>
          </div>
        </article>
        <article class="starter-card">
          <h3>China ADRs</h3>
          <p class="tiny">A strong public-launch entry point because SEC-based workflows already exist for these names.</p>
          <div class="row">
            <button class="chip" data-query="Alibaba">Alibaba</button>
            <button class="chip" data-query="JD">JD</button>
            <button class="chip" data-query="China">China</button>
          </div>
        </article>
        <article class="starter-card">
          <h3>EV names</h3>
          <p class="tiny">Useful when users want one theme with multiple business models and different filing histories.</p>
          <div class="row">
            <button class="chip" data-query="Tesla">Tesla</button>
            <button class="chip" data-query="NIO">NIO</button>
            <button class="chip" data-query="EV">EV</button>
          </div>
        </article>
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <div>
          <h2>Browse by topic</h2>
          <p>Use a topic lane when you want a cleaner starting point than free-form search.</p>
        </div>
      </div>
      <div id="topicGrid" class="topic-grid"></div>
    </section>

    <section class="section">
      <div class="section-head">
        <div>
          <h2>Results</h2>
          <p id="resultsMeta">Loading discovery results...</p>
        </div>
      </div>
      <div id="featuredResult" class="featured-result"></div>
      <div id="results" class="result-grid"></div>
    </section>

    <footer class="product-footer">
      <div class="tiny">Discover is designed as the public front door: recognizable companies, cleaner theme browsing, and stronger live filing paths first.</div>
      <div class="footer-links">
        <a class="footer-link" href="/workspace">Workflow</a>
        <a class="footer-link" href="/docs" target="_blank">API Docs</a>
        <a class="footer-link" href="/health">Health</a>
      </div>
    </footer>
  </main>

  <script>
    let activeAvailability = "";
    let activeTopic = "";
    let discoveryTopics = [];
    let isLoading = false;

    async function api(url) {
      const response = await fetch(url);
      if (!response.ok) {
        throw new Error("Request failed");
      }
      return response.json();
    }

    function setSearchStatus(text) {
      const box = document.getElementById("searchStatus");
      box.textContent = text;
      box.style.display = text ? "block" : "none";
    }

    function renderTopicGrid() {
      const topicGrid = document.getElementById("topicGrid");
      topicGrid.innerHTML = discoveryTopics.map((topic) => `
        <article class="topic-card${topic.slug === activeTopic ? " active" : ""}">
          <span class="badge ${topic.availability === "live" ? "live" : "planned"}">${topic.availability === "live" ? "Live topic" : "Catalog topic"}</span>
          <div>
            <h3>${topic.title}</h3>
            <p class="tiny">${topic.description}</p>
          </div>
          <div class="meta">
            ${topic.sample_tickers.map((ticker) => `<span>${ticker}</span>`).join("")}
          </div>
          <div class="topic-actions">
            <button type="button" class="button secondary" data-topic-slug="${topic.slug}">${topic.slug === activeTopic ? "Viewing topic" : "Browse topic"}</button>
            <button type="button" class="chip" data-topic-query="${topic.query_hint}">Try theme</button>
          </div>
        </article>
      `).join("");

      topicGrid.querySelectorAll("[data-topic-slug]").forEach((button) => {
        button.addEventListener("click", () => {
          const slug = button.getAttribute("data-topic-slug") || "";
          activeTopic = activeTopic === slug ? "" : slug;
          renderTopicGrid();
          runSearch();
        });
      });

      topicGrid.querySelectorAll("[data-topic-query]").forEach((button) => {
        button.addEventListener("click", () => {
          const query = button.getAttribute("data-topic-query") || "";
          document.getElementById("searchInput").value = query;
          runSearch();
        });
      });
    }

    function renderResults(items, query) {
      const resultsEl = document.getElementById("results");
      const featuredEl = document.getElementById("featuredResult");
      const metaEl = document.getElementById("resultsMeta");
      const activeTopicTitle = discoveryTopics.find((topic) => topic.slug === activeTopic)?.title;
      metaEl.textContent = query
        ? `${items.length} result${items.length === 1 ? "" : "s"} for "${query}"${activeTopicTitle ? ` in ${activeTopicTitle}` : ""}`
        : `${items.length} companies available across live and planned coverage${activeTopicTitle ? ` in ${activeTopicTitle}` : ""}`;

      if (!items.length) {
        featuredEl.classList.remove("active");
        featuredEl.innerHTML = "";
        setSearchStatus(query
          ? "No exact product-ready match yet. Try a theme, region, or a broader company name."
          : activeTopicTitle
            ? `No companies are showing for ${activeTopicTitle} with the current filters.`
            : "");
        resultsEl.innerHTML = '<div class="state-card">No companies matched this search yet. Try a company name, ticker, market, or theme like AI, cloud, EV, or China.</div>';
        return;
      }

      setSearchStatus(query
        ? `Showing the best available path for "${query}". Live companies with readable content are ranked above catalog-only matches.`
        : activeTopicTitle
          ? `Browsing ${activeTopicTitle}. These results are ranked to surface the most usable live paths first.`
          : "Showing the current discovery set, ranked to surface live and already-readable companies first.");

      const [topResult, ...restResults] = items;
      if (query && topResult) {
        featuredEl.classList.add("active");
        featuredEl.innerHTML = `
          <article class="featured-card">
            <span class="badge ${topResult.availability === "live" ? "live" : "planned"}">${topResult.availability === "live" ? "Best live match" : "Best catalog match"}</span>
            <div>
              <h3>${topResult.name}</h3>
              <div class="tiny">${topResult.ticker}</div>
            </div>
            <div class="meta">
              ${topResult.group_title ? `<span>${topResult.group_title}</span>` : ""}
              ${topResult.region ? `<span>${topResult.region}</span>` : ""}
              ${topResult.market ? `<span>${topResult.market}</span>` : ""}
              ${topResult.tag ? `<span>${topResult.tag}</span>` : ""}
            </div>
            <div class="tiny">${topResult.recommendation_reason || "Strong overall match."}</div>
            <div class="row">
              <a class="button secondary" href="/company/${encodeURIComponent(topResult.ticker)}">View company</a>
              ${topResult.availability === "live"
                ? `<a class="button primary" href="/workspace?ticker=${encodeURIComponent(topResult.ticker)}&autofocus=1">Open workflow</a>`
                : ""}
            </div>
          </article>
        `;
      } else {
        featuredEl.classList.remove("active");
        featuredEl.innerHTML = "";
      }

      const gridItems = query ? restResults : items;
      resultsEl.innerHTML = gridItems.length ? gridItems.map((item) => `
        <article class="result-card">
          <span class="badge ${item.availability === "live" ? "live" : "planned"}">${item.availability === "live" ? "Live now" : "Planned"}</span>
          <div>
            <h3>${item.name}</h3>
            <div class="tiny">${item.ticker}</div>
          </div>
          <div class="meta">
            ${item.group_title ? `<span>${item.group_title}</span>` : ""}
            ${item.region ? `<span>${item.region}</span>` : ""}
            ${item.market ? `<span>${item.market}</span>` : ""}
            ${item.tag ? `<span>${item.tag}</span>` : ""}
          </div>
          <div class="tiny">${item.recommendation_reason || (item.has_reports
            ? "Reader content already exists for this company."
            : item.has_filings
              ? "Filing data is already stored and ready for deeper reading."
              : item.availability === "live"
                ? "Ready to become a live filing workflow."
                : "Already curated in discovery; native filing support is planned next.")}</div>
          <div class="row">
            <a class="button secondary" href="/company/${encodeURIComponent(item.ticker)}">View company</a>
            ${item.availability === "live"
              ? `<a class="button primary" href="/workspace?ticker=${encodeURIComponent(item.ticker)}&autofocus=1">Open workflow</a>`
              : ""}
          </div>
        </article>
      `).join("") : '<div class="state-card">The top match is shown above. Refine the query if you want more alternatives.</div>';
    }

    async function runSearch() {
      if (isLoading) return;
      const query = document.getElementById("searchInput").value.trim();
      const params = new URLSearchParams();
      if (query) params.set("q", query);
      if (activeAvailability) params.set("availability", activeAvailability);
      if (activeTopic) params.set("topic", activeTopic);
      const button = document.getElementById("searchBtn");
      const previousLabel = button.textContent;
      try {
        isLoading = true;
        button.textContent = "Searching...";
        button.disabled = true;
        setSearchStatus(query ? `Searching for "${query}"...` : "Refreshing the discovery set...");
        document.getElementById("results").innerHTML = '<div class="state-card loading">Refreshing discovery results...</div>';
        const items = await api(`/companies/discover?${params.toString()}`);
        renderResults(items, query);
        const nextUrl = new URL(window.location.href);
        if (query) nextUrl.searchParams.set("q", query); else nextUrl.searchParams.delete("q");
        if (activeAvailability) nextUrl.searchParams.set("availability", activeAvailability); else nextUrl.searchParams.delete("availability");
        if (activeTopic) nextUrl.searchParams.set("topic", activeTopic); else nextUrl.searchParams.delete("topic");
        window.history.replaceState({}, "", nextUrl);
      } finally {
        isLoading = false;
        button.textContent = previousLabel;
        button.disabled = false;
      }
    }

    function hydrateFromQuery() {
      const params = new URLSearchParams(window.location.search);
      const q = params.get("q") || "";
      activeAvailability = params.get("availability") || "";
      activeTopic = params.get("topic") || "";
      document.getElementById("searchInput").value = q;
      document.querySelectorAll(".filter").forEach((button) => {
        button.classList.toggle("active", button.dataset.availability === activeAvailability);
      });
    }

    document.getElementById("searchBtn").addEventListener("click", runSearch);
    document.getElementById("resetBtn").addEventListener("click", () => {
      document.getElementById("searchInput").value = "";
      activeAvailability = "";
      activeTopic = "";
      document.querySelectorAll(".filter").forEach((button) => {
        button.classList.toggle("active", button.dataset.availability === "");
      });
      renderTopicGrid();
      setSearchStatus("Filters cleared. Showing the broader discovery set again.");
      runSearch();
    });
    document.getElementById("searchInput").addEventListener("keydown", (event) => {
      if (event.key === "Enter") runSearch();
    });
    document.querySelectorAll("[data-query]").forEach((button) => {
      button.addEventListener("click", () => {
        document.getElementById("searchInput").value = button.dataset.query;
        runSearch();
      });
    });
    document.querySelectorAll(".filter").forEach((button) => {
      button.addEventListener("click", () => {
        activeAvailability = button.dataset.availability || "";
        document.querySelectorAll(".filter").forEach((item) => item.classList.remove("active"));
        button.classList.add("active");
        runSearch();
      });
    });

    async function initializeDiscover() {
      discoveryTopics = await api("/companies/topics");
      hydrateFromQuery();
      renderTopicGrid();
      await runSearch();
    }

    initializeDiscover().catch(() => {
      document.getElementById("resultsMeta").textContent = "Discovery results are unavailable right now.";
      setSearchStatus("Discovery is temporarily unavailable. Please try again in a moment.");
      document.getElementById("results").innerHTML = '<div class="state-card error">We could not load discovery results right now. Please try again in a moment.</div>';
    });
  </script>
</body>
</html>
"""


COMPANY_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Company | AI Earnings Reader</title>
  <meta name="description" content="Review company context, compare recent filings, and move into the best brief for the period you want to read." />
  <meta name="theme-color" content="#0e6d62" />
  <meta property="og:title" content="Company | AI Earnings Reader" />
  <meta property="og:description" content="Review company context, compare filings, and open the best brief for the period you care about." />
  <meta property="og:type" content="website" />
  <meta name="twitter:card" content="summary" />
  <meta name="twitter:title" content="Company | AI Earnings Reader" />
  <meta name="twitter:description" content="Review company context, compare filings, and open the best brief for the period you care about." />
  <link rel="icon" href="data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='18' fill='%230e6d62'/><text x='50%' y='56%' dominant-baseline='middle' text-anchor='middle' font-family='Segoe UI, Arial, sans-serif' font-size='28' font-weight='700' fill='white'>AI</text></svg>" />
  <link rel="manifest" href="/site.webmanifest" />
  <style>
    :root {
      --bg: #f4eee3;
      --panel: rgba(255, 252, 247, 0.95);
      --line: rgba(71, 54, 34, 0.10);
      --text: #201711;
      --muted: #6e5b4b;
      --accent: #0e6d62;
      --accent-soft: rgba(14, 109, 98, 0.08);
      --secondary-soft: rgba(29, 56, 91, 0.08);
      --warm-soft: rgba(225, 124, 70, 0.12);
      --shadow: 0 24px 64px rgba(55, 37, 18, 0.12);
      --radius: 26px;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", sans-serif;
      color: var(--text);
      background:
        radial-gradient(circle at top left, rgba(225, 124, 70, 0.16), transparent 28%),
        radial-gradient(circle at 84% 16%, rgba(14, 109, 98, 0.12), transparent 24%),
        linear-gradient(180deg, #fcfaf6 0%, var(--bg) 100%);
    }
    .page {
      max-width: 1280px;
      margin: 0 auto;
      padding: 24px;
      display: grid;
      gap: 20px;
    }
    .nav, .hero, .card {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      backdrop-filter: blur(14px);
    }
    .nav {
      padding: 16px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
      font-weight: 700;
    }
    .brand-mark {
      width: 40px;
      height: 40px;
      border-radius: 12px;
      display: grid;
      place-items: center;
      color: white;
      background: linear-gradient(135deg, var(--accent) 0%, #094843 100%);
    }
    .nav-links, .row, .pill-row, .button-row {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }
    .nav-links a {
      text-decoration: none;
      color: var(--muted);
      font-weight: 700;
    }
    .hero {
      padding: 28px;
      display: grid;
      gap: 18px;
    }
    .hero-layout {
      display: grid;
      grid-template-columns: minmax(0, 1.15fr) 320px;
      gap: 18px;
      align-items: start;
    }
    .eyebrow, .kicker {
      color: var(--accent);
      font-size: 12px;
      font-weight: 800;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }
    h1, h2, h3, h4 {
      margin: 0;
      letter-spacing: -0.03em;
    }
    h1 {
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(34px, 4.2vw, 56px);
      line-height: 0.98;
      max-width: 900px;
    }
    p, .tiny {
      margin: 0;
      color: var(--muted);
      line-height: 1.7;
    }
    .button, .pill {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      border-radius: 999px;
      padding: 11px 16px;
      font-size: 14px;
      font-weight: 700;
      text-decoration: none;
      border: 0;
    }
    .button {
      cursor: pointer;
    }
    .button:disabled {
      opacity: 0.6;
      cursor: wait;
    }
    .primary {
      color: white;
      background: linear-gradient(135deg, var(--accent) 0%, #094843 100%);
    }
    .secondary {
      color: #7b3e1c;
      background: var(--warm-soft);
    }
    .ghost, .pill {
      color: #1d385b;
      background: var(--secondary-soft);
    }
    .hero-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 6px;
    }
    .hero-panel, .stat, .spotlight-card, .metric-card, .list-item, .rail-card {
      border-radius: 20px;
      border: 1px solid rgba(71, 54, 34, 0.08);
      background: rgba(255, 255, 255, 0.78);
    }
    .hero-panel {
      padding: 18px;
      display: grid;
      gap: 14px;
    }
    .hero-panel strong {
      display: block;
      font-size: 30px;
      letter-spacing: -0.04em;
    }
    .stats {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 14px;
    }
    .stat {
      padding: 16px;
    }
    .stat label, .metric-card label {
      display: block;
      margin-bottom: 8px;
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .stat strong, .metric-card strong {
      display: block;
      margin-bottom: 6px;
      font-size: 26px;
      letter-spacing: -0.04em;
    }
    .notice {
      padding: 14px 16px;
      border-radius: 16px;
      display: none;
      font-size: 14px;
      line-height: 1.6;
    }
    .notice.error {
      color: #7a2219;
      background: rgba(209, 72, 54, 0.10);
    }
    .notice.message {
      color: var(--accent);
      background: var(--accent-soft);
    }
    .main-grid {
      display: grid;
      grid-template-columns: minmax(0, 1fr) 320px;
      gap: 20px;
      align-items: start;
    }
    .focus-strip {
      padding: 18px;
      border-radius: 22px;
      border: 1px solid rgba(71, 54, 34, 0.08);
      background: rgba(255, 255, 255, 0.80);
      display: grid;
      gap: 16px;
    }
    .focus-grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
    }
    .focus-item {
      padding: 14px;
      border-radius: 18px;
      border: 1px solid rgba(71, 54, 34, 0.08);
      background: rgba(255, 255, 255, 0.82);
      display: grid;
      gap: 6px;
    }
    .focus-item label {
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .focus-item strong {
      font-size: 22px;
      letter-spacing: -0.03em;
    }
    .stack {
      display: grid;
      gap: 20px;
    }
    .card {
      padding: 22px;
      display: grid;
      gap: 16px;
      align-content: start;
    }
    .section-head {
      display: grid;
      gap: 8px;
    }
    .spotlight-card {
      padding: 18px;
      display: grid;
      gap: 12px;
    }
    .spotlight-card h3 {
      font-size: 24px;
      letter-spacing: -0.04em;
    }
    .metric-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px;
    }
    .metric-card {
      padding: 16px;
    }
    .metric-subvalue {
      display: block;
      margin-bottom: 10px;
      color: var(--muted);
      font-size: 13px;
      line-height: 1.5;
    }
    .trend-chip {
      display: inline-flex;
      width: fit-content;
      padding: 6px 10px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 700;
      background: var(--secondary-soft);
      color: #1d385b;
      margin-bottom: 10px;
    }
    .center-tabs {
      display: inline-flex;
      gap: 8px;
      padding: 6px;
      border-radius: 999px;
      background: var(--accent-soft);
      width: fit-content;
    }
    .center-tab {
      border: 0;
      border-radius: 999px;
      padding: 10px 14px;
      background: transparent;
      color: var(--muted);
      font: inherit;
      font-weight: 700;
      cursor: pointer;
    }
    .center-tab.active {
      background: white;
      color: var(--text);
      box-shadow: 0 10px 28px rgba(55, 37, 18, 0.10);
    }
    .center-pane {
      display: none;
    }
    .center-pane.active {
      display: grid;
    }
    .list {
      display: grid;
      gap: 12px;
    }
    .list-item {
      padding: 16px;
      display: grid;
      gap: 10px;
    }
    .list-item strong {
      display: block;
      margin-bottom: 4px;
    }
    .mini-button {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 9px 12px;
      border-radius: 12px;
      text-decoration: none;
      font-size: 13px;
      font-weight: 700;
      border: 1px solid rgba(71, 54, 34, 0.10);
      background: white;
      color: var(--text);
      cursor: pointer;
    }
    .mini-button.primary {
      background: var(--accent-soft);
      color: var(--accent);
      border-color: rgba(14, 109, 98, 0.14);
    }
    .mini-button.warm {
      background: var(--warm-soft);
      color: #7b3e1c;
    }
    .rail-card {
      padding: 18px;
      display: grid;
      gap: 12px;
    }
    .rail-sticky {
      position: sticky;
      top: 24px;
    }
    .profile-grid {
      display: grid;
      gap: 10px;
    }
    .profile-row {
      display: grid;
      gap: 4px;
      padding-bottom: 10px;
      border-bottom: 1px solid rgba(71, 54, 34, 0.08);
    }
    .profile-row:last-child {
      border-bottom: 0;
      padding-bottom: 0;
    }
    .related-grid {
      display: grid;
      gap: 10px;
    }
    .state-card,
    .empty-state {
      padding: 16px;
      border-radius: 18px;
      border: 1px dashed rgba(71, 54, 34, 0.12);
      background: rgba(255, 255, 255, 0.56);
      color: var(--muted);
      line-height: 1.7;
    }
    .state-card.loading {
      border-style: solid;
      border-color: rgba(29, 56, 91, 0.10);
      background: rgba(29, 56, 91, 0.05);
      color: #1d385b;
    }
    .state-card.error {
      border-style: solid;
      border-color: rgba(209, 72, 54, 0.12);
      background: rgba(209, 72, 54, 0.08);
      color: #7a2219;
    }
    @media (max-width: 1080px) {
      .hero-layout, .main-grid, .focus-grid {
        grid-template-columns: 1fr;
      }
      .rail-sticky {
        position: static;
      }
    }
    @media (max-width: 760px) {
      .page { padding: 16px; }
      .stats, .metric-grid, .focus-grid { grid-template-columns: 1fr; }
      .nav { flex-direction: column; align-items: flex-start; }
    }
  </style>
</head>
<body>
  <main class="page">
    <nav class="nav">
      <div class="brand">
        <div class="brand-mark">AI</div>
        <div>AI Earnings Reader</div>
      </div>
      <div class="nav-links">
        <a href="/">Home</a>
        <a href="/discover">Discover</a>
        <a href="/workspace">Workspace</a>
      </div>
    </nav>

    <div class="journey">
      <div class="journey-step"><span class="journey-no">1</span>Discover</div>
      <div class="journey-step active"><span class="journey-no">2</span>Choose company</div>
      <div class="journey-step"><span class="journey-no">3</span>Fetch filing</div>
      <div class="journey-step"><span class="journey-no">4</span>Read brief</div>
    </div>

    <div id="nextStepBox" class="next-step">
      <strong>Next step</strong>
      <div id="nextStepText" class="tiny">Review the overview, then decide whether to fetch a filing, open an existing brief, or browse historical filings.</div>
    </div>

    <section class="hero">
      <div id="messageBox" class="notice message"></div>
      <div id="errorBox" class="notice error"></div>
      <div class="eyebrow" id="eyebrow">Company page</div>
      <div class="hero-layout">
        <div class="section-head">
          <h1 id="companyTitle">Loading company...</h1>
          <div id="companyMeta" class="pill-row"></div>
          <p id="companyDescription">Loading company context...</p>
          <div id="heroActions" class="hero-actions"></div>
        </div>
        <aside id="heroPanel" class="hero-panel">
          <div class="kicker">Start here</div>
          <strong id="heroPanelTitle">Preparing overview</strong>
          <p id="heroPanelBody" class="tiny">This page will summarize what is already available and what the next best action is.</p>
        </aside>
      </div>
      <div class="stats">
        <div class="stat">
          <label>Imported filings</label>
          <strong id="filingCount">0</strong>
          <span class="tiny">Disclosures already inside the product</span>
        </div>
        <div class="stat">
          <label>Saved briefs</label>
          <strong id="reportCount">0</strong>
          <span class="tiny">Readable summaries tied to this company</span>
        </div>
        <div class="stat">
          <label>Availability</label>
          <strong id="availabilityText">-</strong>
          <span class="tiny">Whether live filing fetch is supported right now</span>
        </div>
      </div>
    </section>

    <section class="focus-strip">
      <div class="section-head">
        <div>
          <h2>Reading Path</h2>
          <p id="focusLead" class="tiny">This strip keeps the page oriented around one clear next action.</p>
        </div>
      </div>
      <div class="focus-grid">
        <div class="focus-item">
          <label>Best next step</label>
          <strong id="focusNextAction">Loading...</strong>
        </div>
        <div class="focus-item">
          <label>Fastest entry</label>
          <strong id="focusFastestPath">Loading...</strong>
        </div>
        <div class="focus-item">
          <label>Coverage state</label>
          <strong id="focusCoverage">Loading...</strong>
        </div>
      </div>
    </section>

    <section class="main-grid">
      <div class="stack">
        <article id="spotlightCard" class="spotlight-card">
          <div class="kicker">Latest brief</div>
          <h3>No brief available yet</h3>
          <p class="tiny">Once a filing is analyzed, the fastest reading path will appear here.</p>
          <div id="spotlightActions" class="button-row"></div>
        </article>

        <article class="card">
          <div class="section-head">
            <h2>Trend comparison</h2>
            <p class="tiny">This area keeps the important numbers near the top, so you do not need to scan the whole report just to orient yourself.</p>
          </div>
          <div id="metricGrid" class="metric-grid"></div>
        </article>

        <article class="card">
          <div class="row">
            <div class="section-head">
              <h2>Report center</h2>
              <p class="tiny">Filing operations, historical imports, and saved briefs live in one place instead of three competing blocks.</p>
            </div>
            <div class="center-tabs">
              <button type="button" class="center-tab active" data-pane="filings">Imported</button>
              <button type="button" class="center-tab" data-pane="history">History</button>
              <button type="button" class="center-tab" data-pane="briefs">Briefs</button>
            </div>
          </div>
          <div id="filingPane" class="center-pane active">
            <div id="filingList" class="list"></div>
          </div>
          <div id="historyPane" class="center-pane">
            <div id="historyList" class="list"></div>
          </div>
          <div id="briefPane" class="center-pane">
            <div id="reportList" class="list"></div>
          </div>
        </article>
      </div>

      <aside class="stack rail-sticky">
        <article class="rail-card">
          <div class="section-head">
            <h2>Company profile</h2>
            <p class="tiny">Basic context stays in the rail so the main column can stay focused on reading and action.</p>
          </div>
          <div id="profileGrid" class="profile-grid"></div>
        </article>

        <article class="rail-card">
          <div class="section-head">
            <h2>Related companies</h2>
            <p class="tiny">Keep exploring the same recommendation cluster without returning to search.</p>
          </div>
          <div id="relatedGrid" class="related-grid"></div>
        </article>
      </aside>
    </section>

    <footer class="product-footer">
      <div class="tiny">Company pages connect discovery, filing history, and brief reading so users can move from context to action without losing orientation.</div>
      <div class="footer-links">
        <a class="footer-link" href="/discover">Discover</a>
        <a class="footer-link" href="/workspace">Workflow</a>
        <a class="footer-link" href="/health">Health</a>
      </div>
    </footer>
  </main>

  <script>
    let companyOverview = null;
    let activeCenterPane = "filings";

    function companyTicker() {
      const parts = window.location.pathname.split("/");
      return decodeURIComponent(parts[parts.length - 1] || "").toUpperCase();
    }

    function showBox(el, text) {
      el.textContent = text;
      el.style.display = text ? "block" : "none";
    }

    function setMessage(text) {
      showBox(document.getElementById("messageBox"), text);
      showBox(document.getElementById("errorBox"), "");
    }

    function setError(text) {
      showBox(document.getElementById("errorBox"), text);
    }

    function setButtonBusy(button, busy, idleLabel, busyLabel) {
      if (!button) return;
      button.disabled = busy;
      button.textContent = busy ? busyLabel : idleLabel;
    }

    async function api(url, options) {
      const response = await fetch(url, {
        headers: { "Content-Type": "application/json" },
        ...options
      });
      if (!response.ok) {
        const payload = await response.json().catch(() => ({}));
        throw new Error(payload.detail || "Request failed");
      }
      return response.json();
    }

    function renderState(el, text, tone = "default") {
      const className = tone === "default" ? "empty-state" : `state-card ${tone}`;
      el.innerHTML = `<div class="${className}">${text}</div>`;
    }

    function renderEmpty(el, text) {
      renderState(el, text);
    }

    function switchCenterPane(pane) {
      activeCenterPane = pane;
      document.querySelectorAll(".center-tab").forEach((button) => {
        button.classList.toggle("active", button.dataset.pane === pane);
      });
      document.getElementById("filingPane").classList.toggle("active", pane === "filings");
      document.getElementById("historyPane").classList.toggle("active", pane === "history");
      document.getElementById("briefPane").classList.toggle("active", pane === "briefs");
    }

    function renderHero(data) {
      document.title = `${data.name} | AI Earnings Reader`;
      document.getElementById("companyTitle").textContent = `${data.name} (${data.ticker})`;
      document.getElementById("companyDescription").textContent = data.description;
      document.getElementById("filingCount").textContent = data.filings.length;
      document.getElementById("reportCount").textContent = data.reports.length;
      document.getElementById("availabilityText").textContent = data.availability === "live" ? "Live" : "Planned";
      document.getElementById("eyebrow").textContent = data.group_title || "Company page";

      const metaEl = document.getElementById("companyMeta");
      metaEl.innerHTML = "";
      [data.market, data.region, data.tag, data.cik ? `CIK ${data.cik}` : null].filter(Boolean).forEach((item) => {
        const pill = document.createElement("span");
        pill.className = "pill";
        pill.textContent = item;
        metaEl.appendChild(pill);
      });

      const actions = document.getElementById("heroActions");
      actions.innerHTML = `<a class="button ghost" href="/workspace?ticker=${encodeURIComponent(data.ticker)}&autofocus=1">Use workflow</a>`;
      if (data.reports[0]) {
        actions.innerHTML = `<a class="button primary" href="/report-view/${data.reports[0].id}">Read latest brief</a>` + actions.innerHTML;
      }
      if (data.availability === "live") {
        actions.innerHTML += `<button id="fetchBtn" class="button secondary">Fetch latest filing</button>`;
      }
      if (data.availability === "live" && !data.is_tracked) {
        actions.innerHTML += `<button id="watchlistBtn" class="button ghost">Add to watchlist</button>`;
      }

      const nextStepText = document.getElementById("nextStepText");
      if (data.reports[0]) {
        nextStepText.textContent = "Open the latest brief if you want the fastest reading path, or switch to Report Center if you want a different filing or an older period.";
      } else if (data.filings.length > 0) {
        nextStepText.textContent = "A filing is already stored here. Your next best move is generating the brief from Report Center.";
      } else if (data.availability === "live") {
        nextStepText.textContent = "This company supports live filing fetch. Pull in the latest filing first, then come back here or continue inside the reader.";
      } else {
        nextStepText.textContent = "Use this page as context for now. Deeper filing workflows for this market are still planned, so related companies may offer a faster live path.";
      }

      const panelTitle = document.getElementById("heroPanelTitle");
      const panelBody = document.getElementById("heroPanelBody");
      if (data.reports[0]) {
        panelTitle.textContent = "Reading layer is ready";
        panelBody.textContent = `A brief already exists for ${data.ticker}. The fastest path is opening the latest brief, then using Report Center only if you want a different filing.`;
      } else if (data.filings.length > 0) {
        panelTitle.textContent = "Filing is already in the product";
        panelBody.textContent = `The next best step is generating a brief from an imported filing. You do not need to fetch again unless you want a newer disclosure.`;
      } else if (data.availability === "live") {
        panelTitle.textContent = "Live workflow available";
        panelBody.textContent = `No filing is stored yet. Use the fetch button to pull the latest ${data.ticker} disclosure into the product, then generate the brief.`;
      } else {
        panelTitle.textContent = "Discovery coverage only";
        panelBody.textContent = "This company is already part of the public catalog, but direct filing import is not connected for this market yet.";
      }

      document.getElementById("focusCoverage").textContent = data.availability === "live" ? "Live workflow" : "Catalog only";
      if (data.reports[0]) {
        document.getElementById("focusNextAction").textContent = "Read latest brief";
        document.getElementById("focusFastestPath").textContent = "Reader view";
        document.getElementById("focusLead").textContent = `A saved brief already exists for ${data.ticker}, so this page should guide you into reading first and drilling deeper second.`;
      } else if (data.filings.length > 0) {
        document.getElementById("focusNextAction").textContent = "Generate brief";
        document.getElementById("focusFastestPath").textContent = "Report center";
        document.getElementById("focusLead").textContent = `A filing is already stored for ${data.ticker}. The cleanest next move is turning that filing into a readable brief.`;
      } else if (data.availability === "live") {
        document.getElementById("focusNextAction").textContent = "Fetch filing";
        document.getElementById("focusFastestPath").textContent = "Use workflow";
        document.getElementById("focusLead").textContent = `This company supports live import, so the fastest path is pulling the latest filing into the product before you compare or read.`;
      } else {
        document.getElementById("focusNextAction").textContent = "Browse context";
        document.getElementById("focusFastestPath").textContent = "Related companies";
        document.getElementById("focusLead").textContent = "Live import is not connected for this market yet, so this page works best as context and discovery rather than a direct filing workflow.";
      }
    }

    function renderSpotlight(data) {
      const card = document.getElementById("spotlightCard");
      const actions = document.getElementById("spotlightActions");
      const title = card.querySelector("h3");
      const body = card.querySelector(".tiny");
      actions.innerHTML = "";

      if (data.reports && data.reports[0]) {
        const report = data.reports[0];
        title.textContent = report.title;
        body.textContent = report.summary;
        actions.innerHTML = `
          <a class="mini-button primary" href="/report-view/${report.id}">Read brief</a>
          <button type="button" class="mini-button" data-open-pane="briefs">See all briefs</button>
        `;
      } else if (data.filings && data.filings[0]) {
        const filing = data.filings[0];
        title.textContent = `${filing.form_type} is ready to summarize`;
        body.textContent = `A filing dated ${filing.filing_date || "unknown"} is already stored. Generate the brief from Report Center when you are ready.`;
        actions.innerHTML = `<button type="button" class="mini-button primary" data-open-pane="filings">Open Report Center</button>`;
      } else {
        title.textContent = "No brief available yet";
        body.textContent = data.availability === "live"
          ? "Fetch the latest filing first. Once it is imported, this area will become the fastest way into the reading flow."
          : "This company is discoverable today, but live filing operations are not connected for this market yet.";
        actions.innerHTML = data.availability === "live"
          ? `<a class="mini-button primary" href="/workspace?ticker=${encodeURIComponent(data.ticker)}&autofocus=1">Use workspace</a>`
          : "";
      }

      card.querySelectorAll("[data-open-pane]").forEach((button) => {
        button.addEventListener("click", () => {
          switchCenterPane(button.dataset.openPane);
        });
      });
    }

    function renderProfile(data) {
      const grid = document.getElementById("profileGrid");
      const rows = [
        ["Ticker", data.ticker],
        ["Coverage", data.availability === "live" ? "Live filing workflow" : "Catalog only"],
        ["Group", data.group_title || "Standalone"],
        ["Market", data.market || "Not labeled"],
        ["Region", data.region || "Not labeled"],
        ["Category", data.tag || "Not labeled"],
        ["CIK", data.cik || "Not available"]
      ];
      grid.innerHTML = rows.map(([label, value]) => `
        <div class="profile-row">
          <div class="kicker">${label}</div>
          <div>${value}</div>
        </div>
      `).join("");
    }

    function renderMetrics(data) {
      const grid = document.getElementById("metricGrid");
      if (!data.metric_trends || data.metric_trends.length === 0) {
        renderEmpty(grid, "No comparable trend cards are available yet. Fetching a live filing is the next step.");
        return;
      }
      grid.innerHTML = data.metric_trends.slice(0, 4).map((metric) => `
        <div class="metric-card">
          <label>${metric.display_name}</label>
          <strong>${metric.current_value}</strong>
          <span class="metric-subvalue">Prior comparable filing: ${metric.previous_value || "Not available yet"}</span>
          <span class="trend-chip">${metric.change_label}</span>
          <div class="tiny">${metric.note}</div>
        </div>
      `).join("");
    }

    function renderFilings(data) {
      const list = document.getElementById("filingList");
      if (!data.filings || data.filings.length === 0) {
        renderEmpty(list, data.availability === "live"
          ? "No filing has been fetched for this company yet. Fetch the latest filing to populate this page."
          : "This company is already in the discovery catalog, but its native filing source is not connected yet.");
        return;
      }
      const reportByFilingId = new Map((data.reports || []).map((report) => [report.filing_id, report]));
      list.innerHTML = data.filings.map((filing) => {
        const existing = reportByFilingId.get(filing.id);
        return `
          <div class="list-item">
            <div class="row">
              <strong>${filing.form_type}</strong>
              <span class="pill">${filing.status}</span>
            </div>
            <div class="tiny">Filing date ${filing.filing_date || "Unknown"}</div>
            <div class="tiny">Reporting period ${filing.report_date || "Unknown"}</div>
            <div class="button-row">
              <button class="mini-button primary" data-analyze-filing="${filing.id}" data-report-id="${existing ? existing.id : ""}">${existing ? "Read brief" : "Generate brief"}</button>
              <a class="mini-button" href="${filing.filing_url}" target="_blank">Open source</a>
            </div>
          </div>
        `;
      }).join("");

      list.querySelectorAll("[data-analyze-filing]").forEach((button) => {
        button.addEventListener("click", async () => {
          const filingId = button.getAttribute("data-analyze-filing");
          const existingReportId = button.getAttribute("data-report-id");
          try {
            if (existingReportId) {
              setButtonBusy(button, true, "Read brief", "Opening...");
              setMessage(`Opening saved brief for filing ${filingId}.`);
              window.location.assign(`/report-view/${existingReportId}`);
              return;
            }
            setButtonBusy(button, true, "Generate brief", "Generating...");
            const result = await api(`/filings/${filingId}/analyze`, { method: "POST" });
            setMessage(`Generated brief for filing ${filingId}.`);
            await refreshOverview();
            window.location.assign(`/report-view/${result.report_id}`);
          } catch (error) {
            setError(error.message || "Failed to open the brief for this filing");
          } finally {
            setButtonBusy(button, false, existingReportId ? "Read brief" : "Generate brief", existingReportId ? "Opening..." : "Generating...");
          }
        });
      });
    }

    async function renderHistory(data) {
      const list = document.getElementById("historyList");
      if (data.availability !== "live") {
        renderEmpty(list, "Historical SEC selection will become available once this market has native source support.");
        return;
      }

      try {
        const query = new URLSearchParams({ ticker: data.ticker, limit: "8" });
        ["10-Q", "10-K", "20-F", "6-K"].forEach((form) => query.append("form_types", form));
        const items = await api(`/filings/browse?${query.toString()}`);
        if (!items.length) {
          renderEmpty(list, "No recent SEC history is available for this company right now.");
          return;
        }

        const localFilingByAccession = new Map((data.filings || []).map((filing) => [filing.accession_number, filing]));
        const reportByFilingId = new Map((data.reports || []).map((report) => [report.filing_id, report]));
        list.innerHTML = items.map((item) => {
          const localFiling = localFilingByAccession.get(item.accession_number);
          const localReport = localFiling ? reportByFilingId.get(localFiling.id) : null;
          const actionLabel = localReport ? "Read brief" : localFiling ? "Generate brief" : "Import filing";
          return `
            <div class="list-item">
              <div class="row">
                <strong>${item.form_type}</strong>
                <span class="pill">${item.filing_date || "Unknown date"}</span>
              </div>
              <div class="tiny">Reporting period ${item.report_date || "Unknown"}</div>
              <div class="tiny">${localReport ? "A readable brief already exists for this filing." : item.is_imported ? "This filing is already imported and can be summarized now." : "This filing is available to import from recent SEC history."}</div>
              <div class="button-row">
                <button class="mini-button ${localReport ? "" : "warm"}" data-import-accession="${item.accession_number}">${actionLabel}</button>
                <a class="mini-button" href="${item.filing_url}" target="_blank">Open on SEC</a>
              </div>
            </div>
          `;
        }).join("");

        list.querySelectorAll("[data-import-accession]").forEach((button) => {
          button.addEventListener("click", async () => {
            const accession = button.getAttribute("data-import-accession");
            const localFiling = localFilingByAccession.get(accession);
            const localReport = localFiling ? reportByFilingId.get(localFiling.id) : null;
            const idleLabel = button.textContent;
            try {
              setButtonBusy(button, true, idleLabel, "Working...");
              if (localReport) {
                window.location.assign(`/report-view/${localReport.id}`);
                return;
              }
              if (localFiling) {
                const brief = await api(`/filings/${localFiling.id}/analyze`, { method: "POST" });
                setMessage(`Generated a brief for the selected ${localFiling.form_type}.`);
                await refreshOverview();
                window.location.assign(`/report-view/${brief.report_id}`);
                return;
              }
              const query = new URLSearchParams({ ticker: data.ticker, accession_number: accession });
              ["10-Q", "10-K", "20-F", "6-K"].forEach((form) => query.append("form_types", form));
              const result = await api(`/filings/fetch-by-accession?${query.toString()}`, { method: "POST" });
              const brief = await api(`/filings/${result.filing.id}/analyze`, { method: "POST" });
              setMessage(`Imported and opened the ${result.filing.form_type} filed on ${result.filing.filing_date || "an unknown date"} for ${data.ticker}.`);
              await refreshOverview();
              window.location.assign(`/report-view/${brief.report_id}`);
            } catch (error) {
              setError(error.message || "Failed to import the selected historical filing");
            } finally {
              setButtonBusy(button, false, idleLabel, "Working...");
            }
          });
        });
      } catch (error) {
        renderState(list, "We could not load recent SEC history right now. Please try again in a moment.", "error");
      }
    }

    function renderReports(data) {
      const list = document.getElementById("reportList");
      if (!data.reports || data.reports.length === 0) {
        renderEmpty(list, "No brief has been generated for this company yet. Once a filing is fetched, the next step is generating the brief.");
        return;
      }
      list.innerHTML = data.reports.map((report) => `
        <div class="list-item">
          <strong>${report.title}</strong>
          <div class="tiny">${report.summary}</div>
          <div class="button-row">
            <a class="mini-button primary" href="/report-view/${report.id}">Read brief</a>
          </div>
        </div>
      `).join("");
    }

    function renderRelated(data) {
      const grid = document.getElementById("relatedGrid");
      if (!data.related_companies || data.related_companies.length === 0) {
        renderEmpty(grid, "Related companies will appear here when this company belongs to a recommendation group.");
        return;
      }
      grid.innerHTML = data.related_companies.map((company) => `
        <a class="list-item" href="/company/${encodeURIComponent(company.ticker)}" style="text-decoration:none;">
          <strong>${company.name}</strong>
          <div class="tiny">${company.ticker}</div>
          <div class="tiny">${company.region} / ${company.market} / ${company.tag}</div>
        </a>
      `).join("");
    }

    async function refreshOverview() {
      const ticker = companyTicker();
      renderState(document.getElementById("metricGrid"), "Loading company overview...", "loading");
      renderState(document.getElementById("filingList"), "Loading filings...", "loading");
      renderState(document.getElementById("historyList"), "Loading recent SEC history...", "loading");
      renderState(document.getElementById("reportList"), "Loading saved briefs...", "loading");
      renderState(document.getElementById("relatedGrid"), "Loading related companies...", "loading");
      const data = await api(`/companies/${encodeURIComponent(ticker)}/overview`);
      companyOverview = data;
      renderHero(data);
      renderSpotlight(data);
      renderProfile(data);
      renderMetrics(data);
      renderFilings(data);
      await renderHistory(data);
      renderReports(data);
      renderRelated(data);
      wireActions();
      switchCenterPane(activeCenterPane);
    }

    function wireActions() {
      const watchlistBtn = document.getElementById("watchlistBtn");
      const fetchBtn = document.getElementById("fetchBtn");

      if (watchlistBtn) {
        watchlistBtn.addEventListener("click", async () => {
          try {
            setButtonBusy(watchlistBtn, true, "Add to watchlist", "Adding...");
            const result = await api("/companies/watchlist", {
              method: "POST",
              body: JSON.stringify({ ticker: companyOverview.ticker })
            });
            setMessage(`Added to watchlist: ${result.ticker} / ${result.name}`);
            await refreshOverview();
          } catch (error) {
            setError(error.message || "Failed to add the company");
          } finally {
            setButtonBusy(watchlistBtn, false, "Add to watchlist", "Adding...");
          }
        });
      }

      if (fetchBtn) {
        fetchBtn.addEventListener("click", async () => {
          try {
            setButtonBusy(fetchBtn, true, "Fetch latest filing", "Fetching...");
            const query = new URLSearchParams({ ticker: companyOverview.ticker });
            ["10-Q", "10-K", "20-F", "6-K"].forEach((form) => query.append("form_types", form));
            const result = await api(`/filings/fetch?${query.toString()}`, { method: "POST" });
            setMessage(`Fetched the latest ${result.filing.form_type} for ${companyOverview.ticker}.`);
            activeCenterPane = "filings";
            await refreshOverview();
          } catch (error) {
            setError(error.message || "Failed to fetch the filing");
          } finally {
            setButtonBusy(fetchBtn, false, "Fetch latest filing", "Fetching...");
          }
        });
      }
    }

    document.addEventListener("click", (event) => {
      const button = event.target.closest(".center-tab");
      if (!button) return;
      switchCenterPane(button.dataset.pane);
    });

    refreshOverview().catch((error) => {
      document.getElementById("companyTitle").textContent = "Company not found";
      document.getElementById("companyDescription").textContent = "This company is not available in the current catalog or local database yet.";
      setError(error.message || "Failed to load the company page");
      renderState(document.getElementById("metricGrid"), "This company overview could not be loaded right now.", "error");
    });
  </script>
</body>
</html>
"""


REPORT_READER_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Reader View | AI Earnings Reader</title>
  <meta name="description" content="Read a structured earnings brief with key signals, clear sections, and source context instead of a raw filing dump." />
  <meta name="theme-color" content="#0e6d62" />
  <meta property="og:title" content="Reader View | AI Earnings Reader" />
  <meta property="og:description" content="Read a structured earnings brief with key signals, clean hierarchy, and source context." />
  <meta property="og:type" content="article" />
  <meta name="twitter:card" content="summary" />
  <meta name="twitter:title" content="Reader View | AI Earnings Reader" />
  <meta name="twitter:description" content="Read a structured earnings brief with key signals, clean hierarchy, and source context." />
  <link rel="icon" href="data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='18' fill='%230e6d62'/><text x='50%' y='56%' dominant-baseline='middle' text-anchor='middle' font-family='Segoe UI, Arial, sans-serif' font-size='28' font-weight='700' fill='white'>AI</text></svg>" />
  <link rel="manifest" href="/site.webmanifest" />
  <style>
    :root {
      --bg: #f6f0e5;
      --panel: rgba(255, 252, 247, 0.96);
      --line: rgba(70, 54, 34, 0.10);
      --text: #1f1711;
      --muted: #6d5a49;
      --accent: #0e6d62;
      --accent-soft: rgba(14, 109, 98, 0.08);
      --secondary-soft: rgba(29, 56, 91, 0.08);
      --warm-soft: rgba(225, 124, 70, 0.10);
      --shadow: 0 24px 64px rgba(47, 31, 18, 0.12);
      --radius: 28px;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", sans-serif;
      color: var(--text);
      background:
        radial-gradient(circle at top left, rgba(222, 121, 66, 0.16), transparent 28%),
        radial-gradient(circle at 82% 14%, rgba(14, 109, 98, 0.10), transparent 24%),
        linear-gradient(180deg, #fcfaf6 0%, var(--bg) 100%);
    }
    .page {
      max-width: 1160px;
      margin: 0 auto;
      padding: 24px;
      display: grid;
      gap: 20px;
    }
    .nav, .hero, .card {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
    }
    .nav {
      padding: 16px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }
    .brand {
      font-weight: 700;
    }
    .nav-links, .row, .meta, .button-row {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }
    .nav a {
      text-decoration: none;
      color: var(--muted);
      font-weight: 700;
    }
    .journey {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }
    .journey-step {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 9px 12px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.72);
      border: 1px solid rgba(70, 54, 34, 0.08);
      color: var(--muted);
      font-size: 13px;
      font-weight: 700;
    }
    .journey-step.active {
      color: var(--accent);
      background: var(--accent-soft);
      border-color: rgba(14, 109, 98, 0.14);
    }
    .journey-no {
      width: 22px;
      height: 22px;
      border-radius: 999px;
      display: grid;
      place-items: center;
      background: rgba(29, 56, 91, 0.08);
      color: #1d385b;
      font-size: 12px;
      font-weight: 800;
    }
    .journey-step.active .journey-no {
      background: white;
      color: var(--accent);
    }
    .hero {
      padding: 30px;
      display: grid;
      gap: 18px;
    }
    .eyebrow, .kicker {
      color: var(--accent);
      font-size: 12px;
      font-weight: 800;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }
    h1, h2, h3 {
      margin: 0;
      letter-spacing: -0.03em;
    }
    h1 {
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(38px, 5vw, 60px);
      line-height: 0.96;
      max-width: 940px;
    }
    h2 {
      font-size: 24px;
    }
    p, .muted {
      margin: 0;
      color: var(--muted);
      line-height: 1.7;
    }
    .pill, .button {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 9px 12px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: 700;
      text-decoration: none;
      border: 0;
    }
    .pill {
      color: #1d385b;
      background: var(--secondary-soft);
    }
    .button {
      color: var(--accent);
      background: var(--accent-soft);
    }
    .lead {
      font-family: Georgia, "Times New Roman", serif;
      font-size: 30px;
      line-height: 1.58;
      letter-spacing: -0.02em;
      color: #2a1f16;
      max-width: 900px;
    }
    .signal-grid,
    .overview-grid,
    .context-grid {
      display: grid;
      gap: 14px;
    }
    .signal-grid {
      grid-template-columns: repeat(3, minmax(0, 1fr));
    }
    .overview-layout {
      display: grid;
      grid-template-columns: minmax(0, 1fr) 300px;
      gap: 20px;
      align-items: start;
    }
    .overview-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .context-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .signal-card,
    .overview-card,
    .context-card,
    .section-card,
    .source-card,
    .excerpt-card {
      border-radius: 22px;
      border: 1px solid rgba(70, 54, 34, 0.08);
      background: rgba(255, 255, 255, 0.78);
    }
    .signal-card,
    .overview-card,
    .context-card,
    .source-card {
      padding: 18px;
    }
    .signal-card.positive {
      background: rgba(14, 109, 98, 0.08);
      border-color: rgba(14, 109, 98, 0.18);
    }
    .signal-card.caution {
      background: var(--warm-soft);
      border-color: rgba(225, 124, 70, 0.18);
    }
    .signal-card label,
    .overview-card label,
    .context-item label {
      display: block;
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-bottom: 8px;
    }
    .signal-card strong,
    .overview-card strong {
      display: block;
      font-size: 26px;
      letter-spacing: -0.04em;
      margin-bottom: 6px;
    }
    .reader-summary {
      padding: 18px;
      border-radius: 22px;
      border: 1px solid rgba(70, 54, 34, 0.08);
      background: rgba(255, 255, 255, 0.80);
      display: grid;
      gap: 16px;
    }
    .reader-summary-grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
    }
    .reader-summary-item {
      padding: 14px;
      border-radius: 18px;
      border: 1px solid rgba(70, 54, 34, 0.08);
      background: rgba(255, 255, 255, 0.82);
      display: grid;
      gap: 6px;
    }
    .reader-summary-item label {
      display: block;
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .reader-summary-item strong {
      display: block;
      font-size: 22px;
      letter-spacing: -0.03em;
    }
    .section-stack {
      display: grid;
      gap: 16px;
    }
    .section-card {
      padding: 22px;
      display: grid;
      gap: 12px;
    }
    .section-content {
      color: #34261a;
      line-height: 1.85;
      font-size: 16px;
    }
    .section-content p {
      margin: 0 0 12px;
    }
    .section-content ul {
      margin: 0;
      padding-left: 20px;
    }
    .section-content li {
      margin: 0 0 10px;
    }
    .excerpt-card {
      padding: 0;
      overflow: hidden;
    }
    .excerpt-card summary {
      cursor: pointer;
      padding: 20px 22px;
      font-weight: 700;
      font-size: 18px;
      list-style: none;
    }
    .excerpt-card summary::-webkit-details-marker {
      display: none;
    }
    .excerpt-text {
      padding: 0 22px 22px;
      white-space: pre-wrap;
      line-height: 1.9;
      color: #302318;
      font-size: 15px;
    }
    .state-card {
      padding: 20px 22px;
      border-radius: 22px;
      border: 1px dashed rgba(70, 54, 34, 0.12);
      background: rgba(255, 255, 255, 0.60);
      color: var(--muted);
      line-height: 1.7;
    }
    .state-card.loading {
      border-style: solid;
      border-color: rgba(29, 56, 91, 0.10);
      background: rgba(29, 56, 91, 0.05);
      color: #1d385b;
    }
    .state-card.error {
      border-style: solid;
      border-color: rgba(209, 72, 54, 0.12);
      background: rgba(209, 72, 54, 0.08);
      color: #7a2219;
    }
    @media (max-width: 920px) {
      .signal-grid,
      .overview-layout,
      .overview-grid,
      .context-grid,
      .reader-summary-grid {
        grid-template-columns: 1fr;
      }
      .hero {
        padding: 22px;
      }
    }
  </style>
</head>
<body>
  <main class="page">
    <nav class="nav">
      <div class="brand">AI Earnings Reader</div>
      <div class="nav-links">
        <a href="/discover">Discover</a>
        <a href="/workspace">Workspace</a>
      </div>
    </nav>

    <div class="journey">
      <div class="journey-step"><span class="journey-no">1</span>Discover</div>
      <div class="journey-step"><span class="journey-no">2</span>Choose company</div>
      <div class="journey-step"><span class="journey-no">3</span>Fetch filing</div>
      <div class="journey-step active"><span class="journey-no">4</span>Read brief</div>
    </div>

    <div class="next-step">
      <strong>Next step</strong>
      <div id="readerNextStep" class="muted">After this first read, return to the company page for more filing history or open the workspace if you want to fetch a newer disclosure.</div>
    </div>

    <section class="hero">
      <div class="eyebrow">Reader view</div>
      <h1 id="title">Loading brief...</h1>
      <div id="meta" class="meta"></div>
      <div id="summary" class="lead">Loading the brief...</div>
      <div id="heroActions" class="button-row"></div>
    </section>

    <section class="reader-summary">
      <div class="row">
        <div>
          <div class="kicker">Reading frame</div>
          <h2>How to use this brief</h2>
        </div>
      </div>
      <div class="reader-summary-grid">
        <div class="reader-summary-item">
          <label>Best first action</label>
          <strong id="readerAction">Loading...</strong>
        </div>
        <div class="reader-summary-item">
          <label>Document type</label>
          <strong id="readerFormType">Loading...</strong>
        </div>
        <div class="reader-summary-item">
          <label>Best follow-up</label>
          <strong id="readerFollowUp">Loading...</strong>
        </div>
      </div>
    </section>

    <section id="signals" class="signal-grid"></section>

    <section class="overview-layout">
      <div class="card">
        <div class="row">
          <div>
            <div class="kicker">Key numbers</div>
            <h2>What matters first</h2>
          </div>
        </div>
        <div id="overview" class="overview-grid"></div>
      </div>

      <aside id="sourceContext" class="source-card" style="display:none;"></aside>
    </section>

    <section class="card">
      <div>
        <div class="kicker">Narrative</div>
        <h2>Read the brief</h2>
      </div>
      <div id="sections" class="section-stack"></div>
    </section>

    <details id="excerpt" class="excerpt-card" style="display:none;">
      <summary>Open source excerpt</summary>
      <div id="excerptText" class="excerpt-text"></div>
    </details>

    <footer class="product-footer">
      <div class="muted">Reader view turns filing analysis into a clearer narrative, then points users back to company context or the workflow when they want a deeper pass.</div>
      <div class="footer-links">
        <a class="footer-link" href="/discover">Discover</a>
        <a class="footer-link" href="/workspace">Workflow</a>
        <a class="footer-link" href="/health">Health</a>
      </div>
    </footer>
  </main>

  <script>
    function escapeHtml(text) {
      return String(text)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
    }

    function renderSectionContent(section) {
      let html = "";
      (section.paragraphs || []).forEach((paragraph) => {
        html += `<p>${escapeHtml(paragraph)}</p>`;
      });
      if (section.bullets && section.bullets.length > 0) {
        html += "<ul>";
        section.bullets.forEach((bullet) => {
          html += `<li>${escapeHtml(bullet)}</li>`;
        });
        html += "</ul>";
      }
      return html || "<p>No notes yet.</p>";
    }

    function renderReaderState(text, tone = "loading") {
      document.getElementById("signals").innerHTML = "";
      document.getElementById("overview").innerHTML = `<div class="state-card ${tone}">${text}</div>`;
      document.getElementById("sections").innerHTML = "";
      document.getElementById("sourceContext").style.display = "none";
      document.getElementById("excerpt").style.display = "none";
    }

    function renderSignals(report) {
      const signals = document.getElementById("signals");
      if (!report.signals || report.signals.length === 0) {
        signals.innerHTML = "";
        return;
      }
      signals.innerHTML = "";
      report.signals.forEach((signal) => {
        const card = document.createElement("div");
        card.className = `signal-card ${signal.tone || "neutral"}`;
        card.innerHTML = `
          <label>${escapeHtml(signal.label)}</label>
          <strong>${escapeHtml(signal.value)}</strong>
          <div class="muted">${escapeHtml(signal.note)}</div>
        `;
        signals.appendChild(card);
      });
    }

    function renderOverview(report) {
      const overview = document.getElementById("overview");
      overview.innerHTML = "";
      (report.cards || []).forEach((cardData) => {
        const card = document.createElement("div");
        card.className = "overview-card";
        card.innerHTML = `
          <label>${escapeHtml(cardData.title)}</label>
          <strong>${escapeHtml(cardData.value)}</strong>
          <div class="muted">${escapeHtml(cardData.note)}</div>
        `;
        overview.appendChild(card);
      });
      if (!report.cards || report.cards.length === 0) {
        overview.innerHTML = '<div class="context-card"><div class="muted">Key figures are not available for this brief yet.</div></div>';
      }
    }

    function renderContext(report) {
      const sourceContext = document.getElementById("sourceContext");
      if (!report.source_context) {
        sourceContext.style.display = "none";
        return;
      }
      sourceContext.style.display = "grid";
      sourceContext.innerHTML = `
        <div>
          <div class="kicker">Source context</div>
          <h2>Where this comes from</h2>
        </div>
        <div class="context-grid">
          <div class="context-item">
            <label>Company</label>
            <div>${escapeHtml(report.source_context.company)} (${escapeHtml(report.source_context.ticker)})</div>
          </div>
          <div class="context-item">
            <label>Form type</label>
            <div>${escapeHtml(report.source_context.form_type)}</div>
          </div>
          <div class="context-item">
            <label>Filing date</label>
            <div>${escapeHtml(report.source_context.filing_date || "Not disclosed")}</div>
          </div>
          <div class="context-item">
            <label>Reporting period</label>
            <div>${escapeHtml(report.source_context.report_date || "Not disclosed")}</div>
          </div>
          <div class="context-item">
            <label>Metrics found</label>
            <div>${escapeHtml(String(report.source_context.metrics_count))}</div>
          </div>
          <div class="context-item">
            <label>Comparison basis</label>
            <div>${escapeHtml(report.source_context.comparison_basis)}</div>
          </div>
        </div>
        <div class="button-row">
          <a class="button" href="${escapeHtml(report.source_context.filing_url)}" target="_blank">Open original filing</a>
        </div>
      `;
    }

    function renderSections(report) {
      const sectionsEl = document.getElementById("sections");
      sectionsEl.innerHTML = "";
      (report.sections || []).forEach((section) => {
        const card = document.createElement("section");
        card.className = "section-card";
        card.innerHTML = `
          <div class="kicker">${escapeHtml(section.title)}</div>
          <div class="section-content">${renderSectionContent(section)}</div>
        `;
        sectionsEl.appendChild(card);
      });
      if (!report.sections || report.sections.length === 0) {
        sectionsEl.innerHTML = '<div class="section-card"><div class="muted">No narrative sections are available for this brief yet.</div></div>';
      }
    }

    function renderExcerpt(report) {
      const excerptEl = document.getElementById("excerpt");
      const excerptTextEl = document.getElementById("excerptText");
      if (report.excerpt) {
        excerptEl.style.display = "block";
        excerptTextEl.textContent = report.excerpt;
      } else {
        excerptEl.style.display = "none";
      }
    }

    async function loadReport() {
      const reportId = window.location.pathname.split("/").pop();
      renderReaderState("Loading reader view...");
      const response = await fetch(`/reports/${reportId}/reader`);
      if (!response.ok) {
        document.getElementById("title").textContent = "Brief not found";
        document.getElementById("summary").textContent = "This report is not available right now.";
        renderReaderState("This brief could not be loaded right now.", "error");
        return;
      }

      const report = await response.json();
      document.title = `${report.title} | AI Earnings Reader`;
      document.getElementById("title").textContent = report.title;
      document.getElementById("summary").textContent = report.summary;
      document.getElementById("meta").innerHTML = `
        <span class="pill">Report #${report.id}</span>
        <span class="pill">${report.ticker} / ${report.form_type}</span>
        <span class="pill">${new Date(report.created_at).toLocaleString("en-US")}</span>
      `;
      document.getElementById("heroActions").innerHTML = `
        <a class="button" href="/company/${encodeURIComponent(report.ticker)}">View company</a>
        <a class="button" href="/workspace?ticker=${encodeURIComponent(report.ticker)}&autofocus=1">Use workflow</a>
      `;
      const readerNextStep = document.getElementById("readerNextStep");
      readerNextStep.textContent = report.source_context
        ? `You have finished the quick read for ${report.ticker}. Next, use the company page for filing history or reopen the workspace if you want to fetch another ${report.source_context.form_type} or a newer disclosure.`
        : `You have finished the quick read for ${report.ticker}. Next, move back to the company page for context or to the workspace for more filings.`;
      document.getElementById("readerAction").textContent = "Read summary first";
      document.getElementById("readerFormType").textContent = report.form_type || "Not labeled";
      document.getElementById("readerFollowUp").textContent = report.source_context ? "Compare periods" : "Open company";

      renderSignals(report);
      renderOverview(report);
      renderContext(report);
      renderSections(report);
      renderExcerpt(report);
    }

    loadReport();
  </script>
</body>
</html>
"""

LANDING_PAGE = _normalize_page(LANDING_PAGE)
WORKSPACE_PAGE = _normalize_page(WORKSPACE_PAGE)
DISCOVER_PAGE = _normalize_page(DISCOVER_PAGE)
COMPANY_PAGE = _normalize_page(COMPANY_PAGE)
REPORT_READER_PAGE = _normalize_page(REPORT_READER_PAGE)


@router.get("/", response_class=HTMLResponse)
def landing() -> HTMLResponse:
    return HTMLResponse(LANDING_PAGE)


@router.get("/site.webmanifest")
def site_webmanifest() -> JSONResponse:
    return JSONResponse(SITE_MANIFEST)


@router.get("/workspace", response_class=HTMLResponse)
def workspace() -> HTMLResponse:
    return HTMLResponse(WORKSPACE_PAGE)


@router.get("/discover", response_class=HTMLResponse)
def discover() -> HTMLResponse:
    return HTMLResponse(DISCOVER_PAGE)


@router.get("/company/{ticker}", response_class=HTMLResponse)
def company_page(ticker: str) -> HTMLResponse:
    return HTMLResponse(COMPANY_PAGE)


@router.get("/app", include_in_schema=False)
def app_redirect() -> RedirectResponse:
    return RedirectResponse(url="/workspace", status_code=307)


@router.get("/report-view/{report_id}", response_class=HTMLResponse)
def report_view(report_id: int) -> HTMLResponse:
    return HTMLResponse(REPORT_READER_PAGE)
