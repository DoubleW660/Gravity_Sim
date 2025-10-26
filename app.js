async function draw_with_shared_buffer() {
    let pyodide = await loadPyodide();
    await pyodide.loadPackage('numpy');
    
    // Create the array IN PYTHON, then get a reference to it
    const pointsBuffer = await pyodide.runPythonAsync(`
        import numpy as np
        
        # Create array in Python
        arr = np.zeros((20000, 2), dtype=np.float32)
        
        # Fill with random points
        arr[:, 0] = np.random.rand(20000) * 800
        arr[:, 1] = np.random.rand(20000) * 800
        
        print(f"Python - First 5 points:")
        for i in range(5):
            print(f"  Point {i}: ({arr[i, 0]:.2f}, {arr[i, 1]:.2f})")
        
        # Return the flattened array to JavaScript
        arr.flatten()
    `);
    
    // Convert Python array to JavaScript typed array
    const jsBuffer = pointsBuffer.toJs();
    
       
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