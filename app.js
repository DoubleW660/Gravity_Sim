async function draw_with_shared_buffer() {
    let pyodide = await loadPyodide();
    await pyodide.loadPackage('numpy');
    
    // Create the array IN PYTHON, then get a reference to it
    const pointsBuffer = await pyodide.runPythonAsync(`
        import sim
        
        sim.main():
    `);
    
    // Using PyProxy JS will Reference the Array
    let positionsProxy = pyodide.globals.get("positions_and_stats");
    let positionsView  = new Float32Array(positionsProxy.getBuffer("u8").buffer);
    
       
    const canvas = document.createElement("canvas");
    canvas.width = 800;
    canvas.height = 800;
    canvas.style.border = "2px solid red";
    const ctx = canvas.getContext("2d");
    
    // Black background
    ctx.fillStyle = 'black';
    ctx.fillRect(0, 0, 800, 800);
    
    // Draw points 
    ctx.fillStyle = 'white';
    for (let i = 0; i < 20000; i++) {
        const x = jsBuffer[i * 2];
        const y = jsBuffer[i * 2 + 1];
        ctx.fillRect(x, y, 2, 2);
    }
    
    console.log("Canvas drawing complete!");
    document.body.appendChild(canvas);
}

draw_with_shared_buffer();