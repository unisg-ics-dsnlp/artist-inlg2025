import pyphen
import spacy
import textstat

from artist.americano_scores import calculate_americano_scores
from artist.artist_models.classifiers_components.contextual_features_en import forward_context as forward_context_en, \
    backward_context as backward_context_en, rebuttal_context as rebuttal_context_en, \
    thesis_context as thesis_context_en
from artist.artist_models.classifiers_components.predictions.predict_svc_en import predict_english
from direct.direct import DirectPrompt
from util.spacy_models import NLP_EN


def predict_components(text_input, lan, start_id, start_char, cls):
    # sentences = nltk.tokenize.sent_tokenize(text_input)
    # sentences = [sent.string.strip() for sent in doc.sents]

    if lan == "English":
        if cls == 'svc_en':
            predictions = predict_english(text_input)
        else:
            raise NotImplementedError('Only svc_en classifier is supported for now in predict_components')
        doc = NLP_EN(text_input)
    else:
        raise NotImplementedError('Language not supported in predict_components')

    sentences = [sent.text for sent in doc.sents]

    count = 0
    id_count = start_id + 1
    elements = []
    argumentative_length = 0.0
    non_argumentative_length = 0.0
    count_claim = 0
    count_majorclaim = 0
    count_premise = 0
    count_nonargumentative = 0

    # TODO: check if this is correct!
    predictions = predictions[0]

    for p in predictions:
        # print(p)
        if p == "Claim":
            length = len([t for t in NLP_EN(sentences[count])])
            count_claim += length
            argumentative_length += length
            elements.append(
                {
                    "id": id_count,
                    "label": "claim",
                    "start": text_input.find(sentences[count]) + start_char,
                    "length": len(sentences[count]),
                    "text": sentences[count],
                    "confidence": 1.0,
                }
            )

        elif p == "Premise":
            length = len([t for t in NLP_EN(sentences[count])])
            count_premise += length
            argumentative_length += length
            elements.append(
                {
                    "id": id_count,
                    "label": "premise",
                    "start": text_input.find(sentences[count]) + start_char,
                    "length": len(sentences[count]),
                    "text": sentences[count],
                    "confidence": 1.0,
                }
            )
        elif p == "MajorClaim":
            length = len([t for t in NLP_EN(sentences[count])])
            count_majorclaim += length
            argumentative_length += length
            elements.append(
                {
                    "id": id_count,
                    "label": "majorClaim",
                    "start": text_input.find(sentences[count]) + start_char,
                    "length": len(sentences[count]),
                    "text": sentences[count],
                    "confidence": 1.0,
                }
            )

        else:
            length = len([t for t in NLP_EN(sentences[count])])
            count_nonargumentative += length
            non_argumentative_length += length

        count += 1
        id_count += 1

    return elements, argumentative_length, non_argumentative_length, count_claim, count_majorclaim, count_premise, count_nonargumentative


"""
    English readability index - handled with a library
"""


def get_readability(text):
    return textstat.flesch_reading_ease(text)
    # r = readability.Readability(text)
    # fk = r.flesch_kincaid()

    # return fk.score


def count_syllables(token):
    # TODO: pass this as function argument (or use linguaf?)
    dic = pyphen.Pyphen(lang="de")
    split_token = dic.inserted(token)
    syllables = split_token.split("-")
    return len(syllables)


"""
    English discourse markers
"""


def get_discourse_coherence_EN(text):
    # TODO: pass this as function argument
    nlp_EN = spacy.load("en_core_web_sm")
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
        "nevertheless",
        "although",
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

    doc = nlp_EN(text)
    tokens = [token.text.lower() for token in doc]

    counter = 0
    for t in tokens:
        if t in argumentative_discourse_markers:
            counter += 1

    sentences = [sent.text for sent in doc.sents]

    return counter, sentences


