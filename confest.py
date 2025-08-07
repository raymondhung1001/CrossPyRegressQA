# conftest.py
import pytest
import os
from test_context import TestContext
from utils.dependency_manager import dependency_manager
from utils.flow_manager import flow_manager

# Create test context
test_context = TestContext()

class DependencyTest:
    """Base class for tests with dependencies"""
    
    def setup_method(self, method):
        """Set up test method"""
        self.module_name = self.__class__.__module__.split('.')[-1]
    
    def store_result(self, test_name, result):
        """Store test result in the shared context"""
        test_context.store_result(self.module_name, test_name, result)
    
    def get_result(self, module_name, test_name):
        """Get result from a previous test"""
        return test_context.get_result(module_name, test_name)
    
    def is_test_completed(self, module_name, test_name):
        """Check if a test has been completed"""
        return test_context.is_test_completed(module_name, test_name)
    
    def get_test_context(self):
        """Get the test context"""
        return test_context

@pytest.fixture(scope="session")
def test_context_fixture():
    """Provide test context to tests"""
    return test_context

def pytest_addoption(parser):
    """Add command line options"""
    parser.addoption(
        "--with-deps",
        action="store_true",
        default=False,
        help="Automatically run dependencies for selected tests"
    )
    parser.addoption(
        "--include-flows",
        action="store_true",
        default=False,
        help="Include flow dependencies when running specific tests"
    )
    parser.addoption(
        "--flow",
        action="store",
        help="Run tests for a specific flow"
    )
    parser.addoption(
        "--all-flows",
        action="store_true",
        default=False,
        help="Run all tests ordered by flow dependencies"
    )
    parser.addoption(
        "--list-flows",
        action="store_true",
        default=False,
        help="List all available flows"
    )
    parser.addoption(
        "--visualize",
        action="store_true",
        default=False,
        help="Generate dependency visualization"
    )
    parser.addoption(
        "--dry-run",
        action="store_true",
        default=False,
        help="Show tests that would be run without executing them"
    )

def pytest_configure(config):
    """Register markers and create output directory"""
    config.addinivalue_line("markers", "flow(name): mark a test as part of a flow")
    config.addinivalue_line("markers", "requires_flow(name): mark a test as requiring a flow")
    
    # Create output directory
    os.makedirs("test-output", exist_ok=True)

def pytest_cmdline_main(config):
    """Handle custom command line options"""
    # Handle --list-flows option
    if config.getoption("--list-flows"):
        print("\nAvailable Flows:")
        
        # Get flows in dependency order
        flows = flow_manager.get_flow_order()
        
        for flow_name in flows:
            metadata = flow_manager.flows.get(flow_name, {})
            description = metadata.get('description', 'No description')
            owner = metadata.get('owner', 'Unknown')
            
            # Get flow dependencies
            deps = flow_manager.get_dependencies_for_flow(flow_name)
            deps_str = ', '.join(deps) if deps else 'None'
            
            # Get tests in this flow
            tests = flow_manager.get_tests_for_flow(flow_name)
            test_count = len(tests)
            
            print(f"  {flow_name}:")
            print(f"    Description: {description}")
            print(f"    Owner: {owner}")
            print(f"    Dependencies: {deps_str}")
            print(f"    Tests: {test_count}")
            print()
        
        return 0  # Skip test collection and execution

