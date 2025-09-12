causal_markers = ["since", "because", "as"]
consecutive_markers = ["thus", "thereby", "therefore"]
adversative_markers = [
    "instead of",
    "otherwise",
    "on the other hand",
    "on the one hand",
    "however",
    "but",
    "rather",
    "in turn",
]
concessive_markers = [
    "however",
    "nevertheless" "although",
    "even though",
    "whereby",
    "though",
]
conditional_markers = ["if", "whether", "provided", "when"]

argumentative_discourse_markers = (
        causal_markers
        + consecutive_markers
        + adversative_markers
        + concessive_markers
        + conditional_markers
)


def contains_causal_markers(sentence):
    for token in sentence:
        if token.text.lower() in causal_markers:
            return True

    return False


def contains_consecutive_markers(sentence):
    for token in sentence:
        if token.text.lower() in consecutive_markers:
            return True

    return False


def contains_adversative_markers(sentence):
    for token in sentence:
        if token.text.lower() in adversative_markers:
            return True

    return False


def contains_concessive_markers(sentence):
    for token in sentence:
        if token.text.lower() in concessive_markers:
            return True

    return False


def contains_conditional_markers(sentence):
    for token in sentence:
        if token.text.lower() in conditional_markers:
            return True

    return False


def contains_argumentative_markers(sentence):
    for token in sentence:
        if token.text.lower() in argumentative_discourse_markers:
            return True

    return False


def contains_first_person(sentence):
    token_list = [token.text.lower() for token in sentence]

    for t in token_list:
        if t in ("I", "me", "my", "mine", "myself"):
            # ("ich", "mich", "mir", "mein", "meine", "meiner", "meinen", "meinem", "meines"):
            return True

    return False
