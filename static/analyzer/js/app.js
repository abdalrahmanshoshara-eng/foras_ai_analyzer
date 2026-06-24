const descriptionInput = document.getElementById("description");
const analyzeBtn = document.getElementById("analyzeBtn");
const clearBtn = document.getElementById("clearBtn");
const copyJsonBtn = document.getElementById("copyJsonBtn");
const statusBox = document.getElementById("statusBox");
const resultCard = document.getElementById("resultCard");
const sampleButtons = document.getElementById("sampleButtons");

let lastAnalysis = null;

function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) {
    return parts.pop().split(";").shift();
  }
  return "";
}

function setStatus(message, type = "info") {
  statusBox.textContent = message;
  statusBox.className = "status-box";
  if (type !== "info") {
    statusBox.classList.add(type);
  }
}

function renderList(elementId, items) {
  const element = document.getElementById(elementId);
  element.innerHTML = "";
  const safeItems = Array.isArray(items) && items.length ? items : ["غير محدد"];
  safeItems.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    element.appendChild(li);
  });
}

function renderChips(elementId, items) {
  const element = document.getElementById(elementId);
  element.innerHTML = "";
  const safeItems = Array.isArray(items) && items.length ? items : ["غير محدد"];
  safeItems.forEach((item) => {
    const chip = document.createElement("span");
    chip.textContent = item;
    element.appendChild(chip);
  });
}

function renderAnalysis(analysis) {
  lastAnalysis = analysis;

  document.getElementById("titleSuggestion").textContent = analysis.title_suggestion;
  document.getElementById("summary").textContent = analysis.summary;
  document.getElementById("opportunityType").textContent = analysis.opportunity_type;
  document.getElementById("urgency").textContent = analysis.urgency;
  document.getElementById("deadline").textContent = analysis.deadline || "غير محدد";
  document.getElementById("whyRelevant").textContent = analysis.why_relevant;
  document.getElementById("confidenceBadge").textContent = `الثقة: ${analysis.confidence}%`;

  renderChips("tags", analysis.tags);
  renderList("targetAudience", analysis.target_audience);
  renderList("eligibility", analysis.eligibility);
  renderList("applicationSteps", analysis.application_steps);

  document.getElementById("rawJson").textContent = JSON.stringify(analysis, null, 2);

  resultCard.classList.remove("hidden");
  copyJsonBtn.disabled = false;
}

async function analyzeOpportunity() {
  const description = descriptionInput.value.trim();

  if (description.length < 40) {
    setStatus("نص الفرصة قصير جدا. اكتب وصفا لا يقل عن 40 حرفا.", "error");
    resultCard.classList.add("hidden");
    copyJsonBtn.disabled = true;
    return;
  }

  analyzeBtn.disabled = true;
  setStatus("جاري تحليل الفرصة عبر الذكاء الاصطناعي...", "loading");

  try {
    const response = await fetch("/api/analyze/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCookie("csrftoken"),
      },
      body: JSON.stringify({ description }),
    });

    const data = await response.json();

    if (!response.ok || !data.ok) {
      throw new Error(data.details || data.error || "حدث خطأ غير متوقع.");
    }

    renderAnalysis(data.analysis);
    setStatus("تم التحليل بنجاح. يمكنك مراجعة البطاقة أو نسخ JSON.", "info");
  } catch (error) {
    setStatus(error.message, "error");
    resultCard.classList.add("hidden");
    copyJsonBtn.disabled = true;
  } finally {
    analyzeBtn.disabled = false;
  }
}

function loadSamples() {
  const rawElement = document.getElementById("samples-data");
  if (!rawElement) return;

  const samples = JSON.parse(rawElement.textContent);
  samples.forEach((sample, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = sample.title || `مثال ${index + 1}`;
    button.addEventListener("click", () => {
      descriptionInput.value = sample.description;
      setStatus("تم تحميل المثال. اضغط تحليل الفرصة لعرض النتيجة.", "info");
      resultCard.classList.add("hidden");
      copyJsonBtn.disabled = true;
    });
    sampleButtons.appendChild(button);
  });
}

analyzeBtn.addEventListener("click", analyzeOpportunity);

clearBtn.addEventListener("click", () => {
  descriptionInput.value = "";
  lastAnalysis = null;
  resultCard.classList.add("hidden");
  copyJsonBtn.disabled = true;
  setStatus("ابدأ بإدخال وصف فرصة أو اختر مثالا تجريبيا، ثم اضغط تحليل الفرصة.", "info");
});

copyJsonBtn.addEventListener("click", async () => {
  if (!lastAnalysis) return;
  await navigator.clipboard.writeText(JSON.stringify(lastAnalysis, null, 2));
  setStatus("تم نسخ JSON بنجاح.", "info");
});

loadSamples();
