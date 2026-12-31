# Floe Patrol

Double-click Play.html to play offline in a modern browser. On macOS you can also type `open Play.html` inside this folder. No install, Python, server or internet connection is needed to play.

Guide the penguin through nine floes. Trap every orange ember on its four sides using rocks, ice or frozen purple crystals. A push shifts an entire row of ice one tile if its far end is clear. The penguin cannot act as a wall. Avoid walking into fire. When the countdown expires, each ember tries to move toward you and can catch an adjacent penguin. Blocked moves cost nothing.

Move with arrows or WASD. Space waits one turn. Z undoes a turn, including a loss. R restarts, H gives a hint and Enter continues after a win or restarts after a loss. Choose any level from the menu. Hints follow one verified route and suggest how many undos will return you to that route. Other solutions can work.

## Rebuild from source

The gameplay engine in main.blood exports step to WebAssembly. The browser shell handles drawing, keyboard and touch input, undo history and level progression. Play.html embeds the engine and levels. For changes, edit shell.html, levels.json or main.blood and rebuild.

Tested with Blood 0.0.28. Rebuilding requires a Blood compiler, Clang, wasm-ld and Node.js. No npm packages are needed. From the extracted folder run

    blood test
    blood build --target wasm32-unknown-unknown --emit cdylib -o game.wasm
    node pack.cjs

The packer replays all nine solutions through the compiled engine before creating Play.html. The native blood run command only prints launch instructions. Directions in levels.json are 0 up, 1 right, 2 down, 3 left and 4 wait. Each grid has 99 cells followed by two countdown digits. See main.blood for tile codes.
