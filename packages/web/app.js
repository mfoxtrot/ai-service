/* Фронтенд ai-service: мини-чат поверх общего клиента KimiAPI. */
(function () {
  "use strict";

  var SESSION_KEY = "ai-service-session";
  var sessionId = null;
  try { sessionId = localStorage.getItem(SESSION_KEY) || null; } catch (e) { /* без localStorage */ }

  var messagesEl = document.getElementById("messages");
  var inputEl = document.getElementById("input");
  var sendBtn = document.getElementById("send");
  var statusEl = document.getElementById("status");

  function esc(text) {
    return String(text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function addBubble(text, kind) {
    var row = document.createElement("div");
    row.className = "row " + kind;
    var bubble = document.createElement("div");
    bubble.className = "bubble " + kind;
    bubble.innerHTML = esc(text).replace(/\n/g, "<br>");
    row.appendChild(bubble);
    messagesEl.appendChild(row);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    return bubble;
  }

  var typingBubble = null;
  function showTyping() {
    typingBubble = addBubble("думаю…", "typing");
  }
  function hideTyping() {
    if (typingBubble && typingBubble.parentNode) { typingBubble.parentNode.removeChild(typingBubble); }
    typingBubble = null;
  }

  function setStatus(text, bad) {
    statusEl.textContent = text;
    statusEl.classList.toggle("bad", !!bad);
  }

  function refreshHealth() {
    KimiAPI.health()
      .then(function (h) {
        setStatus(h.mock_mode ? ("API в MOCK-режиме · " + h.model) : ("API онлайн · " + h.model));
      })
      .catch(function (e) { setStatus("API недоступно: " + e.message, true); });
  }

  function send() {
    var text = inputEl.value.trim();
    if (!text || sendBtn.disabled) { return; }
    inputEl.value = "";
    addBubble(text, "user");
    sendBtn.disabled = true;
    showTyping();
    KimiAPI.chat(text, sessionId)
      .then(function (r) {
        sessionId = r.session_id;
        try { localStorage.setItem(SESSION_KEY, sessionId); } catch (e) { /* без localStorage */ }
        hideTyping();
        addBubble(r.reply, "assistant");
      })
      .catch(function (e) {
        hideTyping();
        addBubble("Ошибка: " + e.message, "error");
      })
      .finally(function () {
        sendBtn.disabled = false;
        inputEl.focus();
      });
  }

  sendBtn.addEventListener("click", send);
  inputEl.addEventListener("keydown", function (e) {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") { send(); }
  });
  document.getElementById("newchat").addEventListener("click", function () {
    sessionId = null;
    try { localStorage.removeItem(SESSION_KEY); } catch (e) { /* без localStorage */ }
    messagesEl.innerHTML = "";
  });
  document.getElementById("save-base").addEventListener("click", function () {
    KimiAPI.setBase(document.getElementById("api-base").value.trim());
    refreshHealth();
  });

  refreshHealth();
})();
