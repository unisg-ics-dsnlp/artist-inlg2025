function produceFeedback(lan, scoreArgumentative, scoreReadability, scoreCoherence, scorePersuasiveness) {
    if (language == 'English') {
        if (((0.25 * scoreArgumentative) + (0.25 * scoreReadability) + (0.25 * scoreCoherence) + (0.25 * scorePersuasiveness)) <= 0.4) {
            document.getElementById('grade-feedback').innerHTML = "Significant improvements can be made in the text. Hover 'Details' by each score above to view some tips on how the text can be improved."
        } else if (((0.25 * scoreArgumentative) + (0.25 * scoreReadability) + (0.25 * scoreCoherence) + (0.25 * scorePersuasiveness)) <= 0.8) {
            document.getElementById('grade-feedback').innerHTML = "The text is quite strong across all score categories, but further improvements can be made. Hover 'Details' by each score above to view some tips on how the text can be improved."
        } else {
            document.getElementById('grade-feedback').innerHTML = "The text is strongly argumentative and comprehensive."
        }
    }
}

function hexToRgba(hex) {
    if (!hex) return null;

    // Remove #
    hex = hex.replace('#', '');

    if (hex.length === 6) {
        // No alpha
        const r = parseInt(hex.substring(0, 2), 16);
        const g = parseInt(hex.substring(2, 4), 16);
        const b = parseInt(hex.substring(4, 6), 16);
        return `rgba(${r},${g},${b},1.0)`;
    } else if (hex.length === 8) {
        // Includes alpha
        const r = parseInt(hex.substring(0, 2), 16);
        const g = parseInt(hex.substring(2, 4), 16);
        const b = parseInt(hex.substring(4, 6), 16);
        const a = parseInt(hex.substring(6, 8), 16) / 255;
        return `rgba(${r},${g},${b},${a.toFixed(2)})`;
    }

    return hex; // fallback
}

let subgraphsJson = null;


function highlightSubgraphs(start_l, end_l, start_r, end_r, text, relation, color, leftNucleus, relationExpert, relationSimple, colorExpert, colorSimple) {
    const segments = [
        {
            start: start_l,
            end: end_l,
            className: leftNucleus ? 'claimcolor nucleus' : ' majorClaimcolor satellite'
        },
        {
            start: start_r,
            end: end_r,
            className: leftNucleus ? 'majorClaimcolor satellite' : 'claimColor nucleus'
        }
    ].sort((a, b) => a.start - b.start);

    let result = '';
    let currentIndex = 0;

    for (let i = 0; i < segments.length; i++) {
        const seg = segments[i];
        result += text.slice(currentIndex, seg.start);
        const spanContent = text.slice(seg.start, seg.end);
        result += `<span class="${seg.className}">${spanContent}</span>`;
        if (i === 0) {
            result += `<span class="relation-label"
                            style="background-color: ${color}; padding: 0 4px; margin: 0 4px; border-radius: 3px; font-size: 0.85em;"
                            data-relation-expert="${relationExpert}"
                            data-relation-simple="${relationSimple}"
                            data-color-expert="${colorExpert}"
                            data-color-simple="${colorSimple}"
                        >&lt;${relation}&gt;</span>`;
        }
        currentIndex = seg.end;
    }

    result += text.slice(currentIndex);
    return result;
}

function clearRSTHighlight() {
    if (unhighlightedTextRST !== null) {
        document.getElementById('editor').innerHTML = unhighlightedTextRST;
        unhighlightedTextRST = null;  // reset unhighlightedText
    }
}

// add listener to the editor, triggers when it is being edited or clicked
document.getElementById('editor').addEventListener('input', function () {
    clearRSTHighlight();
});
document.getElementById('editor').addEventListener('click', function () {
    clearRSTHighlight();
});

// reset editor when it is clicked
document.getElementById('editor').addEventListener('click', function () {
    if (unhighlightedTextRST !== null && document.getElementById('editor').getAttribute('contenteditable') === 'false') {
        document.getElementById('editor').innerHTML = unhighlightedTextRST;
        unhighlightedTextRST = null;  // reset unhighlightedText
        document.getElementById('editor').setAttribute('contenteditable', 'true');  // re-enable editor
        document.getElementById('editor').style.backgroundColor = '';  // reset background color
    }
});

let leftNodeBorderActive = null;
let rightNodeBorderActive = null;

