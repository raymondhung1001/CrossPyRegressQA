# utils/test_dependencies.py
import pytest
import functools

def requires_test(*dependencies, as_arg=None):
    """Decorator for test methods with dependencies
    
    Args:
        *dependencies: List of dependencies in the format "module.test_name"
        as_arg: If provided, the dependency data will be passed as this argument name
    
    Usage:
        @requires_test("module_a.test_create_user")
        def test_something(self, create_user_data):
            # Access data from dependency
            
        @requires_test("module_b.test_create_product", as_arg="product_data")
        def test_something_else(self, product_data):
            # Access data with custom argument name
    """
    # Handle multiple dependency specifications
    if len(dependencies) > 0 and isinstance(dependencies[0], dict):
        # Already processed dependencies, called from wrapper
        dependency_info = dependencies
        return lambda func: _requires_test_impl(func, dependency_info)
    
    # Process dependencies
    dependency_info = []
    for dep in dependencies:
        if isinstance(dep, str):
            # Parse module and test name
            if '.' in dep:
                module_name, test_name = dep.split('.')
                # Add test_ prefix if not present
                if not test_name.startswith('test_'):
                    test_name = f"test_{test_name}"
                    
                # Generate arg name from the test path
                arg_base = test_name.split('_')[-1] if len(test_name.split('_')) > 1 else test_name
                if not as_arg:
                    arg_name = f"{arg_base}_data"
                else:
                    arg_name = as_arg
                
                dependency_info.append({
                    'module': module_name,
                    'test': test_name,
                    'arg_name': arg_name
                })
            else:
                raise ValueError(f"Dependency must be in format 'module_name.test_name': {dep}")
        else:
            raise ValueError(f"Invalid dependency format: {dep}")
    
    return lambda func: _requires_test_impl(func, dependency_info)

def _requires_test_impl(test_method, dependency_info):
    """Implementation of requires_test decorator"""
    # Store dependency info on the function
    if not hasattr(test_method, 'dependency_info'):
        test_method.dependency_info = []
    test_method.dependency_info.extend(dependency_info)
    
    @functools.wraps(test_method)
    def wrapper(self, *args, **kwargs):
        # Get test_context from the DependencyTest instance
        test_context = self.get_test_context()
        
        # Check each dependency and inject data
        for dep_info in dependency_info:
            module_name = dep_info['module']
            test_name = dep_info['test']
            arg_name = dep_info['arg_name']
            
            # Check if dependent test has been completed
            if not test_context.is_test_completed(module_name, test_name):
                pytest.skip(f"Required test {module_name}.{test_name} has not been run")
            
            # Get data from dependent test
            dependency_data = test_context.get_result(module_name, test_name)
            if dependency_data is None:
                pytest.skip(f"Required data from {module_name}.{test_name} is not available")
            
            # Add dependency data to kwargs with the specified arg name
            kwargs[arg_name] = dependency_data
        
        # Run the test with injected dependencies
        return test_method(self, *args, **kwargs)
    
    # Store dependency info on the wrapper for introspection
    wrapper.dependency_info = dependency_info
    
    return wrapper