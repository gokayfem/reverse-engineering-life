# Reverse Engineering Life

Open **studio.html** in a WebGL 2 browser to play any of the seven studies offline. No server or network connection is needed. The preview initially holds a representative frame. Play starts at the beginning. Click the image to pause or resume.

Inheritance, Selection, Chemical trails and Tidal bloom run on a GPU population model. Try **New seed** at a fixed time to compare outcomes, adjust zoom, or select **Keep evolving** to let a population continue past the eight-second shot. On browsers that support canvas recording, **Record** saves a silent take at the selected live resolution. Press **Save take** to finish early. Pausing, changing studies or reaching one minute also ends the recording. The browser chooses MP4 or WebM based on codec support. The scored film is available separately.

## What is simulated

The model uses 262,144 possible cell slots. Each living cell carries position, direction, energy, color, speed and sensing distance. It samples a diffusing shared field in three directions, moves, deposits a signal and draws energy from its surroundings. Division pairs a parent with a free slot. They split available energy and the new cell inherits traits with occasional changes. Unfed cells disappear. The count in the player measures occupied slots. Different graphics hardware can produce different populations.

The three close studies, Condensation, First division and Colony, use choreographed particle motion, nested 3D shells and procedural optical shading. The work is a visualization of artificial life. It does not model any particular species or use a trained neural network.

## Files

- **metabolism.glsl**, **deposit.glsl**, **diffuse.glsl** update the simulated population and the shared field.
- **lens.glsl**, **population.glsl** project particles through the camera.
- **culture.glsl**, **medium.glsl**, **emulsion.glsl** shade cells, the surrounding medium, the lens and the final image.
- **simulation.js** manages the simulation textures. **engine.js** manages WebGL. **scenes.js** sets the choreography and cameras. **viewer.js** and **life.css** provide the controls.
- Run `python3 build.py` after editing any source files to rebuild **studio.html**. Only the Python standard library is required.

The four population views take visual inspiration from the artificial-life clips by Fraser Price [on 7 December](https://x.com/fraserpricee/status/2129943442667262031), [at high magnification](https://x.com/fraserpricee/status/2128553143642493200) and [at wider scale](https://x.com/fraserpricee/status/2127165834611372212). All frames are generated locally by the included code.