function rstHighlight(subgraph_id) {
    if (unhighlightedTextRST === null) {
        unhighlightedTextRST = document.getElementById('editor').innerHTML;
    }
    $.ajax({
        type: 'POST',
        url: window.ajaxUrls.rstHighlight,
        contentType: 'application/json',
        data: JSON.stringify({
            subgraph: subgraph_id,
            subgraphs_json: subgraphsJson,
            text: unhighlightedTextRST,
            expert_mode: expertMode
        }),
        success: function (json) {
            let startL = json['start_l'];
            let endL = json['end_l'];
            let startR = json['start_r'];
            let endR = json['end_r'];
            let color = json['color'];
            let text = json['text'];
            let relation = json['relation'];
            let leftNucelus = json['left_nucleus'];
            let relationExpert = json['relation_expert'];
            let relationSimple = json['relation_simple'];
            let colorExpert = json['color_expert'];
            let colorSimple = json['color_simple'];
            let updatedText = highlightSubgraphs(startL, endL, startR, endR, unhighlightedTextRST, relation, color, leftNucelus, relationExpert, relationSimple, colorExpert, colorSimple);
            let leftChild = json['left_child'];
            let rightChild = json['right_child'];

            let leftColor = leftNucelus ? "rgba(173, 216, 230, 1.0)" : "rgba(255, 165, 0, 1.0)";
            let rightColor = leftNucelus ? "rgba(255, 165, 0, 1.0)" : "rgba(173, 216, 230, 1.0)";

            // get nodes from cy for children, set border color to red
            if (cy) {
                leftNodeBorderActive = leftChild;
                rightNodeBorderActive = rightChild;
                const leftNode = cy.getElementById(leftChild);
                const rightNode = cy.getElementById(rightChild);

                const leftParent = leftNode.parent();
                const rightParent = rightNode.parent();

                const leftGroup = leftParent.nonempty() ? leftParent.id() : null;
                const rightGroup = rightParent.nonempty() ? rightParent.id() : null;

                if (leftGroup !== subgraph_id && rightGroup !== subgraph_id) {
                    leftNodeBorderActive = leftParent;
                    leftParent.style('border-color', leftColor);
                    leftParent.style('border-width', '2px');

                    rightNodeBorderActive = rightParent;
                    rightParent.style('border-color', rightColor);
                    rightParent.style('border-width', '2px');
                } else if (leftGroup !== subgraph_id) {
                    leftNodeBorderActive = leftParent;
                    leftParent.style('border-color', leftColor);
                    leftParent.style('border-width', '2px');

                    rightNodeBorderActive = rightNode;
                    rightNode.style('border-color', rightColor);
                    rightNode.style('border-width', '2px');
                } else if (rightGroup !== subgraph_id) {
                    rightNodeBorderActive = rightParent;
                    rightParent.style('border-color', rightColor);
                    rightParent.style('border-width', '2px');

                    leftNodeBorderActive = leftNode;
                    leftNode.style('border-color', leftColor);
                    leftNode.style('border-width', '2px');
                } else {
                    leftNodeBorderActive = leftNode;
                    leftNode.style('border-color', leftColor);
                    leftNode.style('border-width', '2px');

                    rightNodeBorderActive = rightNode;
                    rightNode.style('border-color', rightColor);
                    rightNode.style('border-width', '2px');
                }
            }
            document.getElementById('editor').innerHTML = updatedText;  // add highlighted text to editor
        }
    });
}

let cy = null;

