const reportData = window.reportData || {};
const subjectViews = reportData.subjectViews || {};
const factorImpacts = reportData.factorImpacts || [];
const factorSubjectBreakdown = reportData.factorSubjectBreakdown || {};
const initialSubjectKey = reportData.initialSubjectKey || "average_score";

const factorLabelLookup = factorImpacts.reduce((labels, factor) => {
    labels[factor.key] = factor.label;
    return labels;
}, {});

const subjectSelect = document.getElementById("subject-select");
const factorSelect = document.getElementById("factor-select");
const groupSelect = document.getElementById("group-select");
const generateBtn = document.getElementById("generate-btn");

const subjectOverviewTitle = document.getElementById("subject-overview-title");
const metricAverage = document.getElementById("metric-average");
const metricStrongestFactor = document.getElementById("metric-strongest-factor");
const metricPrepLift = document.getElementById("metric-prep-lift");

const factorSummaryTitle = document.getElementById("factor-summary-title");
const factorSummaryGap = document.getElementById("factor-summary-gap");
const factorSummaryText = document.getElementById("factor-summary-text");
const groupBreakdownList = document.getElementById("group-breakdown-list");

const insightSection = document.getElementById("insight-section");
const insightHeadline = document.getElementById("insight-headline");
const insightDescription = document.getElementById("insight-description");
const insightState = document.getElementById("insight-state");

function getSubjectView(subjectKey) {
    return subjectViews[subjectKey] || subjectViews[initialSubjectKey] || {};
}

function getBreakdown(factorKey, subjectKey) {
    return factorSubjectBreakdown[factorKey] && factorSubjectBreakdown[factorKey][subjectKey];
}

function setInsightState({ headline, description, badge, mode = "default", allowHtml = false }) {
    insightHeadline.textContent = headline;
    insightState.textContent = badge;

    if (allowHtml) {
        insightDescription.innerHTML = description;
    } else {
        insightDescription.textContent = description;
    }

    insightSection.classList.remove("is-empty", "is-loading", "is-error");
    if (mode === "empty") {
        insightSection.classList.add("is-empty");
    }
    if (mode === "loading") {
        insightSection.classList.add("is-loading");
    }
    if (mode === "error") {
        insightSection.classList.add("is-error");
    }
}

function resetInsightState() {
    setInsightState({
        headline: "Group Insight",
        description: "Pick a group and select Generate Insight.",
        badge: "Ready",
        mode: "empty",
    });
}

function createGroupRow(group) {
    const article = document.createElement("article");
    article.className = "group-row";

    const header = document.createElement("div");
    header.className = "group-row-head";

    const textBlock = document.createElement("div");
    const title = document.createElement("h5");
    title.textContent = group.name;
    const subtitle = document.createElement("p");
    subtitle.textContent = `${group.count} students`;
    textBlock.appendChild(title);
    textBlock.appendChild(subtitle);

    const score = document.createElement("strong");
    score.textContent = group.value;

    header.appendChild(textBlock);
    header.appendChild(score);

    const meter = document.createElement("div");
    meter.className = "mini-meter";
    const meterFill = document.createElement("span");
    meterFill.style.width = `${Number(group.share_of_best) || 0}%`;
    meter.appendChild(meterFill);

    article.appendChild(header);
    article.appendChild(meter);
    return article;
}

function renderGroupBreakdown(groups) {
    groupBreakdownList.innerHTML = "";

    if (!groups.length) {
        const emptyState = document.createElement("p");
        emptyState.textContent = "No groups available.";
        groupBreakdownList.appendChild(emptyState);
        return;
    }

    groups.forEach((group) => {
        groupBreakdownList.appendChild(createGroupRow(group));
    });
}

function setGroupOptions(factorKey, subjectKey) {
    const breakdown = getBreakdown(factorKey, subjectKey);
    const groups = breakdown ? breakdown.groups : [];
    const previousSelection = groupSelect.value;

    groupSelect.innerHTML = "";

    if (!groups.length) {
        const option = document.createElement("option");
        option.value = "";
        option.textContent = "No groups available";
        option.disabled = true;
        option.selected = true;
        groupSelect.appendChild(option);
        return;
    }

    groups.forEach((group) => {
        const option = document.createElement("option");
        option.value = group.name;
        option.textContent = `${group.name} (avg: ${group.value})`;
        if (group.name === previousSelection) {
            option.selected = true;
        }
        groupSelect.appendChild(option);
    });

    if (!groupSelect.value) {
        groupSelect.selectedIndex = 0;
    }
}

function renderSubjectOverview(subjectKey) {
    const view = getSubjectView(subjectKey);
    subjectOverviewTitle.textContent = view.label || "Subject";
    metricAverage.textContent = view.average || "-";
    metricStrongestFactor.textContent = view.strongest_factor || "-";
    metricPrepLift.textContent = view.prep_lift || "-";
}

function renderFactorFocus(factorKey, subjectKey) {
    const breakdown = getBreakdown(factorKey, subjectKey);
    const factorLabel = factorLabelLookup[factorKey] || "Factor";

    if (!breakdown) {
        factorSummaryTitle.textContent = factorLabel;
        factorSummaryGap.textContent = "0.0";
        factorSummaryText.textContent = "No comparison data available.";
        renderGroupBreakdown([]);
        return;
    }

    factorSummaryTitle.textContent = factorLabel;
    factorSummaryGap.textContent = breakdown.gap;
    factorSummaryText.textContent = `${breakdown.top_group} leads ${breakdown.bottom_group} in ${breakdown.label}.`;
    renderGroupBreakdown(breakdown.groups || []);
}

function renderInsight() {
    const subject = subjectSelect.value;
    const factor = factorSelect.value;
    const group = groupSelect.value;

    if (!group) {
        resetInsightState();
        return;
    }

    generateBtn.disabled = true;
    generateBtn.textContent = "Generating...";

    setInsightState({
        headline: "Group Insight",
        description: "Loading insight...",
        badge: "Working",
        mode: "loading",
    });

    fetch("/api/insight", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            subject,
            factor,
            group,
        }),
    })
        .then((response) => response.json())
        .then((data) => {
            if (data.success && data.insight) {
                setInsightState({
                    headline: data.insight.headline,
                    description: data.insight.description,
                    badge: "Done",
                    allowHtml: true,
                });
                return;
            }

            setInsightState({
                headline: "Group Insight",
                description: data.error || "Insight could not be generated.",
                badge: "Error",
                mode: "error",
            });
        })
        .catch((error) => {
            setInsightState({
                headline: "Group Insight",
                description: `Failed to load insight: ${error.message}`,
                badge: "Error",
                mode: "error",
            });
        })
        .finally(() => {
            generateBtn.disabled = false;
            generateBtn.textContent = "Generate Insight";
        });
}

subjectSelect.addEventListener("change", () => {
    renderSubjectOverview(subjectSelect.value);
    setGroupOptions(factorSelect.value, subjectSelect.value);
    renderFactorFocus(factorSelect.value, subjectSelect.value);
    resetInsightState();
});

factorSelect.addEventListener("change", () => {
    setGroupOptions(factorSelect.value, subjectSelect.value);
    renderFactorFocus(factorSelect.value, subjectSelect.value);
    resetInsightState();
});

groupSelect.addEventListener("change", resetInsightState);
generateBtn.addEventListener("click", renderInsight);

renderSubjectOverview(initialSubjectKey);
setGroupOptions(factorSelect.value, initialSubjectKey);
renderFactorFocus(factorSelect.value, initialSubjectKey);
resetInsightState();
