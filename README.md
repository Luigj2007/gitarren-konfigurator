# Gitarren-Konfigurator

3D-Konfigurator für eine Akustikgitarre (Blender, Three.js, Threlte, Svelte).

    npm install
    npm run dev

Das Modell liegt in `public/models/guitar.glb`. Die Morph Targets "Breite" und "Tiefe" verändern die Form des Korpus.
`tools/prepare_glb.py` verkleinert die Texturen und erzeugt diese Morph Targets aus dem Blender-Export.
Die Optionen stehen in `src/lib/config.js`.