function discourse_feedback(data) {
    subgraphsJson = data['subgraphs_json'];
    const container = document.getElementById('discourse-feedback');
    container.style.height = `${container.clientHeight}px`; // lock height
    container.style.overflow = 'hidden'; // suppress scrollbars
    // Register dagre layout plugin
    cytoscape.use(cytoscapeDagre);

    const elements = [];

    // Convert nodes with color
    data.nodes.forEach(node => {
        elements.push({
            data: {
                id: node.id,
                label: node.label || node.title || node.id,
                color: hexToRgba(node.color) || 'rgba(249,249,249,0.38)',  // fallback color
                ...(node.parent ? {parent: node.parent} : {}),
                ...(node.label_simple ? {label_simple: node.label_simple} : {}),
                ...(node.label_expert ? {label_expert: node.label_expert} : {}),
                ...(node.color_simple ? {color_simple: hexToRgba(node.color_simple)} : {}),
                ...(node.color_expert ? {color_expert: hexToRgba(node.color_expert)} : {})
            }
        });
    });

    // Convert edges
    data.edges.forEach(edge => {
        elements.push({
            data: {
                id: `${edge.from}_${edge.to}`,
                source: edge.from,
                target: edge.to,
                label: edge.label || ''
            }
        });
    });


    // check if cy is undefined
    if (cy) {
        cy.destroy(); // destroy existing instance if it exists
    } else {
        cytoscape.use(cytoscapeContextMenus);
    }
    // Create Cytoscape graph
    cy = cytoscape({
        container: document.getElementById('discourse-feedback'),
        elements: elements,
        minZoom: 0.2,
        maxZoom: 2,
        layout: {
            name: 'dagre',
            nodeDimensionsIncludeLabels: true,
            spacingFactor: 0.9,
            rankSep: 30,
            edgeSep: 10,
            nodeSep: 30,
            rankDir: 'TB',
        },
        style: [
            // Base compound style (must come first)
            {
                selector: '$node > node',
                style: {
                    'background-color': 'transparent',  // <?? remove background fill
                    'background-opacity': 0,
                    'border-width': 1,
                    'shape': 'roundrectangle',
                    'padding': '8px',
                    'label': '',
                    'text-opacity': 0,
                    'z-index': 0
                }
            },
            // Modifier for active compound
            {
                selector: '$node.context-active',
                style: {
                    'border-color': '#3399ff',
                    'border-width': 2
                }
            },
            // Regular node style
            {
                selector: 'node',
                style: {
                    'label': 'data(label)',
                    'text-valign': 'center',
                    'text-halign': 'center',
                    'background-color': 'data(color)',
                    'shape': 'round-rectangle',
                    'padding': '10px',
                    'font-size': '12px',
                    'color': '#000',
                    'text-wrap': 'wrap',
                    'text-max-width': 120
                }
            },
            // Edge style
            {
                selector: 'edge',
                style: {
                    'curve-style': 'bezier',
                    'target-arrow-shape': 'triangle',
                    'label': 'data(label)',
                    'font-size': '10px',
                    'line-color': '#ccc',
                    'target-arrow-color': '#ccc',
                    'color': '#666'
                }
            }
        ]
    });
    cy.fit({
        padding: 30,  // Optional: add some padding around the graph
        animate: true,
        animationDuration: 500
    });

    // node panning stuff - freeze nodes in place, but drag background/graph
    cy.nodes().ungrabify();

    let isPanning = false;
    let lastPanPosition = null;

    cy.on('mousedown', 'node', (event) => {
        isPanning = true;
        lastPanPosition = event.renderedPosition;
    });

    cy.on('mousemove', (event) => {
        if (!isPanning || !lastPanPosition) return;

        const currentPosition = event.renderedPosition;
        const dx = currentPosition.x - lastPanPosition.x;
        const dy = currentPosition.y - lastPanPosition.y;

        cy.panBy({x: dx, y: dy});
        lastPanPosition = currentPosition;
    });

    cy.on('mouseup', () => {
        isPanning = false;
        lastPanPosition = null;
    });

    cy.on('pan', function () {
        const pan = cy.pan();
        const zoom = cy.zoom();
        const container = cy.container();
        const containerWidth = container.clientWidth;
        const containerHeight = container.clientHeight;

        const bbox = cy.elements().boundingBox();

        const graphWidth = bbox.w * zoom;
        const graphHeight = bbox.h * zoom;

        const buffer = 100;

        const minX = containerWidth - graphWidth - buffer;
        const maxX = buffer;
        const minY = containerHeight - graphHeight - buffer;
        const maxY = buffer;

        const clampedX = Math.min(maxX, Math.max(pan.x, minX));
        const clampedY = Math.min(maxY, Math.max(pan.y, minY));

        if (clampedX !== pan.x || clampedY !== pan.y) {
            cy.pan({x: clampedX, y: clampedY});
        }
    });

    // event listeners + buttons etc
    document.getElementById('cy-reset-view-btn').addEventListener('click', () => {
        cy.fit({
            padding: 30,  // Optional: add some padding around the graph
            animate: true,
            animationDuration: 500
        });
    });
    if (!window.expertToggleBound) {
        document.getElementById('expert-toggle').addEventListener('change', () => {
            // toggle expert mode
            expertMode = !expertMode;

            let relationLabel = document.querySelectorAll('.relation-label')[0];

            if (expertMode) {
                // hide explanations-simple, show explanations-expert
                document.getElementById('explanations-simple').style.display = 'none';
                document.getElementById('explanations-expert').style.display = 'block';

                if (relationLabel) {
                    // switch relationlabel background color to data-color-expert
                    relationLabel.style.backgroundColor = relationLabel.getAttribute('data-color-expert');
                    // switch text to data-relation-expert
                    relationLabel.innerText = `<${relationLabel.getAttribute('data-relation-expert')}>`;
                }
            } else {
                // show explanations-simple, hide explanations-expert
                document.getElementById('explanations-simple').style.display = 'block';
                document.getElementById('explanations-expert').style.display = 'none';

                if (relationLabel) {
                    // switch relationlabel background color to data-color-simple
                    relationLabel.style.backgroundColor = relationLabel.getAttribute('data-color-simple');
                    // switch text to data-relation-simple
                    relationLabel.innerText = `<${relationLabel.getAttribute('data-relation-simple')}>`;
                }
            }
            cy.nodes().forEach(node => {
                if (expertMode) {
                    // change label to label_expert
                    node.data('label', node.data('label_expert') || node.data('label'));
                    // change color to expert color
                    node.data('color', node.data('color_expert') || node.data('color'));
                } else {
                    // switch to simple label
                    node.data('label', node.data('label_simple') || node.data('label'));
                    // switch to simple color
                    node.data('color', node.data('color_simple') || node.data('color'));
                }
            });
        });
        window.expertToggleBound = true;
    }

    let activeCompoundNode = null;
    const contextMenus = cy.contextMenus({
        menuItems: [
            {
                id: 'inspect-group',
                content: 'Inspect Subtree',
                tooltipText: 'Show subtree details',
                selector: '$node > node', // compound nodes only
                onClickFunction: function (event) {
                    // delete all elements in editor with 'relation-label' class
                    // only in editor
                    const target = event.target || event.cyTarget;
                    rstHighlight(target.id());
                },
                hasTrailingDivider: true
            }
        ],
        menuItemClasses: ['custom-menu-item'],
        contextMenuClasses: ['custom-context-menu'],
        openMenuEvents: 'cxttap', // right-click
        evtType: 'cxttap'
    });
    cy.on('cxttap', '$node > node', function (evt) {
        // Restore previous highlight
        if (activeCompoundNode) {
            activeCompoundNode.removeClass('context-active');
        }
        if (leftNodeBorderActive) {
            leftNodeBorderActive.style('border-color', '');
            leftNodeBorderActive.style('border-width', '');
        }
        if (rightNodeBorderActive) {
            rightNodeBorderActive.style('border-color', '');
            rightNodeBorderActive.style('border-width', '');
        }

        // Highlight the newly selected compound node
        activeCompoundNode = evt.target;
        activeCompoundNode.addClass('context-active');
    });

    // Optional: clear the highlight when clicking elsewhere
    cy.on('tap', function (evt) {
        if (activeCompoundNode && evt.target === cy) {
            activeCompoundNode.removeClass('context-active');
            activeCompoundNode = null;
            if (leftNodeBorderActive) {
                leftNodeBorderActive.style('border-color', '');
                leftNodeBorderActive.style('border-width', '');
            }
            if (rightNodeBorderActive) {
                rightNodeBorderActive.style('border-color', '');
                rightNodeBorderActive.style('border-width', '');
            }
        }
    });
}