def do_analyze(text, lan, sentence_count, char_count, cls):
    scores = {}

    # elements
    elements, argumentative_length, non_argumentative_length, count_claim, count_majorclaim, count_premise, count_nonargumentative = predict_components(
        text, lan, sentence_count, char_count, cls
    )
    elements = sorted(elements, key=lambda e: e["start"])

    # relations
    # relations = relations_heuristic_context_transformers(
    #    elements, lan, ["neutral", "contradicts"]
    # )
    if cls == "svc_en":
        relations = relations_heuristic_context_pilot(elements, lan)
    else:
        raise NotImplementedError('Only svc_en classifier is supported for now')

    # unsupported relations
    number_of_claims, number_of_unsupported_claims = unsupported_claims(
        elements, relations
    )

    # scores
    score_argumentative = argumentative_length / (
            argumentative_length + non_argumentative_length
    )

    if len(get_discourse_coherence_EN(text)[1]) - 1 > 0:
        score_discourse = get_discourse_coherence_EN(text)[0] / (
                len(get_discourse_coherence_EN(text)[1]) - 1
        )
    else:
        score_discourse = 0

    score_readability = get_readability(text) / 100

    if number_of_claims > 0:
        score_unsupported = number_of_unsupported_claims / number_of_claims
    else:
        score_unsupported = 0

    scores["argumentative"] = {
        "description": "Argumentative",
        "score": score_argumentative,
        "details": argumentative_text(score_argumentative, lan),
    }
    scores["helpful"] = {
        "description": "Readability",
        "score": score_readability,
        "details": readability_text(score_readability, lan),
    }
    scores["unsupported"] = {
        "description": "Unsupported Ratio",
        "score": 1 - score_unsupported,
        "details": unsupported_text(score_unsupported, lan),
    }
    elements_dict = {
        "elements": elements,
        "relations": relations,
        "scores": scores,
        'count_claim': count_claim,
        'count_majorclaim': count_majorclaim,
        'count_premise': count_premise,
        'count_nonargumentative': count_nonargumentative,
        'discourse_score': score_discourse
    }
    return elements_dict


def unsupported_claims(elements, relations):
    number_of_claims = 0
    number_of_unsupported_claims = 0
    for e in elements:
        if e["label"] == "claim" or e["label"] == "majorClaim":
            # print("claim found")
            number_of_claims += 1
            supported = False

            for r in relations:
                # print(e['id'], r['srcElem'], r['trgElem'])
                if r["srcElem"] == e["id"] or r["trgElem"] == e["id"]:
                    supported = True
                    break
            if not supported:
                number_of_unsupported_claims += 1
    # print("number claims: ", number_of_claims)
    # print("number unsupported claims: ", number_of_unsupported_claims)

    return number_of_claims, number_of_unsupported_claims


