import math

def alpha_beta(node_name, is_max, alpha, beta, children_map, leaf_vals, pruned):
    if node_name not in children_map:
        return leaf_vals[node_name], [node_name]

    best_path = []
    if is_max:
        val = -math.inf
        for child in children_map[node_name]:
            child_val, child_path = alpha_beta(
                child, False, alpha, beta, children_map, leaf_vals, pruned
            )
            if child_val > val:
                val = child_val
                best_path = [node_name] + child_path
            alpha = max(alpha, val)
            if beta <= alpha:
                idx = children_map[node_name].index(child)
                for skipped in children_map[node_name][idx + 1 :]:
                    pruned.append(f"{node_name} -> {skipped}  (alpha={alpha}, beta={beta})")
                break
        return val, best_path
    else:
        val = math.inf
        for child in children_map[node_name]:
            child_val, child_path = alpha_beta(
                child, True, alpha, beta, children_map, leaf_vals, pruned
            )
            if child_val < val:
                val = child_val
                best_path = [node_name] + child_path
            beta = min(beta, val)
            if beta <= alpha:
                idx = children_map[node_name].index(child)
                for skipped in children_map[node_name][idx + 1 :]:
                    pruned.append(f"{node_name} -> {skipped}  (alpha={alpha}, beta={beta})")
                break
        return val, best_path
DEFAULT_LEAVES = [10, 9, 14, 18, 5, 4, 50, 3]

def build_readable_tree(leaves):
    n = len(leaves)
    if n < 2 or (n & (n - 1)) != 0:
        raise ValueError("Number of leaf values must be a power of 2 (e.g., 2, 4, 8).")

    depth = int(math.log2(n))
    leaf_names = [f"{v} (Leaf {i + 1})" for i, v in enumerate(leaves)]
    leaf_vals = {name: v for name, v in zip(leaf_names, leaves)}

    children_map = {}
    curr = leaf_names

    # Build bottom-up from parents of leaves up to Root
    for d in range(depth - 1, -1, -1):
        # At depth d: even depth = MAX, odd depth = MIN (for root at depth 0 = MAX)
        role = "MAX" if d % 2 == 0 else "MIN"
        next_level = []
        total_groups = len(curr) // 2

        for i in range(total_groups):
            left_child, right_child = curr[2 * i], curr[2 * i + 1]
            if d == 0:
                name = f"Root ({role})"
            elif total_groups == 2:
                side = "Left" if i == 0 else "Right"
                name = f"{side} {role}"
            else:
                name = f"{role} Group {i + 1}"

            children_map[name] = [left_child, right_child]
            next_level.append(name)

        curr = next_level

    return curr[0], children_map, leaf_vals

def main():
    raw = input(
        f"Enter comma-separated leaf values: "
    ).strip()
    leaves = [int(x.strip()) for x in raw.split(",")] if raw else DEFAULT_LEAVES

    root, tree, leaf_vals = build_readable_tree(leaves)
    pruned = []
    root_val, path = alpha_beta(
        root, True, -math.inf, math.inf, tree, leaf_vals, pruned
    )

    print(f"\nRoot Value (MAX): {root_val}")
    print(f"Optimal Path: {' -> '.join(path)}")
    print("Pruned Branches:")
    if pruned:
        for p in pruned:
            print(f"  - {p}")
    else:
        print("  None")

if __name__ == "__main__":
    main()
