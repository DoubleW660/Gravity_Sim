"""
Quadtree structure for Barnes-Hut N-body simulation

This file defines the tree structure. YOU will need to implement:
1. Tree construction (inserting bodies)
2. Center of mass calculation
3. Force calculation with theta criterion
"""

import numpy as np

class Body:
    """Represents a single body in the simulation"""
    def __init__(self, x, y, vx, vy, mass):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.mass = mass
        self.ax = 0.0  # acceleration x
        self.ay = 0.0  # acceleration y


class QuadNode:
    """
    A node in the quadtree.
    
    Each node represents a square region of space and can contain:
    - No bodies (empty node)
    - One body (leaf node)
    - Multiple bodies in 4 child quadrants (internal node)
    """
    
    def __init__(self, x_min, x_max, y_min, y_max):
        """
        Initialize a quadtree node.
        
        Args:
            x_min, x_max: x boundaries of this region
            y_min, y_max: y boundaries of this region
        """
        # Spatial bounds
        self.x_min = x_min
        self.x_max = x_max
        self.y_min = y_min
        self.y_max = y_max
        
        # Center of the region
        self.x_center = (x_min + x_max) / 2.0
        self.y_center = (y_min + y_max) / 2.0
        
        # Side length (for theta criterion)
        self.side_length = x_max - x_min
        
        # Center of mass and total mass
        self.com_x = 0.0  # center of mass x
        self.com_y = 0.0  # center of mass y
        self.total_mass = 0.0
        
        # Children (quadrants)
        # NW (northwest), NE, SW, SE
        self.children = [None, None, None, None]
        
        # If this is a leaf, it contains exactly one body
        self.body = None
        
        # Is this node empty, leaf, or internal?
        self.is_empty = True
        self.is_leaf = False
    
    def get_quadrant(self, x, y):
        
        if x < self.x_center:
            if y >= self.y_center:
                return 0
            else:
                return 2
        else:
            if y >= self.y_center:
                return 1
            else:
                return 3
       
        
    
    def insert(self, body):
        
        
        
        if self.is_empty:
            self.body = body
            self.is_leaf = True
            self.is_empty = False
            return
        
        if self.is_leaf:
            old_body = self.body
            self.body = None
            self.is_leaf = False
            
            self.subdivide()
            
            old_quadrant = self.get_quadrant(old_body.x, old_body.y)
            self.children[old_quadrant].insert(old_body)
            
            new_quadrant = self.get_quadrant(body.x, body.y)
            self.children[new_quadrant].insert(body)
            
            return
        
        # Get Correct Quad and add to Children
        quadrant = self.get_quadrant(body.x, body.y)
        self.children[quadrant].insert(body)
    
    def subdivide(self):
                
        self.children[0] = QuadNode(x_min = self.x_min, x_max = self.x_center, y_min = self.y_center, y_max = self.y_max)
        self.children[1] = QuadNode(x_min = self.x_center, x_max = self.x_max, y_min = self.y_center, y_max = self.y_max)
        self.children[2] = QuadNode(x_min = self.x_min, x_max = self.x_center, y_min = self.y_min, y_max = self.y_center)
        self.children[3] = QuadNode(x_min = self.x_center, x_max = self.x_max, y_min = self.y_min, y_max = self.y_center)
        
    
    def update_center_of_mass(self):
        """
        Calculate center of mass and total mass for this node.
        
        For a leaf: COM is just the body's position
        For internal: COM is mass-weighted average of children
        """
        # Exit Condition
        if self.is_empty:
            self.total_mass = 0.0
            return
        
        # Exit Condition
        if self.is_leaf:
            self.com_x = self.body.x
            self.com_y = self.body.y
            self.total_mass = self.body.mass
            return
        
        # Calculate the total weighted position by mass recursively
        self.total_mass = 0.0
        com_x_weighted = 0.0
        com_y_weighted = 0.0
        
        for child in self.children:
            if child is not None and not child.is_empty:
                child.update_center_of_mass()
                
                self.total_mass += child.total_mass
                com_x_weighted += child.total_mass * child.com_x
                com_y_weighted += child.total_mass * child.com_y
                
        if self.total_mass > 0:
            self.com_x = com_x_weighted / self.total_mass
            self.com_y = com_y_weighted / self.total_mass
                
        # TODO: Implement this
        # Hint: For internal nodes, recursively sum children's masses and COMs
        pass
    
    def calculate_force_on_body(self, body, G, epsilon, theta=0.5):
        """
        Calculate gravitational force on `body` from this node.
        
        Barnes-Hut criterion:
        - If s/d < theta: treat this node as single mass at COM
        - Otherwise: recursively calculate force from children
        
        where s = side_length, d = distance to body
        
        Args:
            body: The body to calculate force on
            G: Gravitational constant
            epsilon: Softening parameter
            theta: Opening angle (lower = more accurate, higher = faster)
        
        Returns:
            (ax, ay): Acceleration components
        """
        # TODO: Implement this
        # This is where the speedup happens!
        
        # If node is empty, no force
        if self.is_empty:
            return 0.0, 0.0
        
        # Calculate distance to this node's center of mass
        dx = self.com_x - body.x
        dy = self.com_y - body.y
        distance = np.sqrt(dx*dx + dy*dy + epsilon*epsilon)
        
        # Barnes-Hut criterion: s/d < theta?
        if self.side_length / distance < theta or self.is_leaf:
            # Treat as single mass - calculate force directly
            # TODO: Calculate gravitational force
            # F = G * m1 * m2 / r^2
            # a = F / m1 = G * m2 / r^2
            pass
        else:
            # Node is too close - must open and recurse to children
            # TODO: Recursively calculate force from each child
            pass
        
        return 0.0, 0.0  # Placeholder


