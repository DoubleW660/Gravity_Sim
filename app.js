async function main() {
  let pyodide = await loadPyodide();
  // Pyodide is now ready to use...
  console.log(pyodide.runPython(`
    import sys
    sys.version
  `));
};
main();


async function draw_random_points(params) {
    const max_nodes = 20000;

    const canvas = document.createElement("canvas");
    canvas.width = 800;
    canvas.height = 800;
    const universe = canvas.getContext("2d");

    function drawPoint(x, y, color = 'black', size = 2) {
        universe.fillStyle = color;
        universe.fillRect(x - size/2, y - size/2, size, size);
    }

    //Draw 20000 random points
    for (let i = 0; i < 20000; i++){
        const x = Math.random() * canvas.width;
        const y = Math.random() * canvas.height;
        console.log("Draw one square!")

        drawPoint(x, y)
    }


    document.body.appendChild(canvas);
}

draw_random_points();