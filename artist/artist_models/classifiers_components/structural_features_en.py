def sentence_closes_with_question_marks(sentence):
    if len(sentence) > 0:
        if sentence[-1].text == "?":
            return True

    return False


def get_sentence_length(text):
    # number_of_sentences = get_number_of_sentences(text)
    tokens = [token.text for token in text]

    return len(tokens)
