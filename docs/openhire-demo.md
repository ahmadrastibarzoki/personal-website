# OpenHire portfolio demonstration

## Decision and scope

OpenHire v5.0.0 is a **local-only** Python reference implementation. The source security policy explicitly requires production hardening before public exposure. The existing public Astro/GitHub Pages website can serve a browser simulation without new hosting, accounts, API, database or credentials. The simulation is an independent representation, not a deployment of OpenHire's FastAPI code. The source repository is unchanged. No organizational systems or data are connected.

## Trust boundaries

- Bilingual case study pages at /projects/openhire/ and /fa/projects/openhire/. BaseLayout retains existing metadata, consent, design and trailing-slash URL contract; sitemap gains the paired routes.
- Demo HTML is bundled as iframe srcdoc, not a separately navigable same-origin HTML asset. Sandbox allows scripts only; no same-origin, forms, popups, downloads or top navigation. A build-computed CSP script hash authorizes only the fixed demo script. Default and connect sources denied; forms denied; inline CSS only. No child analytics, external assets, cookies, local/session storage, postMessage or backend calls. Existing parent website consent policy remains unchanged.
- Names, example.test emails, reference IDs, fictional roles and optional introductions are generated from fixed demo values. Search input is ephemeral and rendered only via textContent. A maximum of 30 records per instance; reset restores five original stages and simulated sign-out. Reload or opening a new tab creates separate memory. No real credentials requested. Login is simulation, not security authentication. Visitors should not enter personal data, even in search.
- This is not a production security certification. The iframe is one component of an existing site, not a new server security boundary. Do not copy real applicant data or expose source backend. A real public backend would require a separate threat model, security review, operational controls and explicit approval.
- Source CSV export and real Swagger UI are intentionally not implemented in the browser demo. The case study includes exact V5 API routes and pinned README documentation; Swagger UI is available only in the local backend. Links to five actual releases and the verified CI run distinguish source tests from demo tests.
- Uses site design tokens; demo has its own theme switch, default follows system preference. Native fonts in iframe to avoid external loads.

## Acceptance

1. Existing SEO regression (canonical, hreflang, sitemap, metadata, generated PNG, existing analytics and download contract).
2. Chromium browser CI: EN/FA x desktop/mobile; initial data; submit with consent, enter/exit simulated admin, search/filter/stage update, reset and reload, separate tab isolation, responsive scroll width, no mutating network requests, CSP hash verification and blocked parent/storage/fetch.
3. Preview direct read and visual review prior to owner-approved production release. No claims of visual acceptance unless screenshots/render reviewed. SEO/GEO measurements remain pending real search recrawl; no fake rating or citation.
4. Production only after owner approves exact branch and gates. Existing Pages deploy; rollback via revert, not infrastructure changes.

Source verification: OpenHire main 568c0c5141d3c3b63e83d879840c5ca06fbc65c4; five published tags; source CI run 47654091010 at commit 8f867a80cb90bba790ab022823fc4d2524b1b70a reported 13 passed, one warning, PostgreSQL service healthy. This is separate from the new website browser tests.
