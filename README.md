```sqf

cross-module-test-framework/
├── conftest.py                 # TestContext implementation & pytest fixtures
├── pytest.ini                  # Pytest configuration for test ordering
├── run_tests.py                # Script to run tests and generate graphs
│
├── utils/                      # Framework utilities
│   ├── __init__.py
│   ├── test_dependencies.py    # Dependency decorator implementation
│   └── dependency_graph.py     # Test dependency visualization tool
│
├── modules/                    # Test modules organized by feature
│   ├── module_a/               # User management tests
│   │   ├── __init__.py
│   │   └── test_users.py       # User creation and role assignment
│   │
│   ├── module_b/               # Product management tests
│   │   ├── __init__.py
│   │   └── test_products.py    # Product creation and updates
│   │
│   ├── module_c/               # Assignment management tests
│   │   ├── __init__.py
│   │   └── test_assignments.py # Depends on module_a and module_b
│   │
│   └── module_d/               # Reporting tests
│       ├── __init__.py
│       └── test_reports.py     # Depends on module_c
│
├── test-output/                # Generated test artifacts
│   ├── test_log.json           # Test execution log
│   ├── test_output.txt         # Console output from test run
│   └── dependency_graph.png    # Visual representation of test dependencies
│
├── requirements.txt            # Project dependencies
└── README.md                   # Project documentation

```
