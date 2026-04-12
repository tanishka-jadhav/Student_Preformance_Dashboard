const reportData = window.reportData || {};
const subjectViews = reportData.subjectViews || {};
const factorImpacts = reportData.factorImpacts || [];
const factorSubjectBreakdown = reportData.factorSubjectBreakdown || {};
const initialSubjectKey = reportData.initialSubjectKey || "average_score";

const subjectSelect = document.getElementById("subject-select");
const factorSelect = document.getElementById("factor-select");
const groupSelect = document.getElementById("group-select");
const generateBtn = document.getElementById("generate-btn");
const insightSection = document.getElementById("insight-section");
const insightHeadline = document.getElementById("insight-headline");
const insightDescription = document.getElementById("insight-description");

function getGroupOptions(factorKey, subjectKey) {
    const data = factorSubjectBreakdown[factorKey] && factorSubjectBreakdown[factorKey][subjectKey];
    return data ? data.groups : [];
}

function setGroupOptions(factorKey, subjectKey) {
    const groups = getGroupOptions(factorKey, subjectKey);
    groupSelect.innerHTML = "";

    if (!groups.length) {
        const option = document.createElement("option");
        option.value = "";
        option.textContent = "No groups available";
        option.disabled = true;
        groupSelect.appendChild(option);
        return;
    }

    groups.forEach((group) => {
        const option = document.createElement("option");
        option.value = group.name;
        option.textContent = `${group.name} (avg: ${group.value})`;
        groupSelect.appendChild(option);
    });

    groupSelect.selectedIndex = 0;
}

function renderInsight() {
    const subject = subjectSelect.value;
    const factor = factorSelect.value;
    const group = groupSelect.value;

    if (!group) {
        insightSection.style.display = "none";
        return;
    }

    fetch("/api/insight", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            subject: subject,
            factor: factor,
            group: group,
        }),
    })
        .then((response) => response.json())
        .then((data) => {
            if (data.success && data.insight) {
                insightHeadline.textContent = data.insight.headline;
                insightDescription.innerHTML = data.insight.description;
                insightSection.style.display = "block";
                insightSection.scrollIntoView({ behavior: "smooth" });
            } else {
                insightHeadline.textContent = "❌ Error";
                insightDescription.textContent = data.error || "Could not load insight";
                insightSection.style.display = "block";
            }
        })
        .catch((error) => {
            insightHeadline.textContent = "❌ Error";
            insightDescription.textContent = "Failed to load insight: " + error.message;
            insightSection.style.display = "block";
        });
}

subjectSelect.addEventListener("change", () => {
    setGroupOptions(factorSelect.value, subjectSelect.value);
});

factorSelect.addEventListener("change", () => {
    setGroupOptions(factorSelect.value, subjectSelect.value);
});

groupSelect.addEventListener("change", () => {
    renderInsight();
});

generateBtn.addEventListener("click", renderInsight);

setGroupOptions(factorSelect.value, initialSubjectKey);
