/*
 * Общий клиент ai-service: используется ВЕБ-фронтендом (packages/web)
 * и МОБИЛЬНЫМ приложением (packages/mobile, WebView) без изменений.
 *
 * Базовый адрес API определяется так:
 *   1. window.API_BASE_URL — задан сборкой (assets/config.js в Android) или страницей;
 *   2. localStorage "api_base" — задан пользователем в настройках UI;
 *   3. пустая строка — относительные пути (веб-режим: SPA раздаёт тот же бэкенд).
 */
(function (global) {
  "use strict";

  function apiBase() {
    if (global.API_BASE_URL) { return global.API_BASE_URL; }
    try {
      var stored = global.localStorage ? global.localStorage.getItem("api_base") : null;
      if (stored) { return stored; }
    } catch (e) { /* localStorage недоступен — работаем без него */ }
    return "";
  }

  async function request(path, options) {
    var settings = options || {};
    var response = await fetch(apiBase() + path, {
      method: settings.method || "GET",
      headers: { "Content-Type": "application/json" },
      body: settings.body
    });
    if (!response.ok) {
      var detail = "";
      try {
        var data = await response.json();
        detail = (data && data.detail) ? String(data.detail) : "";
      } catch (e) { /* тело не JSON — оставляем detail пустым */ }
      throw new Error("HTTP " + response.status + (detail ? ": " + detail : ""));
    }
    return response.json();
  }

  global.KimiAPI = {
    apiBase: apiBase,
    setBase: function (url) {
      if (global.localStorage) { global.localStorage.setItem("api_base", url); }
    },
    health: function () {
      return request("/api/health");
    },
    chat: function (message, sessionId) {
      return request("/api/chat", {
        method: "POST",
        body: JSON.stringify({ message: message, session_id: sessionId || null })
      });
    }
  };
})(window);
