// Tabs switching

function openTab(evt, tabName) {
    var i, tabContent, tabButtons;

    tabContent = document.getElementsByClassName("tab-content");
    for (i = 0; i < tabContent.length; i++) {
        tabContent[i].classList.remove("active");
    }

    tabButtons = document.getElementsByClassName("tab-button");
    for (i = 0; i < tabButtons.length; i++) {
        tabButtons[i].classList.remove("active");
        document.getElementById("button_" + tabName).classList.add("active");
    }

    document.getElementById(tabName).classList.add("active");
    evt.currentTarget.classList.add("active");

    if (tabName === 'tab_argumentation_dashboard') {
        // hide text-input-dashboard-discourse, show text-input-dashboard
        document.getElementById("text-input-dashboard-discourse").style.display = "none";
        document.getElementById("text-input-dashboard").style.display = "block";

        // if (highlightedTextArgumentation) {
        //     // reset editor content to highlightedTextArgumentation
        //     let editor = document.getElementById("editor");
        //     // set highlighted text
        //     editor.innerHTML = highlightedTextArgumentation;
        // }

    } else if (tabName === 'tab_discourse') {
        // check if unhighlightedTextArgumentation is not null
        if (unhighlightedTextArgumentation) {
            // reset editor content to unhighlightedTextArgumentation
            let editor = document.getElementById("editor");
            // save highlighted text - NOT the UNhighlighted text!! this here MUST be highlighted!
            highlightedTextArgumentation = editor.innerHTML;
            editor.innerHTML = stripHtmlTags(editor.innerHTML);
            // set unhighlightedTextArgumentation to null
            unhighlightedTextArgumentation = null;
        }

        // hide text-input-dashboard, show text-input-dashboard-discourse
        document.getElementById("text-input-dashboard").style.display = "none";
        document.getElementById("text-input-dashboard-discourse").style.display = "block";
    }

    // clear all majorClaim, claim and premise classes to remove highlighting when switching tabs
    let elements = document.querySelectorAll('.majorClaim, .claim, .premise');
    elements.forEach(function (elem) {
        elem.classList.remove('majorClaim', 'claim', 'premise');
    });
}

// Open the first tab by default
document.getElementById("tab_init").classList.add("active");
// document.getElementsByClassName("tab-button")[0].classList.add("active");