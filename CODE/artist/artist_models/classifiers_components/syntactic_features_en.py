def num_of_subclauses(doc):
    chunks = []
    seen = set()

    for sent in doc.sents:
        heads = [cc for cc in sent.root.children if cc.dep_ == "conj"]

        for head in heads:
            words = [ww for ww in head.subtree]
            for word in words:
                seen.add(word)
            chunk = " ".join([str(ww) for ww in words])
            chunks.append((head.i, chunk))

        unseen = [ww for ww in sent if ww not in seen]
        chunk = " ".join([str(ww) for ww in unseen])
        chunks.append((sent.root.i, chunk))

    # chunks = sorted(chunks, key=lambda x: x[0])
    return len(chunks)


def root_depth(node, depth, depths=None):
    if depths is None:
        depths = {}
    depths[node.orth_] = depth
    if node.n_lefts + node.n_rights > 0:
        return [root_depth(child, depth + 1, depths) for child in node.children]
    return depths


def parse_tree_depth(doc, depths=None):
    if depths is None:
        depths = {}
    [root_depth(sent.root, 0, depths) for sent in doc.sents]
    return max(depths.values())


def dep_root_depth(node, depth, depths):
    depths[node.orth_] = depth
    if node.n_lefts + node.n_rights > 0:
        return [dep_root_depth(child, depth + 1, depths) for child in node.children], depths
    return None


def dep_tree_depth(sen):
    depths = {}
    dep_root_depth(sen.root, 0, depths)
    return max(depths.values())


def contains_adverb(sentence):
    pos_list = [token.tag_ for token in sentence]

    for p in pos_list:  ### changed it to tag_
        if p == 'RB':
            return True

    return False


def contains_modal_verb(sentence):
    pos_list = [token.tag_ for token in sentence]

    for p in pos_list:
        if p == 'MD':
            return True

    return False


def contains_verb(sentence):
    verb_tag_list = ["VB", "VBD", "VBG", "VBG", "VBN", "VBP", "VBZ"]
    pos_list = [token.tag_ for token in sentence]

    for p in pos_list:
        if p in verb_tag_list:
            return True

    return False


def get_ner(sentence):
    # for ent in sentence.ents:
    # print(ent.text, ent.start_char, ent.end_char, ent.label_)

    ner_list = [ent.label_ for ent in sentence.ents]
    return ner_list


def contains_ner(sentence):
    ner_list = get_ner(sentence)

    if len(ner_list) > 0:
        return True

    return False


def get_tense(sentence):
    pos_list = [token.tag_ for token in sentence]

    for p in pos_list:
        if p in ('VBN', 'VBD'):
            return -1
        elif p in ('VBP', 'VBZ', 'VB'):
            return 1

    return 0
