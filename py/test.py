"""
Test suite for quadtree insertion
Run this to verify your implementation works!
"""

import sys
sys.path.append('/mnt/user-data/outputs')

from tree import Body, QuadNode, QuadTree

def test_get_quadrant():
    """Test quadrant assignment"""
    print("Testing get_quadrant()...")
    
    node = QuadNode(-1, 1, -1, 1)  # Center at (0, 0)
    
    # Test all four quadrants
    assert node.get_quadrant(-0.5, 0.5) == 0, "NW failed"
    assert node.get_quadrant(0.5, 0.5) == 1, "NE failed"
    assert node.get_quadrant(-0.5, -0.5) == 2, "SW failed"
    assert node.get_quadrant(0.5, -0.5) == 3, "SE failed"
    
    # Test edge cases
    assert node.get_quadrant(0.0, 0.5) == 1, "Center-top failed"
    assert node.get_quadrant(0.0, 0.0) == 1, "Center-center failed"
    
    print("✓ get_quadrant() passed!")


def test_subdivide():
    """Test subdivision creates correct children"""
    print("\nTesting subdivide()...")
    
    node = QuadNode(0, 4, 0, 4)  # bounds [0,4] x [0,4]
    node.subdivide()
    
    # Check all 4 children exist
    assert node.children[0] is not None, "NW child missing"
    assert node.children[1] is not None, "NE child missing"
    assert node.children[2] is not None, "SW child missing"
    assert node.children[3] is not None, "SE child missing"
    
    # Check NW bounds
    nw = node.children[0]
    assert nw.x_min == 0 and nw.x_max == 2, f"NW x bounds wrong: {nw.x_min}, {nw.x_max}"
    assert nw.y_min == 2 and nw.y_max == 4, f"NW y bounds wrong: {nw.y_min}, {nw.y_max}"
    
    # Check SE bounds
    se = node.children[3]
    assert se.x_min == 2 and se.x_max == 4, f"SE x bounds wrong: {se.x_min}, {se.x_max}"
    assert se.y_min == 0 and se.y_max == 2, f"SE y bounds wrong: {se.y_min}, {se.y_max}"
    
    print("✓ subdivide() passed!")


def test_insert_single():
    """Test inserting a single body"""
    print("\nTesting insert() with 1 body...")
    
    node = QuadNode(0, 4, 0, 4)
    body = Body(2, 2, 0, 0, 1.0)
    
    node.insert(body)
    
    assert node.is_empty == False, "Node should not be empty"
    assert node.is_leaf == True, "Node should be a leaf"
    assert node.body == body, "Body not stored"
    
    print("✓ Single body insertion passed!")


def test_insert_two():
    """Test inserting two bodies (triggers subdivision)"""
    print("\nTesting insert() with 2 bodies...")
    
    node = QuadNode(0, 4, 0, 4)
    
    body1 = Body(1, 1, 0, 0, 1.0)  # SW quadrant
    body2 = Body(3, 3, 0, 0, 1.0)  # NE quadrant
    
    node.insert(body1)
    node.insert(body2)
    
    assert node.is_leaf == False, "Node should not be a leaf after 2 insertions"
    assert node.body is None, "Internal node shouldn't store a body"
    assert node.children[0] is not None, "Children should exist"
    
    # Check that bodies went to correct children
    # body1 at (1,1) should be in SW (quadrant 2)
    sw_child = node.children[2]
    assert sw_child.is_leaf == True, "SW child should be a leaf"
    assert sw_child.body == body1, "SW child should contain body1"
    
    # body2 at (3,3) should be in NE (quadrant 1)
    ne_child = node.children[1]
    assert ne_child.is_leaf == True, "NE child should be a leaf"
    assert ne_child.body == body2, "NE child should contain body2"
    
    print("✓ Two body insertion passed!")


def test_insert_four():
    """Test inserting four bodies in different quadrants"""
    print("\nTesting insert() with 4 bodies...")
    
    node = QuadNode(0, 4, 0, 4)
    
    bodies = [
        Body(1, 3, 0, 0, 1.0),  # NW
        Body(3, 3, 0, 0, 1.0),  # NE
        Body(1, 1, 0, 0, 1.0),  # SW
        Body(3, 1, 0, 0, 1.0),  # SE
    ]
    
    for body in bodies:
        node.insert(body)
    
    # Root should be internal with 4 children
    assert node.is_leaf == False, "Root should be internal"
    
    # Each child should be a leaf with one body
    for i in range(4):
        child = node.children[i]
        assert child is not None, f"Child {i} missing"
        assert child.is_leaf == True, f"Child {i} should be leaf"
        assert child.body is not None, f"Child {i} missing body"
    
    print("✓ Four body insertion passed!")


def test_insert_same_quadrant():
    """Test inserting multiple bodies in the same quadrant (recursive subdivision)"""
    print("\nTesting insert() with bodies in same quadrant...")
    
    node = QuadNode(0, 4, 0, 4)
    
    # All bodies in NE quadrant (x>2, y>2)
    bodies = [
        Body(2.5, 2.5, 0, 0, 1.0),
        Body(3.0, 3.0, 0, 0, 1.0),
        Body(3.5, 3.5, 0, 0, 1.0),
    ]
    
    for body in bodies:
        node.insert(body)
    
    # Root should be internal
    assert node.is_leaf == False, "Root should be internal"
    
    # NE child should also be internal (had to subdivide again)
    ne_child = node.children[1]
    assert ne_child is not None, "NE child missing"
    assert ne_child.is_leaf == False, "NE child should be internal (subdivided)"
    
    print("✓ Same quadrant insertion passed!")


def test_insert_many():
    """Test inserting many random bodies"""
    print("\nTesting insert() with 100 random bodies...")
    
    import random
    random.seed(42)
    
    node = QuadNode(0, 10, 0, 10)
    
    bodies = []
    for i in range(100):
        x = random.uniform(0, 10)
        y = random.uniform(0, 10)
        bodies.append(Body(x, y, 0, 0, 1.0))
    
    # Insert all bodies
    for body in bodies:
        node.insert(body)
    
    # Count total bodies in tree (recursive check)
    def count_bodies(node):
        if node.is_empty:
            return 0
        if node.is_leaf:
            return 1
        return sum(count_bodies(child) for child in node.children if child is not None)
    
    total = count_bodies(node)
    assert total == 100, f"Expected 100 bodies, found {total}"
    
    print("✓ 100 body insertion passed!")


def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("QUADTREE INSERTION TESTS")
    print("=" * 60)
    
    try:
        test_get_quadrant()
        test_subdivide()
        test_insert_single()
        test_insert_two()
        test_insert_four()
        test_insert_same_quadrant()
        test_insert_many()
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED!")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()