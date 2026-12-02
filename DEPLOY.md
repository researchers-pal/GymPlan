# Deploying Solid Core 90

Upload **everything inside the `deploy/` folder** to the root of any static web host. No server code or database is needed.

| File | What it does |
|---|---|
| `index.html` | The whole app: plan, trainer, animations, styles |
| `manifest.webmanifest` | Lets phones install it as an app ("Add to Home Screen") |
| `sw.js` | Offline support, so the trainer works with no signal in the gym |
| `icon.svg`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` | App icons |
| `apple-touch-icon.png` | iPhone home-screen icon |
| `web.config` | Only needed on Windows/IIS hosting (for example SmarterASP.NET). Other hosts ignore it |

## Requirements

- **HTTPS.** Offline mode and "install as app" only work over `https://` (or `localhost`).
- Put the files in the site root, or in a subfolder. All paths are relative, so both work.

## Where to host

- **SmarterASP.NET / IIS:** upload the files with FTP or the File Manager. Keep `web.config`.
- **Netlify:** drag the `deploy` folder onto app.netlify.com/drop.
- **GitHub Pages:** push the files to a repo and turn on Pages for the root folder.
- **Cloudflare Pages / Vercel:** create a static site with `deploy` as the output folder and no build command.

## Install on your phone

Open the site in Safari (iPhone) or Chrome (Android), then tap **Share → Add to Home Screen** or **Install app**.

## Saving progress on the deployed site

The deployed copy saves progress **in that phone's browser**. It does not sync to your claude.ai account. To move progress or keep a backup, use **Save progress file** and **Load progress file** on the home screen.

## After changing the app

Edit `index.html` in the project root, then rebuild:

```bash
python3 build_deploy.py
```

Upload the new `deploy/` files. The service worker's version changes on every build, so phones pick up the update on their next visit.
