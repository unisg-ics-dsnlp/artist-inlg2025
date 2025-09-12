import os
import pickle
from collections import Counter

import pandas as pd
from spacy.matcher import Matcher

from artist.artist_models.classifiers_components.contextual_features_en import thesis_context, rebuttal_context, \
    forward_context, backward_context, shared_noun_phrases, shared_verb_phrases
from artist.artist_models.classifiers_components.indicators_en import contains_causal_markers, \
    contains_conditional_markers, contains_adversative_markers, contains_consecutive_markers, \
    contains_concessive_markers, contains_argumentative_markers, contains_first_person
from artist.artist_models.classifiers_components.structural_features_en import get_sentence_length, \
    sentence_closes_with_question_marks
from artist.artist_models.classifiers_components.syntactic_features_en import num_of_subclauses, parse_tree_depth, \
    contains_adverb, contains_modal_verb, contains_verb, contains_ner, dep_tree_depth, get_tense
from util.spacy_models import NLP_EN

CURRENT_FILE_DIR = os.path.dirname(os.path.abspath(__file__))


def noun_chunks_en(sen):
    nouns = []
    for noun in sen.noun_chunks:
        nouns.append(noun)

    return nouns


def verb_phrases_en(sen):
    pattern = [{'POS': 'VERB', 'OP': '?'},
               {'POS': 'ADV', 'OP': '*'},
               {'POS': 'AUX', 'OP': '*'},
               {'POS': 'VERB', 'OP': '+'}]

    ### instantiate a Matcher instance
    matcher = Matcher(NLP_EN.vocab)
    matcher.add("Verb phrase", [pattern])

    ### call the matcher to find matches
    verbPhrases = [sen[start:end] for _, start, end in matcher(sen)]

    return ["This"]  # verbPhrases