class QuadTree:
    """
    The main quadtree structure.
    Manages the root node and provides high-level operations.
    """
    
    def __init__(self, bounds):
        """
        Initialize the quadtree.
        
        Args:
            bounds: (x_min, x_max, y_min, y_max) spatial bounds
        """
        x_min, x_max, y_min, y_max = bounds
        self.root = QuadNode(x_min, x_max, y_min, y_max)
        self.bounds = bounds
    
    def build_tree(self, bodies):
        """
        Build the tree from a list of bodies.
        
        Steps:
        1. Create a new root node
        2. Insert each body
        3. Update center of mass for all nodes
        """
        # Reset the tree
        x_min, x_max, y_min, y_max = self.bounds
        self.root = QuadNode(x_min, x_max, y_min, y_max)
        
        # TODO: Insert all bodies
        for body in bodies:
            self.root.insert(body)
        
        # TODO: Update center of mass (recursive from root)
        self.root.update_center_of_mass()
    
    def calculate_forces(self, bodies, G, epsilon, theta=0.5):
        for body in bodies:
            body.ax = 0.0
            body.ay = 0.0
            ax, ay = self.root.calculate_force_on_body(body, G, epsilon, theta)
            body.ax = ax
            body.ay = ay
    
    def count_nodes(self):
        """Count total nodes in the tree (for debugging/profiling)"""
        # TODO: Implement this (recursive count)
        pass
    
    def visualize_tree(self):
        """
        Return a list of rectangles for visualizing the quadtree.
        Useful for debugging!
        
        Returns:
            List of (x_min, x_max, y_min, y_max) tuples
        """
        # TODO: Implement this (recursive traversal)
        # Return all node boundaries for drawing
        pass


# Example usage structure (YOU will implement the details):
"""
# Initialize
bodies = [Body(x, y, vx, vy, mass) for each particle]
tree = QuadTree(bounds=(-5, 5, -5, 5))

# Each timestep:
tree.build_tree(bodies)  # O(N log N)
tree.calculate_forces(bodies, G, epsilon, theta=0.5)  # O(N log N)

# Then update positions using forces (leapfrog integrator)
"""