def relations_heuristic_context_pilot(elements, lan):
    temp_relations = []
    major_claims = []
    claims = []
    premises = []

    """
        Creating a list for major claims, claims and premises. Each list contains:
        - major_claims list - a tuple with two elements:
            1. The major claim as is in the elements list
            2. A dict with two values:
                + 'previous': the claim that is preceding this major claim (None if not existing)
                + 'next': the claim that is following this major claim (None if not existing)

        - claims list - a tuple with two elements:
            1. The claim as is in the elements list
            2. A dict with two values:
                + 'prev_premise': the premise that is preceding this claim (None if not existing)
                + 'next_premise': the premise that is following this claim (None if not existing)
                + 'prev_major_claim': the major claim preceding this claim (None if not existing)
                + 'next_major_claim': the major claim following this claim (None if not existing)

        - premises list - a tuple with two elements:
            1. The premise as is in the elements list
            2. A dict with two values:
                + 'previous': the claim or major claim that is preceding this premise (None if not existing)
                + 'next': the claim or major claim that is following this premise (None if not existing)
    """

    for i in range(len(elements)):
        ### Major Claims
        if elements[i]["label"] == "majorClaim":
            prev_claim = None
            next_claim = None

            for elem in elements[i::-1]:
                if elem["label"] == "claim":
                    prev_claim = elem["id"]
                    break

            for elem in elements[i:]:
                if elem["label"] == "claim":
                    next_claim = elem["id"]
                    break

            relative_premises = {"previous": prev_claim, "next": next_claim}
            major_claims.append((elements[i], relative_premises))

        ### Claims
        if elements[i]["label"] == "claim":
            prev_premise = None
            next_premise = None
            prev_major_claim = None
            next_major_claim = None

            for elem in elements[i::-1]:
                if elem["label"] == "premise":
                    prev_premise = elem["id"]
                    break
                elif elem["label"] == "majorClaim":
                    prev_major_claim = elem["id"]
                    break

            for elem in elements[i:]:
                if elem["label"] == "premise":
                    next_premise = elem["id"]
                    break
                elif elem["label"] == "majorClaim":
                    next_major_claim = elem["id"]
                    break

            relative_premises = {
                "prev_premise": prev_premise,
                "next_premise": next_premise,
                "prev_major_claim": prev_major_claim,
                "next_major_claim": next_major_claim,
            }
            claims.append((elements[i], relative_premises))

        ### Premises
        elif elements[i]["label"] == "premise":
            prev_claim = None
            next_claim = None

            for elem in elements[i::-1]:
                if elem["label"] == "claim":
                    prev_claim = elem["id"]
                    break

            for elem in elements[i:]:
                if elem["label"] == "claim":
                    next_claim = elem["id"]
                    break

            relative_claims = {"previous": prev_claim, "next": next_claim}
            premises.append((elements[i], relative_claims))

    """ 
        Will contain all the used premises from the first iteration (see below) and exclude them from the second
        iteration (see below).
        If this is not done, a complex web of relations may be created for some documents (maybe we can use it with
        more complex relations).
    """
    # used_premises_ids = []

    if lan == "English":
        """
        Iterating over all major claims. If the type indicators bellow exist in each major claim, then a claim
        will be assigned to the major claim in the relations list. Overview of the iteration:

        - If forward context exists in major claim:
            + Assign the following claim as a supporting element

        - If backward, rebuttal or thesis context exists in claim:
            + Assign the preceding claim as a supporting element
        """

        for majorClaim in major_claims:
            if forward_context_en(majorClaim[0]["text"]):
                if majorClaim[1]["next"] is not None:
                    temp_relations.append(
                        {
                            "srcElem": majorClaim[1]["next"],
                            "trgElem": majorClaim[0]["id"],
                            "label": "supports",
                            "confidence": 1.0,
                        }
                    )

            if (
                    backward_context_en(majorClaim[0]["text"])
                    or rebuttal_context_en(majorClaim[0]["text"])
                    or thesis_context_en(majorClaim[0]["text"])
            ):
                if majorClaim[1]["previous"] is not None:
                    temp_relations.append(
                        {
                            "srcElem": majorClaim[1]["previous"],
                            "trgElem": majorClaim[0]["id"],
                            "label": "supports",
                            "confidence": 1.0,
                        }
                    )

        """ 
            Iterating over all claims. If the type indicators bellow exist in each claim, then a premise will
            be assigned to the claim in the relations list. Overview of the iteration:

            - If forward context exists in claim:
                + Assign the premise that follows as a supporting element
                + Assign this claim as support to the following major claim
            - If forward, backward or rebuttal context exists in claim:
                + Assign the preceding premise as a supporting element
                + Assign this claim as support to the preceding major claim
            - In any other case:
                + Assign this claim as support to the preceding major claim
        """

        for claim in claims:
            if forward_context_en(claim[0]["text"]):
                if claim[1]["next_premise"] is not None:
                    temp_relations.append(
                        {
                            "srcElem": claim[1]["next_premise"],
                            "trgElem": claim[0]["id"],
                            "label": "supports",
                            "confidence": 1.0,
                        }
                    )
                    # used_premises_ids.append(claim[1]['next_premise'])

                if claim[1]["next_major_claim"] is not None:
                    temp_relations.append(
                        {
                            "srcElem": claim[0]["id"],
                            "trgElem": claim[1]["next_major_claim"],
                            "label": "supports",
                            "confidence": 1.0,
                        }
                    )

            if (
                    backward_context_en(claim[0]["text"])
                    or rebuttal_context_en(claim[0]["text"])
                    or thesis_context_en(claim[0]["text"])
            ):
                if claim[1]["prev_premise"] is not None:
                    temp_relations.append(
                        {
                            "srcElem": claim[1]["prev_premise"],
                            "trgElem": claim[0]["id"],
                            "label": "supports",
                            "confidence": 1.0,
                        }
                    )
                    # used_premises_ids.append(claim[1]['prev_premise'])
                if claim[1]["prev_major_claim"] is not None:
                    temp_relations.append(
                        {
                            "srcElem": claim[0]["id"],
                            "trgElem": claim[1]["prev_major_claim"],
                            "label": "supports",
                            "confidence": 1.0,
                        }
                    )

            else:
                if claim[1]["prev_major_claim"] is not None:
                    temp_relations.append(
                        {
                            "srcElem": claim[0]["id"],
                            "trgElem": claim[1]["prev_major_claim"],
                            "label": "supports",
                            "confidence": 1.0,
                        }
                    )

        """
            Iterating over the previously unused premises. For each premise that has not yet been used, the following
            rules apply:

            - If forward context exists in the premise:
                + The next claim is assigned a relation with this premise
            - If backward, rebuttal or a combination of thesis context and a relative position <0.8 out of 1:
                + The previous claim is assigned a relation with this premise
            - If thesis context exists and the relative position is >= 0.8:
                + The next claim is assigned a relation with this premise
            - In any other case:
                + The current premise is assigned to the previous claim

            (For points 2 and 3, the relative position is calculated by dividing the index pf the current element in
            the elements list by the length of the elements list. This is done to account for premises that are 
            close to the end of the document supporting the conclusion.)
        """

        for premise in premises:
            # if premise[0]['id'] not in set(used_premises_ids):
            if forward_context_en(premise[0]["text"]):
                if premise[1]["next"] is not None:
                    temp_relations.append(
                        {
                            "srcElem": premise[0]["id"],
                            "trgElem": premise[1]["next"],
                            "label": "supports",
                            "confidence": 1.0,
                        }
                    )

            if (
                    backward_context_en(premise[0]["text"])
                    or rebuttal_context_en(premise[0]["text"])
                    or thesis_context_en(premise[0]["text"])
            ):
                if premise[1]["previous"] is not None:
                    temp_relations.append(
                        {
                            "srcElem": premise[0]["id"],
                            "trgElem": premise[1]["previous"],
                            "label": "supports",
                            "confidence": 1.0,
                        }
                    )

            if premise[1]["previous"] is not None:
                temp_relations.append(
                    {
                        "srcElem": premise[0]["id"],
                        "trgElem": premise[1]["previous"],
                        "label": "supports",
                        "confidence": 1.0,
                    }
                )
    else:
        raise NotImplementedError('Language not supported in relations_heuristic_context_pilot')

    # Check to remove duplicate relations
    # pycharm complains this is unreachable, but i dont see why? should be fine??
    relations = []
    for val in temp_relations:
        if val not in relations:
            relations.append(val)

    return relations


