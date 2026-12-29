# Monte Vento GT

A 3D car racing game for the browser. Cars and tracks are modelled in Blender and drawn with three.js.

- `public/` is the website. No build step: Vercel serves it as it is.
- `blender/` holds the scripts that build the models.

- `tools/stamp.py` must be run after changing files in `public/assets`, `fonts` or `icons`, so saved copies on phones update.

- `tools/pack.py` turns a Blender `.glb` (or a track `.json`) into the small files in `public/assets`: meshopt compression, then gzip.

## Themes

Indian and Classic, chosen in the Theme tab. Tracks and car physics are the same in both. Indian scenery is in
`public/js/india.js`; its models come from `blender/india.py` and their positions from `blender/places.py`.

## Install

The site is a web app: it can be installed on a phone, and maps and cars that were opened once also work offline.

Run it locally with `npx serve public`.

## Two-player

One player creates a room and shares the 5-character code. The two browsers find each other through free public
MQTT brokers (EMQX, HiveMQ) and then connect directly with WebRTC where the network allows it. No sign-in.
Player names and car positions pass through those public brokers, so don't use anything private as a name.
