import re

import cdifflib
import networkx as nx


# two cases: child is a leaf (= text node), or another subtree
def is_leaf(node, g):
    return g.out_degree(node) == 0


def parse_tree(g, depth=0):
    left_texts = []
    right_texts = []
    # step 1: find root node
    root = [n for n, d in g.in_degree() if d == 0]

    # step 2: find all children of root node
    children = list(g.successors(root[0]))
    # always exactly two

    left_child = children[0]
    right_child = children[1]

    def get_subgraph(root_node):
        nodes = nx.descendants(g, root_node) | {root_node}
        return g.subgraph(nodes).copy()

    # case 1: both are leaves
    # end case of recursion, we always reach this eventually
    if is_leaf(left_child, g) and is_leaf(right_child, g):
        left_text = g.nodes[left_child]['text']
        right_text = g.nodes[right_child]['text']
        left_texts.append((left_text, depth))
        right_texts.append((right_text, depth))
    # case 2: only one is a leaf
    elif (not is_leaf(left_child, g) and is_leaf(right_child, g)) or (is_leaf(left_child, g) and not is_leaf(right_child, g)):
        text_node = left_child if is_leaf(left_child, g) else right_child
        subgraph_node = right_child if is_leaf(left_child, g) else left_child
        if is_leaf(left_child, g):
            left_texts.append((g.nodes[text_node]['text'], depth))
        else:
            right_texts.append((g.nodes[text_node]['text'], depth))

        # need to parse left child subtree
        # recursion case
        # fill up list
        subgraph = get_subgraph(subgraph_node)
        texts_l, texts_r = parse_tree(subgraph, depth + 1)
        if is_leaf(left_child, g):
            right_texts.extend(texts_l)
            right_texts.extend(texts_r)
        else:
            left_texts.extend(texts_l)
            left_texts.extend(texts_r)
    # case 3: both are subtrees
    elif not is_leaf(left_child, g) and not is_leaf(right_child, g):
        # need to parse both subtrees
        left_subgraph = get_subgraph(left_child)
        right_subgraph = get_subgraph(right_child)
        left_texts_l, left_texts_r = parse_tree(left_subgraph, depth + 1)
        right_texts_l, right_texts_r = parse_tree(right_subgraph, depth + 1)
        left_texts.extend(left_texts_l)
        left_texts.extend(left_texts_r)
        right_texts.extend(right_texts_l)
        right_texts.extend(right_texts_r)
    else:
        raise ValueError('this should be impossible')
    if depth == 0:
        left_concept = g.nodes[left_child]['concept']
        right_concept = g.nodes[right_child]['concept']
        return left_texts, right_texts, left_concept, right_concept, left_child, right_child
    return left_texts, right_texts


def normalize_text(text):
    text = re.sub(r'\s+', ' ', text)  # collapse multiple spaces
    text = re.sub(r'\s+([.,;:!?])', r'\1', text)  # remove space before punctuation
    text = re.sub(r'([.,;:!?])(?=\S)', r'\1 ', text)  # ensure space *after* punctuation if missing
    text = re.sub(r"\s+'", "'", text)  # remove space before apostrophes
    return text.strip()


def find_approximate_match_range(original_text, target_text, min_ratio=0.8):
    target_len = len(target_text)
    best_ratio = 0
    best_start = None

    for i in range(0, len(original_text) - target_len + 1):
        window = original_text[i:i + target_len]
        ratio = cdifflib.CSequenceMatcher(None, window, target_text).ratio()

        if ratio > best_ratio:
            best_ratio = ratio
            best_start = i

    if best_ratio >= min_ratio and best_start is not None:
        return best_start, best_start + target_len
    return -1, -1


def find_left_right_rst_graph(
        g,
        full_text
):
    left_texts, right_texts, left_concept, right_concept, left_child, right_child = parse_tree(g)
    left_text_full = ' '.join([t.strip() for t, _ in left_texts])
    right_text_full = ' '.join([t.strip() for t, _ in right_texts])
    left_text_full = normalize_text(left_text_full)
    right_text_full = normalize_text(right_text_full)

    start_l, end_l = find_approximate_match_range(full_text, left_text_full)
    start_r, end_r = find_approximate_match_range(full_text, right_text_full)
    return (start_l, end_l), (start_r, end_r), left_concept, right_concept, left_child, right_child