def process_text_input(in_text, lan, cls):
    return do_analyze(in_text.replace("\n", " "), lan, 0, 0, cls)


def discourse_text(score, lan):
    text = ""
    if lan == "English":
        if score <= 0.4:
            text = "Coherence is measured by the recognized links between your claims and your premises.<br> Try to find examples, facts, or explanations to support each claim. Use connecting words (so-called connectors) to increase the coherence of your text."
        elif score <= 0.8:
            text = "The coherence of your text is good. Your statements are generally supported by premises.<br> To further increase coherence, try using clearer connecting words between statements."
        else:
            text = "Your text is well coherent."
    return text


def persuasion_text(score, lan):
    text = ""
    if lan == "English":
        if score <= 4:
            text = "Your text is not very persuasive. Try to use more convincing arguments and support them with evidence."
        elif score <= 8:
            text = "Your text is somewhat persuasive, but there is room for improvement. Consider addressing counterarguments and providing more evidence to strengthen your position."
        else:
            text = "Your text is highly persuasive and effectively supports your arguments."
    return text


def do_americano_scores(
        text,
        score_discourse
):
    direct = DirectPrompt('llama3')
    formatted_prompts_coherence, formatted_prompts_persuasion, results_coherence, results_persuasion, scores_coherence, scores_persuasion, avgs_coherence, avgs_persuasion = calculate_americano_scores(
        direct,
        num_runs=50,
        texts=[text]
    )

    scores = dict()
    scores["coherence"] = {
        "description": "Coherence",
        "score": avgs_coherence[0],
        "details": discourse_text(score_discourse, 'English'),
    }
    scores['persuasion'] = {
        "description": "Persuasion",
        "score": avgs_persuasion[0],
        "details": persuasion_text(avgs_persuasion[0], 'English'),
    }

    elements_dict = {
        'scores': scores,
        'avgs_coherence': avgs_coherence[0],
        'avgs_persuasion': avgs_persuasion[0],
        'scores_coherence': scores_coherence,
        'scores_persuasion': scores_persuasion
    }
    return elements_dict


def argumentative_text(score, lan):
    text = ""
    if lan == "English":
        if score <= 0.4:
            text = "You need to keep working on your argumentation structure. Try writting more Premises, Claims and Major Claims to improve the argumentation structure of your text."
        elif score <= 0.8:
            text = "There is structure in your argumentation, but further improvements can be made. Try supporting unsupported Claims with Premises and Major Claims with Claims to improve your argumentation structure."
        else:
            text = "There is a strong argumentation structure in your text."
    return text


def readability_text(score, lan):
    text = ""
    if lan == "English":
        if score <= 0.4:
            text = "Try to form shorter sentences and use simpler words to increase the readability of your text."
        elif score <= 0.8:
            text = "The readability of your text is good. Nevertheless, try to formulate your statements more clearly and to form short concise sentences to improve the readability and thus the comprehensibility of your text even further."
        else:
            text = "Your text is easy to read."
    return text


def unsupported_text(score, lan):
    text = ""
    if lan == "English":
        if score <= 0.4:
            text = "The unsupported ratio of your text is measured by the proportion of supported arguments in your text. Try to add more arguments and support them with premises to make your text more convincing."
        elif score <= 0.8:
            text = "The claims in your text are well supported. Try to pick up potential counter-arguments and refute them to make your text even more convincing."
        else:
            text = "Your text is highly persuasive."
    return text
