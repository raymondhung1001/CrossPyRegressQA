#!/usr/bin/env python
# run_flow.py
import sys
import subprocess
import argparse

def main():
    """Run a specific flow with all its dependencies"""
    parser = argparse.ArgumentParser(description="Run tests for a specific flow")
    parser.add_argument("flow", nargs="?", help="Flow to run")
    parser.add_argument("--list", action="store_true", help="List all available flows")
    parser.add_argument("--all", action="store_true", help="Run all flows in dependency order")
    parser.add_argument("--browser", default="chrome", help="Browser to use for UI tests")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode")
    parser.add_argument("--visualize", action="store_true", help="Generate dependency visualization")
    parser.add_argument("--dry-run", action="store_true", help="Show tests without running them")
    args = parser.parse_args()
    
    # Build pytest command
    cmd = ["pytest", "-v"]
    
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
    
    # Handle different modes
    if args.list:
        cmd.append("--list-flows")
    elif args.all:
        cmd.append("--all-flows")
    elif args.flow:
        cmd.extend(["--flow", args.flow])
    else:
        parser.print_help()
        return 1
    
    # Print the command
    print(f"Running: {' '.join(cmd)}")
    
    # Run pytest
    result = subprocess.run(cmd)
    return result.returncode

if __name__ == "__main__":
    sys.exit(main())