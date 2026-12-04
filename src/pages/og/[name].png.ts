import type { APIRoute, GetStaticPaths } from 'astro';
import { readdir } from 'node:fs/promises';
import { resolve } from 'node:path';
import sharp from 'sharp';

export const prerender = true;
const directory = resolve('public/images');

// Only local, version-controlled diagrams are accepted. No remote image fetch.
export const getStaticPaths: GetStaticPaths = async () =>
  (await readdir(directory))
    .filter(name => /^[a-z0-9-]+\.svg$/.test(name))
    .sort()
    .map(file => ({ params: { name: file.slice(0, -4) }, props: { file } }));

export const GET: APIRoute = async ({ props }) => {
  const file = String(props.file);
  if (!/^[a-z0-9-]+\.svg$/.test(file)) throw new Error('Invalid local diagram');
  const png = await sharp(resolve(directory, file), { density: 96 })
    .resize(1200, 630, { fit: 'contain', background: '#081827' })
    .flatten({ background: '#081827' })
    .png({ compressionLevel: 9 })
    .toBuffer();
  return new Response(new Uint8Array(png), { headers: { 'Content-Type': 'image/png' } });
};
