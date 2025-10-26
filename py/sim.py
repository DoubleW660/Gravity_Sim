import numpy as np


def init_sim():
    
    #Define Number of points
    n = 2
    
    #Declare Constants
    G = 1.0     #Gravity
    epsilon = 0.02  #Spatial Softening
    dt = 0.004      #Time step
    num_steps = 1200 
      
    #JS doesnt need these
    x = np.zeros(n, np.float32)
    y = np.zeros(n, np.float32)
    vx = np.zeros(n, np.float32)
    vy = np.zeros(n, np.float32)
    ax = np.zeros(n, np.float32)
    ay = np.zeros(n, np.float32)
    m  = np.zeros(n, np.float32)

    positions_and_stats = np.zeros(2*n + 4, np.float32)
    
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
    
    positions_and_stats[0:2*n:2] = x
    positions_and_stats[1:2*n:2] = y
    
    # calculate diagnostics
    K = 0.5 * np.sum(m * (vx*vx + vy*vy))
    dx, dy = x[1]-x[0], y[1]-y[0]
    r2 = dx*dx + dy*dy + epsilon*epsilon
    U = -G * m[0]*m[1] / np.sqrt(r2)
    E = K + U
    R = np.sqrt((x[1]-x[0])**2 + (y[1]-y[0])**2)
            
    # store diagnostics in tail
    positions_and_stats[2*n]   = E
    positions_and_stats[2*n+1] = R
    positions_and_stats[2*n+2] = step
    positions_and_stats[2*n+3] = step * dt

def simulate_step():
    global step
        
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
        
    step += 1
        
    # write positions
    positions_and_stats[0:2*n:2] = x
    positions_and_stats[1:2*n:2] = y
                
    if step % 50 == 0:
        # calculate diagnostics
        K = 0.5 * np.sum(m * (vx*vx + vy*vy))
        dx, dy = x[1]-x[0], y[1]-y[0]
        r2 = dx*dx + dy*dy + epsilon*epsilon
        U = -G * m[0]*m[1] / np.sqrt(r2)
        E = K + U
        R = np.sqrt((x[1]-x[0])**2 + (y[1]-y[0])**2)
            
            
        # store diagnostics in tail
        positions_and_stats[2*n]   = E
        positions_and_stats[2*n+1] = R
        positions_and_stats[2*n+2] = step
        positions_and_stats[2*n+3] = step * dt
        
        
    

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
            
