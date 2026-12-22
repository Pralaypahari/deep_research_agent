const queryInput = document.getElementById("queryInput");
const sourcesInput = document.getElementById("sourcesInput");
const output = document.getElementById("output");
const statusEl = document.getElementById("status");
const researchBtn = document.getElementById("researchBtn");

researchBtn.addEventListener("click", runResearch);

async function runResearch() {
  const query = queryInput.value.trim();
  if (query.length < 3) {
    statusEl.textContent = "Please enter a research question (at least 3 characters).";
    queryInput.focus();
    return;
  }

  researchBtn.disabled = true;
  statusEl.textContent = "Researching… this may take a little time.";
  output.replaceChildren();

  try {
    const sources = sourcesInput.value
      .split(/\\r?\\n/)
      .map((url) => url.trim())
      .filter(Boolean);

    const response = await fetch("http://127.0.0.1:8000/research/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query, sources })
    });

    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.detail || `Request failed (${response.status})`);
    }

    statusEl.textContent = "Research completed";
    renderAnswer(data);
  } catch (error) {
    console.error(error);
    statusEl.textContent = "Research failed";
    const message = document.createElement("p");
    message.className = "error";
    message.textContent = error.message || "Could not connect to the backend.";
    output.replaceChildren(message);
  } finally {
    researchBtn.disabled = false;
  }
}

document.getElementById("clearBtn").addEventListener("click", () => {
  queryInput.value = "";
  sourcesInput.value = "";
  output.innerHTML = '<p class="placeholder">Results will appear here…</p>';
  statusEl.textContent = "Idle";
});

function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, (character) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;"
  })[character]);
}

function formatMarkdown(markdown) {
  // Escape first: retrieved web content and model output are untrusted text.
  let html = escapeHTML(markdown || "");
  html = html.replace(/^### (.*)$/gm, "<h4>$1</h4>");
  html = html.replace(/^## (.*)$/gm, "<h3>$1</h3>");
  html = html.replace(/^# (.*)$/gm, "<h2>$1</h2>");
  html = html.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
  html = html.replace(/\*(.*?)\*/g, "<em>$1</em>");
  html = html.replace(
    /(^|\s)(https?:\/\/[^\s<]+)/g,
    '$1<a href="$2" target="_blank" rel="noopener noreferrer">$2</a>'
  );
  html = html.replace(/^- (.*)$/gm, "<li>$1</li>");
  html = html.replace(/(<li>.*<\/li>\n?)+/g, (list) => `<ul>${list}</ul>`);
  html = html.replace(/\n{2,}/g, "</p><p>");
  html = html.replace(/\n/g, "<br>");
  return `<div class="markdown-output"><p>${html}</p></div>`;
}

function renderAnswer(data) {
  const queryHeading = document.createElement("h3");
  queryHeading.textContent = "Research question";
  const queryText = document.createElement("p");
  queryText.textContent = data.query || "";
  output.append(queryHeading, queryText);

  for (const [section, answer] of Object.entries(data.answers || {})) {
    const heading = document.createElement("h3");
    heading.textContent = section;
    const content = document.createElement("div");
    content.innerHTML = formatMarkdown(answer);
    output.append(heading, content);
  }

  const sources = data.sources || [];
  const sourcesHeading = document.createElement("h3");
  sourcesHeading.textContent = `Retrieved sources (${sources.length})`;
  output.append(sourcesHeading);

  if (sources.length === 0) {
    const empty = document.createElement("p");
    empty.className = "placeholder";
    empty.textContent = "No usable sources were retrieved for this query.";
    output.append(empty);
    return;
  }

  const list = document.createElement("ol");
  for (const source of sources) {
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = source.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = source.title || source.url;
    item.append(link);

    const status = document.createElement("span");
    status.className = "source-status";
    status.textContent = source.retrieved_page
      ? " — page text retrieved"
      : " — search snippet used";
    item.append(status);
    list.append(item);
  }
  output.append(list);
}