def pytest_collection_modifyitems(session, config, items):
    """Process test dependencies and modify test execution order"""
    # Register tests with dependency manager and flow manager
    for item in items:
        # Register with dependency manager
        dependency_manager.register_test(item.nodeid, item)
        
        # Register flow tests
        if hasattr(item.function, '_flow'):
            flow_name = item.function._flow
            step = getattr(item.function, '_flow_step', 999)
            flow_manager.register_test_in_flow(flow_name, item, step)
    
    # Register explicit test dependencies
    for item in items:
        # Process @requires_test dependencies
        if hasattr(item.function, 'dependency_info'):
            for dep_info in item.function.dependency_info:
                module_name = dep_info['module']
                test_name = dep_info['test']
                dependency_manager.register_dependency(
                    item.nodeid, f"{module_name}.{test_name}"
                )
        
        # Process @after dependencies
        if hasattr(item.function, '_run_after'):
            for after_test in item.function._run_after:
                for other_item in items:
                    if after_test in other_item.name:
                        dependency_manager.register_dependency(
                            item.nodeid, f"{other_item.module.__name__.split('.')[-1]}.{other_item.name}"
                        )
                        break
        
        # Process @requires_flow dependencies
        if hasattr(item.function, '_required_flows'):
            for required_flow in item.function._required_flows:
                # Get all tests in the required flow
                flow_tests = flow_manager.get_tests_for_flow(required_flow)
                
                # Add dependencies from all flow tests to this test
                for flow_test in flow_tests:
                    dependency_manager.register_dependency(
                        item.nodeid, flow_test.nodeid
                    )
    
    # Process flow-based dependencies
    for flow_name, flow_tests in flow_manager.flow_tests.items():
        # Sort tests by step number
        sorted_tests = sorted(flow_tests, key=lambda t: t['step'])
        
        # Add dependencies between consecutive steps
        for i in range(len(sorted_tests) - 1):
            dependency_manager.register_dependency(
                sorted_tests[i+1]['nodeid'],
                sorted_tests[i]['nodeid']
            )
    
    # Handle --flow option
    flow_name = config.getoption("--flow")
    if flow_name:
        # Get all tests in this flow and its dependencies
        tests_to_run = []
        
        # Get dependencies for this flow
        required_flows = flow_manager.get_dependencies_for_flow(flow_name)
        
        # Add tests from required flows first
        for req_flow in required_flows:
            tests_to_run.extend(flow_manager.get_tests_for_flow(req_flow))
        
        # Add tests from the requested flow
        tests_to_run.extend(flow_manager.get_tests_for_flow(flow_name))
        
        if tests_to_run:
            # Replace items with just the flow tests
            items[:] = tests_to_run
        else:
            print(f"WARNING: No tests found for flow '{flow_name}'")
    
    # Add additional command line options
    if config.getoption("--all-flows"):
        # Run all tests ordered by flow dependencies
        items[:] = flow_manager.get_all_tests_in_flow_order()
    
    # Handle --with-deps option for filtered tests
    if config.getoption("--with-deps") and len(items) < len(session.items):
        # Map nodeids to items
        nodeid_to_item = {item.nodeid: item for item in session.items}
        
        # Collect all dependencies for selected tests
        all_deps = set()
        for item in items:
            deps = dependency_manager.get_dependencies(item.nodeid)
            all_deps.update(deps)
            
            # Add flow dependencies if requested
            if config.getoption("--include-flows") and hasattr(item.function, '_flow'):
                flow_name = item.function._flow
                for req_flow in flow_manager.get_dependencies_for_flow(flow_name):
                    flow_tests = flow_manager.get_tests_for_flow(req_flow)
                    for flow_test in flow_tests:
                        if flow_test.nodeid != item.nodeid:
                            all_deps.add(flow_test.nodeid)
        
        # Create a new list with dependencies first, then selected tests
        new_items = []
        
        # Add dependencies in order
        for nodeid in dependency_manager.get_all_tests_in_order():
            if nodeid in all_deps and nodeid in nodeid_to_item:
                new_items.append(nodeid_to_item[nodeid])
        
        # Add original items that weren't added as dependencies
        original_nodeids = {item.nodeid for item in items}
        for item in items:
            if item.nodeid not in all_deps:
                new_items.append(item)
        
        # Replace items with ordered list
        items[:] = new_items
        
        if config.getoption("--dry-run"):
            print("\nTests that would be run (in this order):")
            for idx, item in enumerate(items, 1):
                status = "DEPENDENCY" if item.nodeid in all_deps else "SELECTED"
                print(f"{idx}. {item.nodeid} [{status}]")
            pytest.exit("Dry run completed")
    
    # Generate visualization if requested
    if config.getoption("--visualize"):
        try:
            from utils.visualize_dependencies import generate_dependency_graph
            from utils.visualize_flows import generate_flow_graph
            
            # Generate test dependency graph
            generate_dependency_graph(
                dependency_manager.get_dependency_graph(),
                "test-output/dependency_graph.html"
            )
            
            # Generate flow dependency graph
            generate_flow_graph(
                flow_manager.get_flow_dependency_graph(),
                "test-output/flow_graph.html"
            )
            
            print("Dependency graphs generated in test-output directory")
        except ImportError:
            print("WARNING: Could not generate visualization. Install with: pip install pyvis")