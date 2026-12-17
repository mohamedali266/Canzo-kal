# Canzo Kal | The Jade Oath

An original single-player 3D action demo set in Ember Valley. Play as Yeon, a vanguard in jade lamellar armor, and defeat Dochul, a living stone guardian. The valley is rendered in Three.js; both characters, their rigs and their animations were built in Blender 4.2.

## Play

Download `dist/index.html` and open it in a current WebGL 2 browser. It is a single self-contained file: no server, internet connection or installation needed to play. GitHub's source preview does not run the game.

- **WASD / arrows:** move. Hold **Alt** to walk on desktop.
- **Mouse drag / scroll:** orbit / zoom. **Q:** toggle target lock.
- **Click / Space:** normal sword strike. **Shift:** dodge.
- **1:** Crescent Step, a spinning advancing cut. **2:** Jade Breaker, an overhead strike that can stagger the guardian.
- Touch browsers have an on-screen stick and combat buttons. The ring on the ground gives warning before the guardian strikes.

## Build and edit

With Node.js 18+ and npm, run `npm ci` then `npm run build`. The playable file is written to `dist/index.html`.

- `src/`: world, combat, animation playback and interface.
- `assets/`: embedded glTF binary exports.
- `blender/`: editable `.blend` files and matching Python scene builders.
- `scripts/`: packaging the game into one HTML file.

To regenerate both Blender assets from the repository root:

```sh
blender -b --python blender/build_hero.py -- assets
blender -b --python blender/build_guardian.py -- assets
npm run build
```

The vanguard has idle, walk, run, slash, dodge, hit, death and two skill clips. The guardian has idle, walk, wind-up, slam, hit and death clips. The prototype has no multiplayer, accounts or KalOnline assets. See `THIRD_PARTY_LICENSE.txt` for the Three.js license.
