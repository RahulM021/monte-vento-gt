# Monte Vento GT

A 3D car racing game for the browser. Cars and tracks are modelled in Blender and drawn with three.js.

- `public/` is the website. No build step: Vercel serves it as it is.
- `blender/` holds the scripts that build the models.

Run it locally with `npx serve public`.

## Two-player

One player creates a room and shares the 5-character code. The two browsers find each other through free public
MQTT brokers (EMQX, HiveMQ) and then connect directly with WebRTC where the network allows it. No sign-in.
Player names and car positions pass through those public brokers, so don't use anything private as a name.
