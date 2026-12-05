# SEO URL contract (Phase 2 candidate)

## Contract
- Production origin remains `https://ahmadrastibarzoki.ir`; HTML pages use directory output and a trailing slash. Root remains `/`.
- Canonical, hreflang, Open Graph URL, sitemap entries, article and breadcrumb URLs, navigation and internal article links target the same page form.
- Preserve external URLs, fragments, asset/download paths, RSS/sitemap/robots file paths and existing RSS item GUIDs. RSS item links use the new canonical path; GUIDs retain the old URL to avoid duplicate items in readers.
- Preview builds are not the authority for production redirects. GitHub Pages serves the production domain; the existing Cloudflare branch-preview mechanism may produce a separate preview.

## Release gate (owner approval required)
1. Verify the candidate build and existing workflows, including `tests/seo-audit/check_build.py` and both language archives. Confirm the full candidate sitemap resolves to actual index.html files; inspect canonical, reciprocal hreflang, article schema, language switcher, navigation active states, RSS links/GUIDs, assets and downloads.
2. On the candidate preview, test both languages and both themes; use Axe on primary buttons and current pagination. Check visual parity and the Phase 1 Lighthouse targets. Use a fresh browser profile with Analytics requests blocked for automated tests; do not generate synthetic production events.
3. Before releasing, validate response headers and redirect chains on the real host from an independent network: HTTP and HTTPS, apex and www, slash and no-slash, all current sitemap routes and archive routes. Record status and Location, TLS validity, final URL and canonical. Do not equate final URL extraction with an actual redirect status check.
4. HTTPS enforcement is a separate owner-approved hosting change. Inspect GitHub Pages Settings > Pages, certificate status, custom domain and current Enforce HTTPS. If the certificate and DNS are ready, enable Enforce HTTPS at the actual production host; do not alter Cloudflare DNS/proxy/redirect rules blindly. Verify redirects without loops and all important resources. Do not merge this PR if routing cannot support the chosen canonical contract.
5. After approved merge, verify the production deploy SHA, fresh HTML metadata and sitemap, old inbound paths, unknown-route 404, RSS and downloads. Then perform read-only Google URL Inspection on the canonical destinations and monitor actual GA4 landing page paths. Submit a sitemap or request indexing only with separate authorization. Search engine recrawl is asynchronous; indexing is not guaranteed by this change.

## Rollback
If the released URL contract causes a material regression, prepare a revert PR for the Phase 2 merge commit and verify deployment. Hosting settings are a separate change and must be recorded and reverted separately if necessary. No hosting or analytics settings are changed by this code candidate.
