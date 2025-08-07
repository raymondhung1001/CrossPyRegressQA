# utils/visualize_dependencies.py
def generate_dependency_graph(dependency_graph, output_file="dependency_graph.html"):
    """Generate an HTML visualization of test dependencies"""
    try:
        # Use pyvis for interactive visualization
        from pyvis.network import Network
        
        # Create network
        net = Network(height="800px", width="100%", directed=True)
        
        # Add nodes
        for node in dependency_graph.nodes():
            # Extract module name for coloring
            module_name = None
            for part in node.split('/'):
                if 'module_' in part:
                    module_name = part
                    break
            
            if not module_name:
                for part in node.split('::'):
                    if 'module_' in part:
                        module_name = part
                        break
            
            # Default module name if not found
            if not module_name:
                module_name = "unknown"
            
            # Determine node color
            module_colors = {
                "module_a": "#4CAF50",  # Green
                "module_b": "#2196F3",  # Blue
                "module_c": "#FF9800",  # Orange
                "module_d": "#E91E63",  # Pink
            }
            color = module_colors.get(module_name, "#9C27B0")  # Default purple
            
            # Extract test name for label
            label = node.split('::')[-1] if '::' in node else node
            
            # Add the node
            net.add_node(node, label=label, title=node, color=color)
        
        # Add edges
        for source, target in dependency_graph.edges():
            net.add_edge(source, target)
        
        # Set physics options for better layout
        net.set_options("""
        {
          "physics": {
            "hierarchicalRepulsion": {
              "centralGravity": 0.0,
              "springLength": 100,
              "springConstant": 0.01,
              "nodeDistance": 120
            },
            "solver": "hierarchicalRepulsion",
            "stabilization": {
              "iterations": 100
            }
          },
          "layout": {
            "hierarchical": {
              "enabled": true,
              "direction": "LR",
              "sortMethod": "directed"
            }
          }
        }
        """)
        
        # Save visualization
        net.save_graph(output_file)
        print(f"Dependency graph visualization saved to {output_file}")
        
    except ImportError:
        print("pyvis not available for visualization. Install with: pip install pyvis")
        
        # Fallback to simple HTML generation
        html = """<!DOCTYPE html>
        <html>
        <head><title>Test Dependencies</title></head>
        <body>
            <h1>Test Dependencies</h1>
            <pre>
        """
        
        # Add dependency list
        for node in sorted(dependency_graph.nodes()):
            deps = list(dependency_graph.predecessors(node))
            html += f"{node} depends on: {', '.join(deps) if deps else 'none'}\n"
        
        html += """
            </pre>
        </body>
        </html>
        """
        
        with open(output_file, 'w') as f:
            f.write(html)
        print(f"Simple dependency list saved to {output_file}")