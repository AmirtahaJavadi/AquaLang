import graphviz

class ASTVisualizer:
    def __init__(self, ast):
        self.ast = ast
        self.graph = graphviz.Digraph(format='png')
        self.graph.attr('node', shape='box')
        self.node_counter = 0

    def add_node(self, label):
        node_id = str(self.node_counter)
        self.node_counter += 1
        self.graph.node(node_id, label)
        return node_id

    def visit(self, node):
        if node is None:
            return self.add_node('None')
        
        if isinstance(node, tuple):
            # For tuples, first element is usually the node type
            node_type = str(node[0])
            root_id = self.add_node(node_type)
            
            # Recursively visit children
            for child in node[1:]:
                child_id = self.visit(child)
                self.graph.edge(root_id, child_id)
                
            return root_id
        elif isinstance(node, list):
            # For lists, create a parent node and connect all elements
            root_id = self.add_node('list')
            for item in node:
                child_id = self.visit(item)
                self.graph.edge(root_id, child_id)
            return root_id
        else:
            # For primitive values (int, float, bool, str)
            return self.add_node(str(node))

    def render(self, filename='ast'):
        if self.ast is not None:
            self.visit(self.ast)
        self.graph.render(filename, view=False)
        return filename + '.png'

def draw_ast(ast, filename='ast'):
    """
    Draw the AST using Graphviz
    
    Args:
        ast: The abstract syntax tree to visualize
        filename: Name of the output file (without extension)
        
    Returns:
        Path to the generated PNG file
    """
    visualizer = ASTVisualizer(ast)
    return visualizer.render(filename)