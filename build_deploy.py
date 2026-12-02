#!/usr/bin/env python3
"""Build a standalone, deployable copy of Solid Core 90 into ./deploy.

Run after every change to index.html:
    python3 build_deploy.py
Then upload everything inside ./deploy to any static web host.
"""
import hashlib
import json
import pathlib
import shutil

from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "index.html"
OUT = ROOT / "deploy"

ACCENT = (207, 84, 20)  # matches the page's light-theme accent
WHITE = (255, 255, 255)


def page(src: str) -> str:
    marker = '<div id="app"></div>'
    head, body = src.split(marker, 1)
    head = "\n".join(l for l in head.splitlines() if 'name="claude:' not in l)
    sw = """
<script>
if ('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) {
  window.addEventListener('load', function () {
    navigator.serviceWorker.register('sw.js').catch(function () {});
  });
}
</script>"""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#f1f3f6">
<meta name="description" content="90-day calisthenics plan with a built-in 90-minute personal trainer.">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Solid Core 90">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<link rel="icon" href="icon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<style>
:root{{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}}
body{{margin:0;font:14px system-ui,-apple-system,sans-serif}}
img{{max-width:100%}}
[hidden]{{display:none!important}}
</style>
{head.strip()}
</head>
<body>
{marker}{body.rstrip()}
{sw}
</body>
</html>
"""


def icon_png(size: int, path: pathlib.Path, pad: float = 0.0) -> None:
    s = 4  # draw large, then downsample for smooth edges
    big = size * s
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    inset = int(big * pad)
    radius = int(big * 0.22) if pad == 0 else 0
    d.rounded_rectangle([inset, inset, big - inset, big - inset], radius=radius, fill=ACCENT)
    k = big / 512
    w = int(34 * k)

    def seg(a, b):
        a = (a[0] * k, a[1] * k)
        b = (b[0] * k, b[1] * k)
        d.line([a, b], fill=WHITE, width=w)
        for x, y in (a, b):
            d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=WHITE)

    # A person holding a push-up plank.
    seg((112, 330), (252, 282))   # legs
    seg((252, 282), (352, 246))   # torso
    seg((352, 246), (360, 340))   # arm
    hx, hy, hr = 392 * k, 222 * k, 34 * k
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=WHITE)
    d.rounded_rectangle([90 * k, 362 * k, 422 * k, 376 * k], radius=int(7 * k), fill=(255, 255, 255, 150))
    img.resize((size, size), Image.LANCZOS).save(path)


ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
<rect width="512" height="512" rx="112" fill="#cf5414"/>
<g stroke="#fff" stroke-width="34" stroke-linecap="round" stroke-linejoin="round" fill="none">
<path d="M112 330 252 282 352 246 360 340"/>
</g>
<circle cx="392" cy="222" r="34" fill="#fff"/>
<rect x="90" y="362" width="332" height="14" rx="7" fill="#fff" fill-opacity=".6"/>
</svg>
"""

WEB_CONFIG = """<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <system.webServer>
    <staticContent>
      <remove fileExtension=".webmanifest" />
      <mimeMap fileExtension=".webmanifest" mimeType="application/manifest+json" />
      <remove fileExtension=".json" />
      <mimeMap fileExtension=".json" mimeType="application/json" />
      <remove fileExtension=".svg" />
      <mimeMap fileExtension=".svg" mimeType="image/svg+xml" />
    </staticContent>
    <defaultDocument>
      <files>
        <clear />
        <add value="index.html" />
      </files>
    </defaultDocument>
  </system.webServer>
  <location path="sw.js">
    <system.webServer>
      <httpProtocol>
        <customHeaders>
          <add name="Cache-Control" value="no-cache" />
        </customHeaders>
      </httpProtocol>
    </system.webServer>
  </location>
</configuration>
"""


def service_worker(version: str) -> str:
    return f"""// Offline support: the trainer keeps working with no signal in the gym.
const CACHE = 'sc90-{version}';
const CORE = ['./', './index.html', './manifest.webmanifest', './icon.svg', './icon-192.png', './icon-512.png', './apple-touch-icon.png'];

self.addEventListener('install', e => {{
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
}});

self.addEventListener('activate', e => {{
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
}});

self.addEventListener('fetch', e => {{
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  if (e.request.mode === 'navigate') {{
    // Fresh page when online, cached page when offline.
    e.respondWith(fetch(e.request).then(r => {{
      const copy = r.clone();
      caches.open(CACHE).then(c => c.put('./index.html', copy));
      return r;
    }}).catch(() => caches.match('./index.html')));
    return;
  }}
  const cacheable = url.origin === location.origin || /(^|\\.)fonts\\.(googleapis|gstatic)\\.com$/.test(url.hostname);
  e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request).then(r => {{
    if (r.ok && cacheable) {{ const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); }}
    return r;
  }})));
}});
"""


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    html = page(src)
    version = hashlib.sha1(html.encode()).hexdigest()[:10]

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    (OUT / "index.html").write_text(html, encoding="utf-8")
    (OUT / "sw.js").write_text(service_worker(version), encoding="utf-8")
    (OUT / "icon.svg").write_text(ICON_SVG, encoding="utf-8")
    (OUT / "web.config").write_text(WEB_CONFIG, encoding="utf-8")
    icon_png(192, OUT / "icon-192.png")
    icon_png(512, OUT / "icon-512.png")
    icon_png(512, OUT / "icon-maskable-512.png", pad=0.0001)
    icon_png(180, OUT / "apple-touch-icon.png", pad=0.0001)
    manifest = {
        "name": "Solid Core 90",
        "short_name": "Solid Core 90",
        "description": "90-day calisthenics plan with a built-in 90-minute personal trainer.",
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "orientation": "portrait",
        "background_color": "#f1f3f6",
        "theme_color": "#f1f3f6",
        "icons": [
            {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            {"src": "icon.svg", "sizes": "any", "type": "image/svg+xml"},
        ],
    }
    (OUT / "manifest.webmanifest").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    for f in sorted(OUT.iterdir()):
        print(f"{f.name:28} {f.stat().st_size:>8} bytes")


if __name__ == "__main__":
    main()
