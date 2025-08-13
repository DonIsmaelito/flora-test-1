const messagesEl = document.getElementById("messages");
const inputEl = document.getElementById("input");
const sendBtn = document.getElementById("send");
const composerForm = document.getElementById("composer");
const themeToggle = document.getElementById("themeToggle");
const chips = Array.from(document.querySelectorAll(".chip"));

function addMessage(role, text, isTyping = false) {
  const el = document.createElement("div");
  el.className = `msg ${role}`;
  if (isTyping) {
    el.innerHTML =
      '<div class="typing"><span class="dot"></span><span class="dot"></span><span class="dot"></span></div>';
  } else {
    const p = document.createElement("p");
    p.textContent = text;
    el.appendChild(p);
  }
  messagesEl.appendChild(el);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return el;
}

async function send() {
  const content = inputEl.value.trim();
  if (!content) return;
  addMessage("user", content);
  inputEl.value = "";
  autosize();

  const typingEl = addMessage("assistant", "", true);
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: [{ role: "user", content }] }),
    });
    if (!res.ok) {
      typingEl.remove();
      addMessage("assistant", "Error contacting server.");
      return;
    }
    const data = await res.json();
    typingEl.remove();
    addMessage("assistant", data.response);
  } catch (e) {
    typingEl.remove();
    addMessage("assistant", "Network error.");
  }
}

composerForm.addEventListener("submit", (e) => {
  e.preventDefault();
  send();
});
sendBtn.addEventListener("click", send);
inputEl.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
    e.preventDefault();
    send();
  }
});

chips.forEach((chip) =>
  chip.addEventListener("click", () => {
    inputEl.value = chip.dataset.prompt;
    autosize();
    inputEl.focus();
  })
);

function autosize() {
  inputEl.style.height = "auto";
  inputEl.style.height = Math.min(200, inputEl.scrollHeight) + "px";
}

// Seed with a friendly assistant welcome
addMessage(
  "assistant",
  "Hi! Describe a brief outpatient case and I'll draft a concise antibiotic suggestion with likely pathogens, first-line, dose/duration, and one safety note."
);

// Theme toggle (basic)
themeToggle?.addEventListener("click", () => {
  document.documentElement.classList.toggle("dark");
});