//   colors sentences based on label 
function editorUpdate(editor, value) {
    if (analysisResult) {

        // highlight elements in editor
        var innerHTML = value;
        var mapping = [];
        for (var i = 0; i < analysisResult.elements.length; i++) {
            var start = mappingIdx(mapping, analysisResult.elements[i].start);
            var end = mappingIdx(mapping, analysisResult.elements[i].start + analysisResult.elements[i].length);
            var elemId = analysisResult.elements[i].id;
            var label = analysisResult.elements[i].label;

            if (label === "claim" || label === "premise" || label === "majorClaim") {
                if (label === "claim") {
                    var prefix = "<span class=\"" + label + "\" onclick=\"onEditorClaimClick(this)\" data-label=\"" + label + "\" data-id=\"" + elemId + "\" onMouseOver=\"this.style.cursor='pointer'\">";
                    var suffix = "</span>";
                }
                if (label === "premise") {
                    var prefix = "<span class=\"" + label + "\" data-label=\"" + label + "\" data-id=\"" + elemId + "\">";
                    var suffix = "</span>";
                }
                if (label === "majorClaim") {
                    var prefix = "<span class=\"" + label + "\" onclick=\"onEditorClaimClick(this)\" data-label=\"" + label + "\" data-id=\"" + elemId + "\" onMouseOver=\"this.style.cursor='pointer'\">";
                    var suffix = "</span>";
                }

                innerHTML = innerHTML.substring(0, start) + prefix + innerHTML.substring(start, end) + suffix + innerHTML.substring(end);
                mappingInsert(mapping, analysisResult.elements[i].start, prefix.length);
                mappingInsert(mapping, analysisResult.elements[i].start + analysisResult.elements[i].length, suffix.length);
            }
        }

        innerHTML = innerHTML.replace(/(?:\n)/g, '<br/>');
        editor.innerHTML = innerHTML;
    }
}