def create_dataset_en(text, cv):
    f = []

    # read text
    # f_in = open("../Corpus/%s.txt" % i, "r")
    # text = f_in.read()

    doc = NLP_EN(text)

    sentences = [sent for sent in doc.sents]

    ### calculating the average tokens of a sentence - relative for Structural Features
    total = 0

    for p in range(len(sentences)):
        total += len(sentences[p])

    avg_sent_length = total / len(sentences)

    ### to be used in some contextual features (from shared_phrases) - can also be moved away from the dataframe
    ### into the features but that would mean sending unnecessarily sending a lot of sentences
    ### relative for Contextual Features
    intro_nouns = noun_chunks_en(sentences[0])
    conc_nouns = noun_chunks_en(sentences[len(sentences) - 1])
    intro_verbs = verb_phrases_en(sentences[0])
    conc_verbs = verb_phrases_en(sentences[len(sentences) - 1])

    ### extracting the number of subclauses from the whole document - relative for Syntactic Features
    total_subclauses = num_of_subclauses(doc)

    ### max dependency tree depth for the whole document - relative for Syntactic Features
    doc_parse_tree_depth = parse_tree_depth(doc)

    for j in range(len(sentences)):
        features = {}

        if sentences[j] is not None:

            sen = str(sentences[j])

            features["text"] = sen

            """ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ STRUCTURAL FEATURES ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ """

            ### newly added - greatly (!) increased accuracy
            if j == 0:
                features["is_first"] = True
            else:
                features["is_first"] = False

            if j == len(sentences) - 1:
                features["is_last"] = True
            else:
                features["is_last"] = False

            features["relative_position"] = j / len(sentences)
            features["number_preceding_components"] = j
            features["number_following_components"] = len(sentences) - j - 1
            features["token_ratio"] = len(sentences[j]) / avg_sent_length  # numeric
            features["sentence_length"] = get_sentence_length(sentences[j])  # numeric
            features["closing_question_mark"] = sentence_closes_with_question_marks(sentences[j])  # bool

            """ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ INDICATOR FEATURES ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ """

            features["causal_markers"] = contains_causal_markers(
                sentences[j])  # bool
            features["conditional_markers"] = contains_conditional_markers(
                sentences[j])  # bool
            features["adversative_markers"] = contains_adversative_markers(
                sentences[j])  # bool
            features["consecutive_markers"] = contains_consecutive_markers(
                sentences[j])  # bool
            features["concessive_markers"] = contains_concessive_markers(
                sentences[j])  # bool
            features["argumentative_discourse_markers"] = \
                contains_argumentative_markers(sentences[j])  # bool
            features["first_person"] = contains_first_person(sentences[j])  # bool

            """ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ CONTEXTUAL FEATURES ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ """

            ### newly added - looking for argumentation in the preceding component. if the component is
            ### the first sentence of the document, the values are the same as the next 4 features
            if j - 1 >= 0:
                features["preceding_thesis_indicator"] = thesis_context(str(sentences[j - 1]))
                features["preceding_rebuttal_inidcator"] = rebuttal_context(str(sentences[j - 1]))
                features["preceding_forward_context"] = forward_context(str(sentences[j - 1]))
                features["preceding_backward_context"] = backward_context(str(sentences[j - 1]))
            elif j == 0:
                features["preceding_thesis_indicator"] = False  # type_indicators.thesis_context(sen)
                features["preceding_rebuttal_inidcator"] = False  # type_indicators.rebuttal_context(sen)
                features["preceding_forward_context"] = False  # type_indicators.forward_context(sen)
                features["preceding_backward_context"] = False  # type_indicators.backward_context(sen)

            ### newly added
            features["thesis_indicator"] = thesis_context(sen)  # bool
            features["rebuttal_indicator"] = rebuttal_context(sen)  # bool
            features["forward_context"] = forward_context(sen)  # bool
            features["backward_context"] = backward_context(sen)  # bool

            ### newly added - looking for argumentation in the following component. if the component is
            ### the last sentence of the document, the values are the same as the previous 4 features
            if j + 1 <= len(sentences) - 1:
                features["following_thesis_indicator"] = thesis_context(str(sentences[j + 1]))
                features["following_rebuttal_inidcator"] = rebuttal_context(str(sentences[j + 1]))
                features["following_forward_context"] = forward_context(str(sentences[j + 1]))
                features["following_backward_context"] = backward_context(str(sentences[j + 1]))
            elif j == len(sentences) - 1:
                features["following_thesis_indicator"] = False  # type_indicators.thesis_context(sen)
                features["following_rebuttal_inidcator"] = False  # type_indicators.rebuttal_context(sen)
                features["following_forward_context"] = False  # type_indicators.forward_context(sen)
                features["following_backward_context"] = False  # type_indicators.backward_context(sen)

            ### comparing noun chunks of component with noun chunks in first and last sentences of essay, return
            ### the number of matches
            features["intro_shared_noun_chunks"] = shared_noun_phrases(sentences[j],
                                                                       intro_nouns)  # numeric
            features["conc_shared_noun_chunks"] = shared_noun_phrases(sentences[j],
                                                                      conc_nouns)  # numeric

            ### comparing verb phrases of component with verb phrases in first and last sentences of essay, return
            ### the number of matches
            features["intro_shared_verb_phrases"] = shared_verb_phrases(sentences[j],
                                                                        intro_verbs)  # numeric
            features["conc_shared_verb_phrases"] = shared_verb_phrases(sentences[j],
                                                                       conc_verbs)  # numeric

            ### the number of total nouns and verb phrases in the introduction and conclusion sentences
            features["intro_noun_chunks"] = len(intro_nouns)
            features["conc_noun_chunks"] = len(conc_nouns)
            features["intro_verb_phrases"] = len(intro_verbs)
            features["conc_verb_phrases"] = len(conc_verbs)

            """ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ SYNTACTIC AND OTHER FEATURES ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ ~~~ """

            features["contains_adverb"] = contains_adverb(sentences[j])  # bool
            features["contains_modal"] = contains_modal_verb(sentences[j])  # bool
            features["contains_verb"] = contains_verb(sentences[j])  # bool
            features["contains_named_entities"] = contains_ner(sentences[j])  # bool

            ### newly added
            features["parse_tree_depth"] = doc_parse_tree_depth  # numeric
            features["sentence_dependency_depth"] = dep_tree_depth(sentences[j])
            features["tense"] = get_tense(
                sentences[j])  # numeric {"-1": past, "0": present, "1": future}
            features["number_of_subclauses"] = total_subclauses  # numeric

            # features["pos"] = pos.get_pos_tags(sen)
            # features["dep"] = dependency.get_dep_tags(sen)
            # features["ner"] = ner.get_ner(sen) # used above as a boolean feature

            f.append(features)

    df = pd.DataFrame.from_dict(f)

    X1 = cv.transform(df.text)
    df = df.drop(columns='text')
    count_vect_df = pd.DataFrame(X1.todense(), columns=cv.get_feature_names_out())

    combined_df = pd.concat([df, count_vect_df], axis=1)

    return combined_df


def predict_english(
        texts: list[str]
):
    if type(texts) is not list:
        texts = [texts]
    out = []
    model_path = os.path.join(CURRENT_FILE_DIR, '..', '..', '..', '..', 'artist', 'artist_models', 'models', 'linear_SVC_english')
    with open(os.path.join(model_path, 'linear_SVC.pkl'), 'rb') as f:
        loaded_model = pickle.load(f)

    # loaded_model = pickle.load(open("../../../english_model/models/linear_SVC/linear_SVC.pkl", 'rb'))
    with open(os.path.join(model_path, 'count_vectorizer_linear_SVC.pkl'), 'rb') as f:
        loaded_count_vectorizer = pickle.load(f)
    for text in texts:
        # split into sentences
        # TODO: build this
        preds = predict_svc_english(text, loaded_model, loaded_count_vectorizer)
        preds = [x for x in preds]
        out.append(preds)
    return out


def predict_svc_english(
        text,
        loaded_model,
        loaded_count_vectorizer
):
    X_unseen = create_dataset_en(text, loaded_count_vectorizer)
    pred = loaded_model.predict(X_unseen)
    return pred
