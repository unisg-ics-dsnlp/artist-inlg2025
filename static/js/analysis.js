function stripHtmlTags(html) {
    const tempDiv = document.createElement('div');
    tempDiv.innerHTML = html;
    return tempDiv.textContent || tempDiv.innerText || '';
}

function analyze() {
    if (editorUpdating) {
        return;
    }
    editorUpdating = true;
    document.getElementById("editorspinner").style.display = "inline-block";
    document.getElementById("editorsubmit").style.disabled = true;
    // switch tab to Argumentation Dashboard
    openTab(event, 'tab_argumentation_dashboard');

    var editor = document.getElementById("editor");

    // editor.innerText takes <br> and <div>...</div> as new line tokens. Bellow, only the <br> tag is kept.
    editor.innerHTML = editor.innerHTML.replace("<div><br></div>", "<br>");
    //editor.innerHTML = editor.innerHTML.replace("<div>", "<br>");
    editor.innerHTML = editor.innerHTML.replace("</>div>", "");

    var value = editor.innerText;
    value = value.replace("\xa0", "");

    $.ajax({
        type: "POST",
        url: window.ajaxUrls.analyzePOST,
        data: {
            text: value,
            language: language,
            classifier: classifier_selection
        },
        success: function (json) {
            analysisResult = json;

            // save before highlighting
            unhighlightedTextArgumentation = document.getElementById('editor').innerHTML;
            // UPDATE
            editorUpdate(editor, value);
            isHighlightedAnalyze = true;
            argumentativeSunburst(analysisResult["count_claim"], analysisResult["count_majorclaim"], analysisResult["count_premise"], analysisResult["count_nonargumentative"]);
            produceFeedback(
                language,
                analysisResult['scores']['argumentative']['score'],
                analysisResult['scores']['helpful']['score'],
                //analysisResult['scores']['coherence']['score'],
                //analysisResult['scores']['unsupported']['score']
                0, 0  // TODO: debugging only
            );

            selectedClaim = null;
            detailedGraphUpdate();
            structureGraphUpdate();

            editorUpdating = false;
            document.getElementById("editorspinner").style.display = "none";
            document.getElementById("editorsubmit").style.disabled = false;

            if ((!analysisResult) || (analysisResult.elements.length <= 0)) {
                noArgumentationAlert();
            }

            doAmericanoScores(analysisResult['discourse_score'], value);

        },
        error: function (request, status, error) {
            console.log(request.responseText);
            editorUpdating = false;
            document.getElementById("editorspinner").style.display = "none";
            document.getElementById("editorsubmit").style.disabled = false;

            noArgumentationAlert(); // TODO this should be removed in the future when the server is fixed
        },
    });
}

function doAmericanoScores(discourseScore, text) {
    // this is supposed to called from analyze(), it's used to do the americano scores
    // not intended to be called on its own, its for use with the analyze() function only
    $.ajax({
        type: "POST",
        url: window.ajaxUrls.americanoScores,
        data: {
            discourse_score: discourseScore,
            text: text
        },
        success: function (json) {
            argumentationBoxplot(json);
            document.getElementById('grade-feedback').style.display = "block";
            document.getElementById('argumentation-feedback').style.display = "block";
            document.getElementById('americano-feedback-placeholder').style.display = "none";
        }
    });
}

// Discourse
function discourse() {
    if (editorDiscourseUpdating) {
        return;
    }
    editorDiscourseUpdating = true;
    document.getElementById("editorspinner-discourse").style.display = "inline-block";
    document.getElementById("editorsubmit-discourse").style.disabled = true;
    // switch tab to Discourse Structure
    openTab(event, 'tab_discourse')

    var editor = document.getElementById("editor");

    // editor.innerText takes <br> and <div>...</div> as new line tokens. Bellow, only the <br> tag is kept.
    editor.innerHTML = editor.innerHTML.replace("<div><br></div>", "<br>");
    editor.innerHTML = editor.innerHTML.replace("<div>", "<br>");
    editor.innerHTML = editor.innerHTML.replace("</>div>", "");

    var value = editor.innerText;

    value = value.replace("\xa0", "");

    $.ajax({
        type: "POST",
        url: window.ajaxUrls.discourse,
        data: {
            text: value,
            language: language,
            expertMode: expertMode
        },
        success: function (json) {
            analysisResult = json;

            // UPDATE
            discourse_feedback(analysisResult);

            editorDiscourseUpdating = false;
            document.getElementById("editorspinner-discourse").style.display = "none";
            document.getElementById("editorsubmit-discourse").style.disabled = false;

            if (!analysisResult) {
                noArgumentationAlert();
            }

        },
        error: function (request, status, error) {
            console.log(request.responseText);
            editorDiscourseUpdating = false;
            document.getElementById("editorspinner-discourse").style.display = "none";
            document.getElementById("editorsubmit-discourse").style.disabled = false;

            noArgumentationAlert(); // TODO this should be removed in the future when the server is fixed
        }
    });
}


function llama3_feedback() {
    if (llamaResponseUpdating) {
        return;
    }
    let responseBox = document.getElementById("llama-response");
    let editor = document.getElementById("editor");

    llamaResponseUpdating = true;
    document.getElementById("llama-spinner").style.display = "inline-block";
    document.getElementById("llama-submit").style.disabled = true;

    let value = editor.innerText;
    value = value.replace("\xa0", "");
    let prompt = value;
    $.ajax({
        type: "POST",
        url: llama3FeedbackUrl,
        data: {
            'prompt': prompt,
        },
        success: function (json) {
            responseBox.innerHTML = json['suggestion'];
            llamaResponseUpdating = false;
            document.getElementById("llama-spinner").style.display = "none";
            document.getElementById("llama-submit").style.disabled = false;
        }
    })
}