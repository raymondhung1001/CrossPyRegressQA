# utils/visualize_flows.py
def generate_flow_graph(flow_graph, output_file="flow_graph.html"):
    """Generate an HTML visualization of flow dependencies"""
    try:
        # Use pyvis for interactive visualization
        from pyvis.network import Network
        
        # Create network
        net = Network(height="600px", width="100%", directed=True)
        
        # Add nodes
        for node in flow_graph.nodes():
            # Add the node
            net.add_node(
                node, 
                label=node, 
                title=node,
                color="#3498db",  # Blue
                shape="box"
            )
        
        # Add edges
        for source, target in flow_graph.edges():
            net.add_edge(source, target, arrows='to')
        
        # Set physics options
        net.set_options("""
        {
          "physics": {
            "forceAtlas2Based": {
              "gravitationalConstant": -50,
              "centralGravity": 0.01,
              "springLength": 100,
              "springConstant": 0.08
            },
            "solver": "forceAtlas2Based",
            "stabilization": {
              "iterations": 100
            }
          },
          "edges": {
            "smooth": {
              "type": "continuous",
              "forceDirection": "none"
            }
          }
        }
        """)
        
        # Save visualization
        net.save_graph(output_file)
        print(f"Flow graph visualization saved to {output_file}")
        
    except ImportError:
        print("pyvis not available for visualization. Install with: pip install pyvis")
        
        # Fallback to simple HTML generation
        html = """<!DOCTYPE html>
        <html>
        <head><title>Flow Dependencies</title></head>
        <body>
            <h1>Flow Dependencies</h1>
            <pre>
        """
        
        # Add dependency list
        for node in sorted(flow_graph.nodes()):
            deps = list(flow_graph.predecessors(node))
            html += f"{node} depends on: {', '.join(deps) if deps else 'none'}\n"
        
        html += """
            </pre>
        </body>
        </html>
        """
        
        with open(output_file, 'w') as f:
            f.write(html)
        print(f"Simple flow dependency list saved to {output_file}")