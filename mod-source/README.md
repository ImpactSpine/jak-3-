# OpenGOAL Launcher Mod Source draft

This is a **draft catalog**, not a live Mod Source URL. It deliberately contains no release versions yet and must not be added to OpenGOAL Launcher until a real, tested Jak 3 mod archive exists.

Do not add an `externalLink` field. In the official Launcher, that field routes the card to an external browser link. A normal mod card requires at least one compatible version with a platform archive URL; selecting it opens the Launcher's own mod flow, and after installation the installed mod has its dedicated page.

Validate draft metadata:

```bash
python tools/validate_launcher_catalog.py
```

Release gate (expected to fail until the archive is built and published):

```bash
python tools/validate_launcher_catalog.py --release
```

Only after a real Windows Jak 3 archive is published and clean-installed should its release URL be added to `index.json`, the release validator pass, and the raw JSON URL be added under Launcher Settings → Mods.
