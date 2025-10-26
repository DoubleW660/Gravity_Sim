async function draw_with_shared_buffer() {
    let pyodide = await loadPyodide();
    await pyodide.loadPackage('numpy');
    
    console.log("Loading simulation...");
    
    // Load the sim.py file content
    const simCode = await fetch('../py/sim.py').then(r => r.text());
    await pyodide.runPythonAsync(simCode);
    
    // Initialize the simulation
    await pyodide.runPythonAsync('init_sim()');
    
    console.log("Simulation initialized");
    
    // SOLUTION: Since Pyodide doesn't support true shared memory with getBuffer(),
    // we need to access the array through the proxy each time.
    // This is actually not that slow because we're only reading ~8 values for stats
    // and the positions can be read in bulk.
    
    let positionsProxy = pyodide.globals.get("positions_and_stats");
    
    const canvas = document.getElementById("myCanvas");
    const ctx = canvas.getContext("2d");
    const statsDiv = document.getElementById("stats");
    
    let animationRunning = true;
    let frameCount = 0;
    
    // For better performance with many bodies, we'll read positions in batches
    const numBodies = 2; // Change this when scaling up
    
    // Animation loop
    function animate() {
        if (!animationRunning) return;
        
        frameCount++;
        
        // Run multiple simulation steps per frame
        for (let i = 0; i < 5; i++) {
            pyodide.runPython('simulate_step()');
        }
        
        // Read the full array as JavaScript typed array (this copies data)
        // For 20k bodies, this is 40k floats = 160KB per frame = acceptable
        const positionsView = positionsProxy.toJs({create_proxies: false});
        
        if (frameCount % 60 === 0) {
            console.log(`Frame ${frameCount}, Step: ${positionsView[6]}, Pos0: (${positionsView[0].toFixed(4)}, ${positionsView[1].toFixed(4)})`);
        }
        
        // Clear canvas
        ctx.fillStyle = 'black';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        // Draw bodies
        ctx.fillStyle = 'white';
        
        for (let i = 0; i < numBodies; i++) {
            const x = positionsView[i * 2];
            const y = positionsView[i * 2 + 1];
            
            // Scale and center to canvas
            const canvasX = (x + 1.5) * (canvas.width / 3);
            const canvasY = (y + 1.5) * (canvas.height / 3);
            
            // Draw body
            ctx.beginPath();
            ctx.arc(canvasX, canvasY, 8, 0, Math.PI * 2);
            ctx.fill();
        }
        
        // Display diagnostics (reading from the copied array)
        const E = positionsView[4];
        const R = positionsView[5];
        const step = positionsView[6];
        const time = positionsView[7];
        
        statsDiv.innerHTML = `
            Frame: ${frameCount}<br>
            Step: ${Math.floor(step)}<br>
            Time: ${time.toFixed(4)}<br>
            Energy: ${E.toFixed(8)}<br>
            Separation: ${R.toFixed(6)}
        `;
        
        requestAnimationFrame(animate);
    }
    
    console.log("Starting animation...");
    animate();
}

// Start when page loads
draw_with_shared_buffer().catch(err => {
    console.error("Error:", err);
    document.body.innerHTML += `<pre style="color:red;">Error: ${err}</pre>`;
});