/** Canonical contract for HTML page routes only; never use for assets or feed files. */
export function pagePath(path: string): string {
  return path.endsWith('/') ? path : `${path}/`;
}

export function pageUrl(path: string, site: URL | string | undefined): URL {
  const url = new URL(path, site);
  url.pathname = pagePath(url.pathname);
  return url;
}
