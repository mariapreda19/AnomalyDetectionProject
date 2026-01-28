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


# --- TESTARE ---
if __name__ == "__main__":
    S = [
        ['A', 'A', 'B', 'C', 'A'],
        ['B', 'B', 'A']
    ]

    lz_tree_root = build_lz78_tree(S, verbose=True)


    def print_tree_with_probs(node, depth=0):
        indent = "    " * depth
        # Afișăm Simbolul, Contorul, P(nod) și P(muchie)
        info = f"Sym: {node.symbol} | Cnt: {node.count} | P(node): {node.node_prob:.4f} | P(edge): {node.edge_prob:.4f}"
        print(f"{indent}{info}")

        for child in node.children.values():
            print_tree_with_probs(child, depth + 1)


    print("\nStructura Arborelui cu Probabilități:")
    print_tree_with_probs(lz_tree_root)