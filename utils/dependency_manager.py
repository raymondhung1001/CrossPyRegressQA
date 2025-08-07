# utils/dependency_manager.py
import networkx as nx

class DependencyManager:
    """Manager for test dependencies"""
    
    def __init__(self):
        self.dependency_graph = nx.DiGraph()
        self.test_map = {}  # Maps simplified names to full nodeids
    
    def register_test(self, nodeid, item):
        """Register a test in the dependency system"""
        self.dependency_graph.add_node(nodeid)
        
        # Extract module and test names for easier reference
        module_path = item.module.__name__
        module_name = module_path.split('.')[-1]
        func_name = item.name
        
        # Register various ways to reference this test
        self.test_map[f"{module_name}.{func_name}"] = nodeid
        
        # Without test_ prefix for convenience
        if func_name.startswith("test_"):
            simple_name = func_name[5:]
            self.test_map[f"{module_name}.{simple_name}"] = nodeid
    
    def register_dependency(self, dependent_nodeid, dependency_name):
        """Register a dependency between tests"""
        # Find the dependency nodeid
        if dependency_name in self.test_map:
            dependency_nodeid = self.test_map[dependency_name]
            self.dependency_graph.add_edge(dependency_nodeid, dependent_nodeid)
            return True
        return False
    
    def get_dependencies(self, nodeid):
        """Get all dependencies for a test"""
        try:
            # Get all ancestors (dependencies)
            dependencies = list(nx.ancestors(self.dependency_graph, nodeid))
            
            # Sort dependencies topologically
            subgraph = self.dependency_graph.subgraph(dependencies + [nodeid])
            ordered_deps = list(nx.topological_sort(subgraph))
            
            # Remove the target test from the dependencies
            if nodeid in ordered_deps:
                ordered_deps.remove(nodeid)
                
            return ordered_deps
        except (nx.NetworkXError, nx.NetworkXPointlessConcept):
            return []
    
    def get_all_tests_in_order(self):
        """Get all tests in dependency order"""
        try:
            return list(nx.topological_sort(self.dependency_graph))
        except nx.NetworkXUnfeasible:
            print("WARNING: Circular dependencies detected, using nodes in arbitrary order")
            return list(self.dependency_graph.nodes())
    
    def get_dependency_graph(self):
        """Get the dependency graph"""
        return self.dependency_graph

# Create global dependency manager
dependency_manager = DependencyManager()