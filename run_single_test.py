#!/usr/bin/env python
# run_single_test.py
import sys
import subprocess
import argparse

def main():
    """Run a single test with all its dependencies"""
    parser = argparse.ArgumentParser(description="Run a single test with all its dependencies")
    parser.add_argument("test", help="Test to run (module.test_name or full nodeid)")
    parser.add_argument("--include-flows", action="store_true", help="Include flow dependencies")
    parser.add_argument("--browser", default="chrome", help="Browser to use for UI tests")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode")
    parser.add_argument("--visualize", action="store_true", help="Generate dependency visualization")
    parser.add_argument("--dry-run", action="store_true", help="Show tests without running them")
    args = parser.parse_args()
    
    # Process the test spec
    test_spec = args.test
    
    # Convert module.test_name format to nodeid if needed
    if '::' not in test_spec and '/' not in test_spec:
        # Assume module.test_name format
        if '.' in test_spec:
            module, test = test_spec.split('.')
            
            # Add test_ prefix if not present
            if not test.startswith('test_'):
                test = f"test_{test}"
                
            # Convert to pytest nodeid format
            test_spec = f"modules/{module}/test_{module}.py::Test{module.capitalize()}::{test}"
        else:
            # Just a test name, need to be run with -k
            test = test_spec
            if not test.startswith('test_'):
                test = f"test_{test}"
            test_spec = f"-k {test}"
    
    # Build pytest command
    cmd = ["pytest", "-v", "--with-deps"]
    
    # Include flow dependencies if requested
    if args.include_flows:
        cmd.append("--include-flows")
    
    # Add browser options if specified
    if args.browser:
        cmd.extend(["--browser", args.browser])
    
    if args.headless:
        cmd.append("--headless")
    
    # Add visualization if requested
    if args.visualize:
        cmd.append("--visualize")
    
    # Add dry-run if requested
    if args.dry_run:
        cmd.append("--dry-run")
    
    # Add the test spec
    cmd.append(test_spec)
    
    # Print the command
    print(f"Running: {' '.join(cmd)}")
    
    # Run pytest
    result = subprocess.run(cmd)
    return result.returncode

if __name__ == "__main__":
    sys.exit(main())