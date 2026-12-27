# Lean TV · Sprint 01

Personal C6K customization, based on upstream CleanYourTV. The upstream launcher and debloat tools are unchanged. Do not run the installer against a real TV during Sprint 01.

## Preview (not the Android launcher)
Open `preview/index.html` on your Mac. Use arrow keys, Enter, Escape, or a mouse. The smart-home data and app opening are simulated; the preview is offline. No real television or Home Assistant is contacted.

## Native theme
Theme configuration targets seven favorites: Plex, HBO Max, Disney+, YouTube, Netflix, Flow and PS5 on HDMI 1. The seventh slot is intentionally empty until the physical TCL input can be identified. After that, supply its exact input ID to the generator. The installed apps supply their own art; package IDs must be verified on the actual TV. This configuration is based on the upstream documented theme keys.

Install Pillow in an isolated Python environment (or use a Python environment where it is already installed).

```sh
python3 lean-tv/prepare_theme.py --mode art --output ~/LeanTV-art
python3 lean-tv/prepare_theme.py --mode family --family ~/PrivateFamilyAlbum --output ~/LeanTV-family
python3 lean-tv/prepare_theme.py --mode mixed --family ~/PrivateFamilyAlbum --output ~/LeanTV-mixed --interval 30
```

A family folder may be a read-only mounted network share. Originals are not edited; copies are resized and metadata removed. Output must be outside this Git repo and must not exist already. Generated photos are private and must never be committed. Artwork is the upstream CC0 Glass Gallery set; see `themes/glass-gallery/CREDITS.md`. Uploading a generated theme to the television is a separate, later step; do not run `theme.sh` yet. Mode switching currently happens by generating/selecting a new theme, not a native on-TV picker.

## Acceptance tests, not yet run on a real TV
- Android SDK 34 emulator: build from source; install the APK as an ordinary app, do not disable stock launcher. Validate D-pad, clock, layout, themes, artwork and family rotation. Streaming DRM/real HDMI cannot be verified on emulator.
- TCL 65C6K: record firmware/package baseline and confirm actual HDMI 1 input ID, app IDs and source naming. Test AirPlay, Chromecast, Flow, Plex, Netflix, HBO/Disney, HDMI and PS5 VRR/4K120, audio, settings, update and stock-home fallback. No change to firmware or DRM.
- HA: add a dedicated restricted local integration in Sprint 02; no admin token, HTTP bearer token or real sensor values in preview. Native launcher does not require Internet permission.
- Keep ADB disabled after approved device changes. No optional accessibility or secure-settings grants without a demonstrated need.
