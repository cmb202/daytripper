# Daytripper

Personal itinerary and travel guide generator. Uses Natural Earth and OSM for private non-commercial purposes. Cited information on history, food, culture, and society.

A phone reader for Daytripper guides, served by GitHub Pages. No build step and no logins.

- `index.html`, `sw.js`, `manifest.webmanifest`, `icon-*.png` – the app, offline support and Home Screen icon
- `guides.json` – the list of guides: `{"slug", "title", "short", "sub"}`
- `guides/PLACE.md` – the guide text
- `maps/PLACE.stops.json` – pins: `{"id", "group", "name", "note", "lat", "lon", "addr", "home", "src"}`. `home: true` marks stops the map opens on; `src` is where the position came from; a stop with only `addr` is listed with directions but has no pin
- `maps/PLACE.base.json` – the simple offline map, made by `tools/make_map.py`
- `vendor/` – Leaflet 1.9.4 (BSD-2-Clause)

## Guide format

`# Place`, a one-line subtitle, then `## Section` for each tab. Inside a section: `### Heading`, a paragraph starting `**Label**` for a row, `> text` for a note, `[^1]` for a source and `[^1]: [Publisher, page](https://...)` for its entry. `[Name](map:stop-id)` links to a pin.

This site is public: leave out travel dates, names, lodging and arrival details.

## Maps

Street maps load live from OpenStreetMap, © OpenStreetMap contributors, under its [tile usage policy](https://operations.osmfoundation.org/policies/tiles/), and are not saved for offline use. Offline, the app shows [Natural Earth](https://www.naturalearthdata.com/) data (public domain).