function argumentationBoxplot(data) {
    let scoresPersuasion = data['scores_persuasion'];
    let scoresCoherence = data['scores_coherence'];
    let avgPersuasion = data['avgs_persuasion'];
    let avgCoherence = data['avgs_coherence'];

    let persuasionPlot = {
        y: Array(scoresPersuasion.length).fill('Persuasion'),
        x: scoresPersuasion,
        type: 'box',
        orientation: 'h',
        name: 'Persuasion',
        boxpoints: 'all',
        jitter: 0.3,
        pointpos: 0,
        marker: {color: 'lightblue'},
        showlegend: false
    }
    let persuasionMeanPoint = {
        y: ['Persuasion'],
        x: [avgPersuasion],
        mode: 'markers+text',
        type: 'scatter',
        marker: {
            color: 'red',
            size: 10,
            symbol: 'diamond'
        },
        text: [`Mean: ${avgPersuasion.toFixed(2)}`],
        textposition: 'right',
        showlegend: false
    }

    let coherencePlot = {
        y: Array(scoresCoherence.length).fill('Coherence'),
        x: scoresCoherence,
        type: 'box',
        orientation: 'h',
        name: 'Coherence',
        boxpoints: 'all',
        jitter: 0.3,
        pointpos: 0,
        marker: {color: 'lightgreen'},
        showlegend: false
    }
    let coherenceMeanPoint = {
        y: ['Coherence'],
        x: [avgCoherence],
        mode: 'markers+text',
        type: 'scatter',
        marker: {
            color: 'red',
            size: 10,
            symbol: 'diamond'
        },
        text: [`Mean: ${avgCoherence.toFixed(2)}`],
        textposition: 'right',
        showlegend: false
    }

    let plots = [persuasionPlot, persuasionMeanPoint, coherencePlot, coherenceMeanPoint];
    let layout = {
        title: 'Argumentation Structure Scores',
        xaxis: {title: 'Score'},
        yaxis: {title: ''},
        showlegend: false,
        height: 300,
        annotations: [
            {
                xref: 'paper',
                y: 'Persuasion',
                x: 1.07,  // position to the left of the y-axis label
                xanchor: 'right',
                yanchor: 'middle',
                text: '(Details)',
                showarrow: false,
                font: {size: 14},
                align: 'right',
                hovertext: data['scores']['persuasion']['details'],
                hoverlabel: {bgcolor: 'lightyellow'},
            },
            {
                xref: 'paper',
                y: 'Coherence',
                x: 1.07,
                xanchor: 'right',
                yanchor: 'middle',
                text: '(Details)',
                showarrow: false,
                font: {size: 14},
                hovertext: data['scores']['coherence']['details'],
                hoverlabel: {bgcolor: 'lightyellow'},
            }
        ]
    };
    Plotly.newPlot('argumentation-boxplot', plots, layout);
}

function argumentativeSunburst(countClaim, countMajorClaim, countPremise, countNonArgumentative) {
    let countArgumentative = countClaim + countMajorClaim + countPremise;
    let data = [{
        type: "sunburst",
        labels: ["Non-Argumentative", "Argumentative", "Claim", "Major Claim", "Premise"],
        parents: ["", "", "Argumentative", "Argumentative", "Argumentative"],
        values: [countNonArgumentative, countArgumentative, countClaim, countMajorClaim, countPremise],
        branchvalues: "total",
        marker: {
            colors: [
                "#D3D3D3FF",  // non-argumentative
                "#c2f5a6",  // argumentative
                "#ADD8E6FF",  // claim
                "#FFA500FF",  // major claim
                "#FFD700FF",  // premise
            ]
        }
    }];
    let layout = {
        margin: {
            t: 0,
            r: 0,
            b: 0,
            l: 0
        }
    }
    Plotly.newPlot('sunburst', data, layout);
}