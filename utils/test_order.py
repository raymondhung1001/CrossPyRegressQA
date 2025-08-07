# utils/test_order.py
import functools

def order(value):
    """Decorator to set test execution order
    
    Lower values run first. Default is 1000.
    
    Usage:
        @order(10)
        def test_run_first():
            pass
    """
    def decorator(func):
        func._test_order = value
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        
        wrapper._test_order = value
        return wrapper
    
    return decorator

# Create convenience decorators for common positions
run_first = order(10)
run_early = order(100)
run_middle = order(500)
run_late = order(900)
run_last = order(1000)

def flow(flow_name, step=None, description=None):
    """Mark a test as part of a flow
    
    Args:
        flow_name: Name of the flow
        step: Step number within the flow (optional)
        description: Description of the flow (optional)
    
    Usage:
        @flow('user_management')
        def test_create_user():
            pass
    """
    def decorator(func):
        func._flow = flow_name
        if step is not None:
            func._flow_step = step
        if description:
            func._flow_description = description
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        
        wrapper._flow = flow_name
        if step is not None:
            wrapper._flow_step = step
        if description:
            wrapper._flow_description = description
        return wrapper
    
    return decorator

def flow_step(flow_name, step_number):
    """Mark a test as part of a flow with a specific step number
    
    Usage:
        @flow_step('user_flow', 1)
        def test_create_user():
            pass
    """
    return flow(flow_name, step=step_number)

def after(test_name):
    """Mark a test to run after another test
    
    Usage:
        @after('test_create_user')
        def test_update_user():
            pass
    """
    def decorator(func):
        if not hasattr(func, '_run_after'):
            func._run_after = []
        func._run_after.append(test_name)
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        
        if not hasattr(wrapper, '_run_after'):
            wrapper._run_after = []
        wrapper._run_after.append(test_name)
        return wrapper
    
    return decorator

def before(test_name):
    """Mark a test to run before another test
    
    Usage:
        @before('test_delete_user')
        def test_create_user():
            pass
    """
    def decorator(func):
        if not hasattr(func, '_run_before'):
            func._run_before = []
        func._run_before.append(test_name)
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        
        if not hasattr(wrapper, '_run_before'):
            wrapper._run_before = []
        wrapper._run_before.append(test_name)
        return wrapper
    
    return decorator

def class_order(value):
    """Decorator to set test class execution order
    
    Lower values run first. Default is 1000.
    
    Usage:
        @class_order(10)
        class TestRunFirst:
            pass
    """
    def decorator(cls):
        cls._class_order = value
        return cls
    
    return decorator

# Create convenience decorators for common class positions
class_first = class_order(10)
class_early = class_order(100)
class_middle = class_order(500)
class_late = class_order(900)
class_last = class_order(1000)

def flow_group(group_name):
    """Mark a test class as part of a flow group
    
    Usage:
        @flow_group('user_flows')
        class TestUserManagement:
            pass
    """
    def decorator(cls):
        cls._flow_group = group_name
        return cls
    
    return decorator

def requires_flow(flow_name):
    """Mark a test as requiring a complete flow to be run first
    
    Usage:
        @requires_flow('user_setup')
        @flow('product_management', step=1)
        def test_create_product():
            pass
    """
    def decorator(func):
        if not hasattr(func, '_required_flows'):
            func._required_flows = []
        func._required_flows.append(flow_name)
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        
        if not hasattr(wrapper, '_required_flows'):
            wrapper._required_flows = []
        wrapper._required_flows.append(flow_name)
        return wrapper
    
    return decorator

def flow_setup():
    """Mark a test as a flow setup test
    
    Usage:
        @flow_setup()
        @flow('user_management', step=1)
        def test_initialize_database():
            pass
    """
    def decorator(func):
        func._flow_setup = True
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        
        wrapper._flow_setup = True
        return wrapper
    
    return decorator

def flow_teardown():
    """Mark a test as a flow teardown test
    
    Usage:
        @flow_teardown()
        @flow('user_management', step=999)
        def test_cleanup_database():
            pass
    """
    def decorator(func):
        func._flow_teardown = True
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        
        wrapper._flow_teardown = True
        return wrapper
    
    return decorator