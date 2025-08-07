# test_context.py
import os
import json
import threading
from datetime import datetime

class TestContext:
    """Shared context for test data and results"""
    
    _instance = None
    _lock = threading.RLock()
    
    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(TestContext, cls).__new__(cls)
                cls._instance._initialize()
            return cls._instance
    
    def _initialize(self):
        """Initialize the test context"""
        self.results = {}
        self.completed_tests = set()
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.test_data_dir = os.path.join("test-output", "test_data")
        
        # Create test data directory
        os.makedirs(self.test_data_dir, exist_ok=True)
    
    def store_result(self, module_name, test_name, result):
        """Store test result in the shared context"""
        with self._lock:
            if module_name not in self.results:
                self.results[module_name] = {}
            
            self.results[module_name][test_name] = result
            self.completed_tests.add(f"{module_name}.{test_name}")
            
            # Save result to file for persistence
            self._save_result(module_name, test_name, result)
    
    def get_result(self, module_name, test_name):
        """Get result from a previous test"""
        with self._lock:
            # Try to get from memory first
            if module_name in self.results and test_name in self.results[module_name]:
                return self.results[module_name][test_name]
            
            # Try to load from file if not in memory
            result = self._load_result(module_name, test_name)
            
            # Store in memory if loaded from file
            if result is not None:
                if module_name not in self.results:
                    self.results[module_name] = {}
                self.results[module_name][test_name] = result
                self.completed_tests.add(f"{module_name}.{test_name}")
            
            return result
    
    def is_test_completed(self, module_name, test_name):
        """Check if a test has been completed"""
        with self._lock:
            if f"{module_name}.{test_name}" in self.completed_tests:
                return True
            
            # Check if result file exists
            result = self._load_result(module_name, test_name)
            if result is not None:
                self.completed_tests.add(f"{module_name}.{test_name}")
                return True
            
            return False
    
    def _get_result_file_path(self, module_name, test_name):
        """Get file path for a test result"""
        return os.path.join(self.test_data_dir, f"{module_name}_{test_name}.json")
    
    def _save_result(self, module_name, test_name, result):
        """Save test result to file"""
        try:
            file_path = self._get_result_file_path(module_name, test_name)
            with open(file_path, 'w') as f:
                json.dump({
                    'result': result,
                    'timestamp': datetime.now().isoformat()
                }, f, indent=2)
        except Exception as e:
            print(f"Warning: Failed to save test result: {e}")
    
    def _load_result(self, module_name, test_name):
        """Load test result from file"""
        try:
            file_path = self._get_result_file_path(module_name, test_name)
            if os.path.exists(file_path):
                with open(file_path, 'r') as f:
                    data = json.load(f)
                    return data.get('result')
        except Exception as e:
            print(f"Warning: Failed to load test result: {e}")
        
        return None
    
    def clear_results(self):
        """Clear all results (mainly for testing)"""
        with self._lock:
            self.results = {}
            self.completed_tests = set()