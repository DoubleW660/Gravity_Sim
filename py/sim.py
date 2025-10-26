import numpy as np


def main():
    
    #Define Arrays
    n = 2
    x  = np.zeros(n, np.float32)
    y  = np.zeros(n, np.float32)
    vx = np.zeros(n, np.float32)
    vy = np.zeros(n, np.float32)
    ax = np.zeros(n, np.float32)
    ay = np.zeros(n, np.float32)
    m  = np.zeros(n, np.float32)

    #Declare Constants
    G = 1.0     #Gravity
    epsilon = 0.02  #Spatial Softening
    dt = 0.004      #Time step
    num_steps = 1200 
    
    #Set Up First Points
    x[0], y[0] = -0.5, 0.0
    x[1], y[1] =  0.5, 0.0
    m[:] = 1.0
    
    #Get circular velocities for 2 nodes
    R = abs(x[1] - x[0])
    R_soft = np.sqrt(R*R + epsilon*epsilon)
    v2 = G * m[1] * R*R / (2 * R_soft**3)   # equal masses
    v = np.sqrt(v2)
    vy[0] = +v
    vy[1] = -v

    compute_accelerations(x, y, m, ax, ay, G, epsilon)
    
    for step in range(num_steps):
        
        # 1) half-kick
        vx += 0.5 * dt * ax
        vy += 0.5 * dt * ay

        # 2) drift
        x += dt * vx
        y += dt * vy

        # 3) recompute accelerations at new positions
        compute_accelerations(x, y, m, ax, ay, G, epsilon)

        # 4) half-kick
        vx += 0.5 * dt * ax
        vy += 0.5 * dt * ay
    
        if step % 50 == 0:
            K = 0.5 * np.sum(m * (vx*vx + vy*vy))
            dx, dy = x[1]-x[0], y[1]-y[0]
            r2 = dx*dx + dy*dy + epsilon*epsilon
            U = -G * m[0]*m[1] / np.sqrt(r2)
            E = K + U
            R = np.sqrt((x[1]-x[0])**2 + (y[1]-y[0])**2)
            print(f"Step {step:4d} | E = {E:.6f} | R = {R:.4f}")
        
        
    

def compute_accelerations(x, y, m, ax, ay, G, epsilon):
    ax[:] = 0.0
    ay[:] = 0.0
    n = len(x)
    
    for i in range(n):
        for j in range(n):
            if j == i: continue
            
            dx = x[j]-x[i]
            dy = y[j]-y[i]
            
            r2 = dx*dx + dy*dy + epsilon*epsilon
            
            inv_r = 1 / np.sqrt(r2)
            inv_r3 = inv_r*inv_r*inv_r
            
            ax[i] += G * m[j] * dx * inv_r3
            ay[i] += G * m[j] * dy * inv_r3
    
    return None            
            
if __name__ == "__main__":
    main()