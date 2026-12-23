const STORAGE_KEY = "anupriya_ai_conversations_v1";
const THEME_KEY = "anupriya_ai_theme_v1";
let conversations = [];
let activeConversationId = null;
let isSending = false;
let toastTimer = null;

function makeId() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 7); }
function loadConversations() {
  try { conversations = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]"); }
  catch { conversations = []; }
  renderHistory();
}
function saveConversations() {
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify(conversations.slice(-30))); }
  catch { showToast("Browser storage is unavailable. Chat history may not persist."); }
  renderHistory();
}
function currentConversation() { return conversations.find(c => c.id === activeConversationId); }
function createConversation() {
  const c = {id: makeId(), title: "New conversation", messages: [], updated: Date.now()};
  conversations.unshift(c); activeConversationId = c.id; saveConversations(); return c;
}
function newChat() {
  createConversation();
  document.getElementById("chatBox").innerHTML = welcomeMarkup();
  showPage("chat");
  document.getElementById("question").focus();
}
function welcomeMarkup() {
  return `<div class="welcome-state" id="welcomeState">
    <div class="welcome-icon">A<span>✦</span></div>
    <h2>What would you like to explore?</h2>
    <p>I’ll search your saved personal information and share what I can verify.</p>
    <div class="suggestion-grid">
      <button onclick="askSuggested('Introduce me')"><b>✧ Introduce me</b><small>Give me a personal introduction</small></button>
      <button onclick="askSuggested('What are my technical skills?')"><b>⌘ My technical skills</b><small>Show my programming and tech skills</small></button>
      <button onclick="askSuggested('Tell me about my projects')"><b>▣ My projects</b><small>What projects have I worked on?</small></button>
      <button onclick="askSuggested('What is my education?')"><b>◎ My education</b><small>Summarise my academic details</small></button>
    </div></div>`;
}
function showPage(pageId) {
  document.querySelectorAll(".page").forEach(p => p.classList.add("hidden"));
  const page = document.getElementById(pageId);
  if (page) page.classList.remove("hidden");
  document.querySelectorAll(".nav-item[data-page]").forEach(b => b.classList.toggle("active", b.dataset.page === pageId));
  const titles = {dashboard:"Overview", chat:"AI Assistant", profile:"My Profile"};
  document.getElementById("topbarTitle").textContent = titles[pageId] || "Workspace";
  document.getElementById("sidebar").classList.remove("open");
  if (pageId === "profile") loadProfile();
  if (pageId === "chat") renderActiveConversation();
}
function toggleSidebar() { document.getElementById("sidebar").classList.toggle("open"); }
function toggleTheme() {
  const light = document.body.classList.toggle("light-theme");
  localStorage.setItem(THEME_KEY, light ? "light" : "dark");
  updateThemeLabel();
}
function updateThemeLabel() {
  const light = document.body.classList.contains("light-theme");
  document.getElementById("themeLabel").textContent = light ? "Dark appearance" : "Light appearance";
  document.getElementById("themeIcon").textContent = light ? "☾" : "☼";
}
function initTheme() {
  if (localStorage.getItem(THEME_KEY) === "light") document.body.classList.add("light-theme");
  updateThemeLabel();
}
function showToast(message) {
  const el = document.getElementById("toast");
  el.textContent = message; el.classList.add("show");
  clearTimeout(toastTimer); toastTimer = setTimeout(() => el.classList.remove("show"), 2600);
}
function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
function timeLabel(timestamp) {
  return new Date(timestamp || Date.now()).toLocaleTimeString([], {hour:"2-digit", minute:"2-digit"});
}
function renderMessage(message) {
  const row = document.createElement("div");
  row.className = "message-row " + (message.role === "user" ? "user-row" : "ai-row");
  const avatar = document.createElement("div"); avatar.className = "message-avatar"; avatar.textContent = message.role === "user" ? "A" : "✦";
  const content = document.createElement("div"); content.className = "message-content";
  const bubble = document.createElement("div"); bubble.className = "message-bubble"; bubble.textContent = message.text;
  const meta = document.createElement("div"); meta.className = "message-meta"; meta.textContent = (message.role === "user" ? "You" : "ANUPRIYA AI") + " · " + timeLabel(message.time);
  content.append(bubble, meta); row.append(avatar, content);
  document.getElementById("chatBox").appendChild(row);
}
function renderActiveConversation() {
  const box = document.getElementById("chatBox");
  const c = currentConversation();
  if (!c || !c.messages.length) { box.innerHTML = welcomeMarkup(); return; }
  box.innerHTML = "";
  c.messages.forEach(renderMessage);
  box.scrollTop = box.scrollHeight;
}
function renderHistory() {
  const list = document.getElementById("historyList");
  if (!list) return;
  list.innerHTML = "";
  if (!conversations.length) {
    const p = document.createElement("p"); p.className = "empty-history"; p.textContent = "Your conversations will appear here."; list.appendChild(p); return;
  }
  conversations.slice(0, 8).forEach(c => {
    const b = document.createElement("button"); b.className = "history-entry"; b.textContent = c.title || "Conversation";
    b.title = c.title || "Conversation"; b.onclick = () => openConversation(c.id);
    list.appendChild(b);
  });
}
function openConversation(id) {
  activeConversationId = id; showPage("chat"); renderHistory();
}
function clearHistory() {
  if (!conversations.length) { showToast("There is no chat history to clear."); return; }
  if (!confirm("Delete all saved chat history from this browser?")) return;
  conversations = []; activeConversationId = null; saveConversations(); renderActiveConversation(); showToast("Chat history cleared.");
}
function askSuggested(question) {
  showPage("chat");
  const input = document.getElementById("question");
  input.value = question;
  sendMessage();
}
function appendTyping() {
  const row = document.createElement("div"); row.className = "message-row ai-row"; row.id = "typingIndicator";
  row.innerHTML = '<div class="message-avatar">✦</div><div class="message-content"><div class="message-bubble"><div class="typing-dots"><span></span><span></span><span></span></div></div><div class="message-meta">ANUPRIYA AI is checking your saved data</div></div>';
  document.getElementById("chatBox").appendChild(row);
  row.scrollIntoView({block:"end", behavior:"smooth"});
}
async function sendMessage() {
  if (isSending) return;
  const input = document.getElementById("question");
  const question = input.value.trim();
  if (!question) return;
  if (!activeConversationId || !currentConversation()) createConversation();
  const c = currentConversation();
  document.getElementById("welcomeState")?.remove();
  c.messages.push({role:"user", text:question, time:Date.now()});
  if (c.messages.length === 1) c.title = question.length >  thirtyChars() ? question.slice(0, 30) + "…" : question;
  c.updated = Date.now(); saveConversations(); renderActiveConversation();
  input.value = ""; input.style.height = "auto";
  isSending = true; input.disabled = true; document.getElementById("sendButton").disabled = true; appendTyping();
  try {
    const response = await fetch("/api/ask", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({question})});
    const data = await response.json();
    if (!response.ok) throw new Error(data.answer || "Request failed");
    c.messages.push({role:"assistant", text:data.answer || "No answer was returned.", time:Date.now()});
  } catch (error) {
    c.messages.push({role:"assistant", text:"I couldn't reach the local server. Check that `py app.py` is still running, then try again. Details: " + error.message, time:Date.now()});
  } finally {
    document.getElementById("typingIndicator")?.remove();
    c.updated = Date.now(); saveConversations(); renderActiveConversation();
    isSending = false; input.disabled = false; document.getElementById("sendButton").disabled = false; input.focus();
  }
}
function thirtyChars() { return 30; }
async function loadProfile() {
  const target = document.getElementById("profileContent");
  target.innerHTML = '<div class="loading-card">Loading your profile…</div>';
  try {
    const response = await fetch("/api/profile");
    if (!response.ok) throw new Error("Profile request failed");
    const d = await response.json();
    target.innerHTML = buildProfile(d);
  } catch (error) {
    target.textContent = "Profile loading failed: " + error.message;
  }
}
function item(label, value) {
  if (value === undefined || value === null || value === "" || Array.isArray(value) || typeof value === "object") return "";
  return `<div class="profile-item"><span>${escapeHtml(label)}</span><strong>${escapeHtml(value)}</strong></div>`;
}
function tags(values) {
  if (!Array.isArray(values) || !values.length) return '<span class="muted-label">No details added yet.</span>';
  return `<div class="tag-list">${values.map(v => `<span class="tag">${escapeHtml(v)}</span>`).join("")}</div>`;
}
function buildProfile(d) {
  const p=d.personal_profile||{}, e=d.education||{}, skills=d.technical_skills||{}, links=d.professional_links||{};
  const projects=Array.isArray(d.projects)?d.projects:[];
  return `
    <article class="profile-card">${'<h3>✧ Personal details</h3>'}${item("Name",p.full_name)}${item("Location",p.location)}${item("Degree",p.degree)}</article>
    <article class="profile-card"><h3>⌘ Education</h3>${item("College",e.college)}${item("Course",e.course)}${item("Duration",e.duration)}${item("CGPA",e.cgpa)}${item("School",e.school)}${item("12th percentage",e["12th_percentage"])}${item("10th percentage",e["10th_percentage"])}</article>
    <article class="profile-card"><h3>◇ Programming skills</h3>${tags(skills.programming)}</article>
    <article class="profile-card"><h3>✦ Technical areas</h3>${tags([...(skills.technical_subjects||[]),...(skills.additional_areas||[])])}</article>
    <article class="profile-card wide"><h3>▣ Projects (${projects.length})</h3>${projects.length?projects.map(project=>`<div class="project-item"><strong>${escapeHtml(project.name||"Untitled project")}</strong><p>${escapeHtml(project.description||project.technology||"Project added to your personal profile.")}</p></div>`).join(""):'<p class="muted-label">No projects added.</p>'}</article>
    <article class="profile-card"><h3>◎ Internship</h3>${item("Organization",d.internship?.organization)}${item("Role",d.internship?.role)}${item("Duration",d.internship?.duration)}${item("Location",d.internship?.location)}</article>
    <article class="profile-card"><h3>✧ Certifications</h3>${tags(d.certifications)}</article>
    <article class="profile-card wide"><h3>🎯 Career direction</h3><p class="profile-item"><strong>${escapeHtml(d.career_goal||"Add your career goal to personal_data.json")}</strong></p><p class="profile-item"><strong>${escapeHtml(d.career_objective||"")}</strong></p></article>
    <article class="profile-card"><h3>♡ Interests</h3>${tags(d.interests)}</article>
    <article class="profile-card"><h3>↗ Professional links</h3>${item("GitHub",links.github)}${item("LinkedIn",links.linkedin)}</article>`;
}
document.addEventListener("DOMContentLoaded", () => {
  loadConversations(); initTheme();
  document.getElementById("chatForm").addEventListener("submit", e => {e.preventDefault();sendMessage();});
  const input = document.getElementById("question");
  input.addEventListener("input", () => {input.style.height="auto";input.style.height=Math.min(input.scrollHeight,130)+"px";});
  input.addEventListener("keydown", e => {if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();sendMessage();}});
});
