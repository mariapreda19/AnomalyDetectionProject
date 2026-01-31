class LZ78Node:
    def __init__(self, symbol=None, parent=None):
        self.symbol = symbol
        self.children = {}
        self.count = 1  # Initial count for leaf nodes
        self.parent = parent

        # --- Proprietăți Noi ---
        self.node_prob = 0.0  # P(node)
        self.edge_prob = 0.0  # P(edge from parent to this node)

    def is_leaf(self):
        return len(self.children) == 0

    def update_internal_count(self):
        if not self.is_leaf():
            #  Internal node's counter is sum of children
            self.count = sum(child.count for child in self.children.values())

        if self.parent:
            self.parent.update_internal_count()


def calculate_probabilities_recursive(node, total_leaves_i):
    """
     Compute P(nod) and P(muchie) for the given node and its children recursively.
    """

    # 1. Calcul Probabilitate Nod: Count / Total_Frunze (i)
    #  "ratio between its counter and current i"
    if total_leaves_i > 0:
        node.node_prob = node.count / total_leaves_i
    else:
        node.node_prob = 0

    # 2. Calcul Probabilitate Muchie (Incoming Edge): Count_Node / Count_Parent
    #  "ratio between the counter of symbol s_{t+1} and ... s_{t}"
    if node.parent and node.parent.count > 0:
        node.edge_prob = node.count / node.parent.count
    else:
        # Rădăcina nu are muchie de intrare relevantă (sau e 1.0)
        node.edge_prob = 1.0

    # 3. Recurrence
    for child in node.children.values():
        calculate_probabilities_recursive(child, total_leaves_i)


def build_lz78_tree(S, verbose=False):
    alphabet = set()
    for sequence in S:
        for symbol in sequence:
            alphabet.add(symbol)
    alphabet = list(alphabet)

    # 1. Initialization [cite: 114]
    root = LZ78Node(symbol="ROOT")
    root.count = 0

    for symbol in alphabet:
        root.children[symbol] = LZ78Node(symbol=symbol, parent=root)

    root.update_internal_count()

    # 2. Processing Training Set
    for sequence in S:
        current_node = root
        for symbol in sequence:
            if symbol in current_node.children:
                current_node = current_node.children[symbol]

                # [cite: 116] Once a leaf-node is reached...
                if current_node.is_leaf():
                    # Extend tree
                    for new_sym in alphabet:
                        current_node.children[new_sym] = LZ78Node(symbol=new_sym, parent=current_node)

                    current_node.update_internal_count()

                    # [cite: 126] Return to root
                    current_node = root

    # --- PAS NOU: Calculul Probabilităților ---
    # "i is the total number of leaf-nodes" [cite: 118]
    # Deoarece root.count este suma copiilor, si recursiv ajunge la frunze (care sunt 1),
    # root.count este exact i.
    total_leaves_i = root.count

    if verbose:
        print(f"Total leaves (i): {total_leaves_i}")

    calculate_probabilities_recursive(root, total_leaves_i)

    return root

def predict_sequence_probability(tree_root, sequence):
    """
    Predict the probability of a given sequence using the LZ78 tree.
    The probability is computed as the product of edge probabilities along the path.
    """
    current_node = tree_root
    #print(current_node.children)
    probability = 1.0

    for symbol in sequence:
        if symbol in current_node.children:
           # print(f"At node: {current_node.symbol}, looking for symbol: {symbol}")
            next_node = current_node.children[symbol]
            probability *= next_node.edge_prob
            current_node = next_node
            # print the path for debugging
            #print(f"Traversing to symbol: {symbol}, Edge Prob: {next_node.edge_prob}, Cumulative Prob: {probability}, "
                  #f"with children {list(current_node.children.keys())}")
            if current_node.is_leaf():
                #print(f"Reached leaf at symbol: {current_node.symbol}, resetting to root.")
                # If we reach a leaf, we go back to root
                current_node = tree_root
        else:
            #print(f"Symbol {symbol} not in the alphabet. Stopped at current node {current_node.symbol}.")
            probability = 0.0
            break


    return probability


# --- TESTARE ---
if __name__ == "__main__":
    S = [
        ['A', 'A', 'B', 'C', 'A'],
        ['B', 'B', 'A']
    ]

    lz_tree_root = build_lz78_tree(S, verbose=True)


    def print_tree_with_probs(node, depth=0):
        indent = "    " * depth
        info = f"Sym: {node.symbol} | Cnt: {node.count} | P(node): {node.node_prob:.4f} | P(edge): {node.edge_prob:.4f}"
        print(f"{indent}{info}")

        for child in node.children.values():
            print_tree_with_probs(child, depth + 1)


    print("\nLZ78 Tree with Probabilities:")
    print_tree_with_probs(lz_tree_root)

    T = ['A', 'B', 'C']

    prob = predict_sequence_probability(lz_tree_root, T)
    print(prob)

