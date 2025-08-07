# utils/flow_manager.py
import networkx as nx
from collections import defaultdict

class FlowManager:
    """Manager for test flows and flow dependencies"""
    
    def __init__(self):
        self.flows = {}  # Maps flow_name to flow metadata
        self.flow_tests = defaultdict(list)  # Maps flow_name to list of tests
        self.flow_dependencies = nx.DiGraph()  # Graph of flow dependencies
    
    def register_flow(self, flow_name, metadata=None):
        """Register a flow with optional metadata"""
        if flow_name not in self.flows:
            self.flows[flow_name] = metadata or {}
            self.flow_dependencies.add_node(flow_name)
    
    def register_test_in_flow(self, flow_name, test_item, step=None):
        """Register a test as part of a flow"""
        # Ensure flow exists
        if flow_name not in self.flows:
            self.register_flow(flow_name)
        
        # Register test with flow
        self.flow_tests[flow_name].append({
            'nodeid': test_item.nodeid,
            'item': test_item,
            'step': step or getattr(test_item.function, '_flow_step', 999)
        })
    
    def add_flow_dependency(self, dependent_flow, dependency_flow):
        """Add a dependency between flows"""
        # Ensure both flows exist
        if dependent_flow not in self.flows:
            self.register_flow(dependent_flow)
        
        if dependency_flow not in self.flows:
            self.register_flow(dependency_flow)
        
        # Add dependency edge
        self.flow_dependencies.add_edge(dependency_flow, dependent_flow)
    
    def get_flow_order(self):
        """Get flows in dependency order"""
        try:
            return list(nx.topological_sort(self.flow_dependencies))
        except nx.NetworkXUnfeasible:
            # If there are cycles, return flows in arbitrary order
            print("WARNING: Circular dependencies between flows detected")
            return list(self.flows.keys())
    
    def get_tests_for_flow(self, flow_name, ordered=True):
        """Get all tests for a specific flow"""
        if flow_name not in self.flow_tests:
            return []
        
        tests = self.flow_tests[flow_name]
        if ordered:
            # Sort by step number
            tests = sorted(tests, key=lambda t: t['step'])
        
        return [t['item'] for t in tests]
    
    def get_dependencies_for_flow(self, flow_name):
        """Get all flows that a flow depends on"""
        try:
            # Get direct and indirect dependencies
            dependencies = list(nx.ancestors(self.flow_dependencies, flow_name))
            return dependencies
        except (nx.NetworkXError, nx.NetworkXPointlessConcept):
            return []
    
    def get_all_tests_in_flow_order(self):
        """Get all tests ordered by flow dependencies and then by step"""
        ordered_tests = []
        
        # Get flows in dependency order
        flow_order = self.get_flow_order()
        
        # For each flow, add its tests in step order
        for flow_name in flow_order:
            flow_tests = self.get_tests_for_flow(flow_name)
            ordered_tests.extend(flow_tests)
        
        return ordered_tests
    
    def get_flow_dependency_graph(self):
        """Get the flow dependency graph"""
        return self.flow_dependencies

# Create global flow manager
flow_manager = FlowManager()