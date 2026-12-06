/* Google AI Pro Free Tier - dashboard front-end */
(function () {
  "use strict";

  let DEMO = location.protocol === "file:";
  const API = "";

  const state = {
    lang: localStorage.getItem("lang") || "en",
    theme: localStorage.getItem("theme") || "dark",
    running: false,
    offset: 0,
    pollTimer: null,
    lastState: null
  };

  const $ = (selector) => document.querySelector(selector);
  const $$ = (selector) => Array.from(document.querySelectorAll(selector));

  function t(key) {
    const dict = I18N[state.lang] || I18N.en;
    if (dict[key] != null) return dict[key];
    return I18N.en[key] != null ? I18N.en[key] : key;
  }

  function fmt(template, vars) {
    return String(template).replace(/\{(\w+)\}/g, (_, key) => (
      vars[key] != null ? vars[key] : ""
    ));
  }

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function applyTheme() {
    document.documentElement.setAttribute("data-theme", state.theme);
    localStorage.setItem("theme", state.theme);
  }

  function applyLang() {
    const dict = I18N[state.lang] || I18N.en;
    document.documentElement.lang = state.lang === "zh" ? "zh-CN" : state.lang;

    $$("[data-i18n]").forEach((el) => {
      const key = el.dataset.i18n;
      const value = dict[key] != null ? dict[key] : I18N.en[key];
      if (value != null) el.textContent = value;
    });

    $$(".lang-switch button").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.lang === state.lang);
    });

    document.title = dict.pageTitle || I18N.en.pageTitle;
    renderGuide();
    if (state.lastState) renderStatus(state.lastState);
    updateButtons();
    localStorage.setItem("lang", state.lang);
  }

  function renderGuide() {
    const steps = (I18N[state.lang] || I18N.en).steps || [];
    const host = $("#steps");
    if (!host) return;
    host.innerHTML = steps.map((step, index) => {
      const open = index === 0 ? " open" : "";
      return '<details class="step"' + open + ">" +
        "<summary>" +
          '<span class="step-num">' + String(index + 1).padStart(2, "0") + "</span>" +
          '<span class="step-title">' + escapeHtml(step.title) + "</span>" +
          '<span class="chev"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="6 9 12 15 18 9"/></svg></span>' +
        "</summary>" +
        '<div class="step-body">' + step.body + "</div>" +
      "</details>";
    }).join("");
  }

  function shortPath(path) {
    if (!path) return "";
    const parts = String(path).split(/[\\/]/);
    return parts[parts.length - 1] || path;
  }

  function setTile(id, ok, value, title) {
    const tile = document.getElementById("tile-" + id);
    if (!tile) return;
    tile.classList.toggle("ok", !!ok);
    tile.classList.toggle("bad", !ok);
    const valueEl = document.getElementById("val-" + id);
    if (valueEl) {
      valueEl.textContent = value || "--";
      if (title) valueEl.setAttribute("title", title);
      else valueEl.removeAttribute("title");
    }
  }

  function renderStatus(snapshot) {
    state.lastState = snapshot;
    setTile("python", !!snapshot.python, snapshot.python || t("statusMissing"));
    setTile("frida", !!snapshot.frida, snapshot.frida || t("statusMissing"), snapshot.frida || "");
    setTile("adb", !!snapshot.adb, snapshot.adb ? shortPath(snapshot.adb) : t("statusMissing"), snapshot.adb || "");

    const devices = snapshot.devices || [];
    const deviceText = devices.length
      ? devices[0] + (snapshot.account ? " · " + snapshot.account : "")
      : t("statusNoDevice");
    setTile("device", devices.length > 0, deviceText, snapshot.account || "");

    setTile(
      "module",
      !!snapshot.module,
      snapshot.module ? "module_910.apk" : t("statusMissing"),
      snapshot.module ? "lib/modules/module_910.apk" : ""
    );
  }

  async function refreshState() {
    if (DEMO) {
      setOffline();
      return;
    }
    try {
      const response = await fetch(API + "/api/state", { cache: "no-store" });
      if (!response.ok) throw new Error("HTTP " + response.status);
      const snapshot = await response.json();
      renderStatus(snapshot);
      if (snapshot.running) {
        setRunning(true, snapshot.action);
        if (!state.pollTimer) pollLog();
      }
    } catch (error) {
      enterPreview();
    }
  }

  function setOffline() {
    setTile("python", false, "--");
    setTile("frida", false, "--");
    setTile("adb", false, "--");
    setTile("device", false, t("statusNoDevice"));
    setTile("module", false, "--");
  }

  function enterPreview() {
    DEMO = true;
    const banner = $("#previewBanner");
    if (banner) banner.hidden = false;
    setOffline();
  }

  function setRunning(running, action, code) {
    state.running = running;
    document.body.classList.toggle("is-running", running);

    const consoleState = $("#consoleState");
    if (consoleState) {
      consoleState.textContent = running ? t("consoleRunning") : t("consoleIdle");
      consoleState.classList.toggle("running", running);
    }

    const stop = $("#stopJob");
    if (stop) stop.disabled = !running;

    updateButtons();

    if (!running && code !== undefined && code !== null) {
      appendLine("--- " + fmt(t("finished"), { code: code }) + " ---", "done");
    }
  }

  function updateButtons() {
    $$(".action-card").forEach((card) => {
      card.disabled = state.running;
      card.classList.toggle("disabled", state.running);
    });
  }

  function lineClass(text) {
    if (text.indexOf("[X]") !== -1) return "err";
    if (text.indexOf("[!]") !== -1) return "warn";
    if (text.indexOf("[OK]") !== -1) return "ok";
    if (/^==/.test(text)) return "head";
    if (/^\[[123]\/3\]/.test(text)) return "step";
    if (/^---/.test(text)) return "done";
    return "";
  }

  function appendLine(text, forcedClass) {
    const body = $("#consoleBody");
    if (!body) return;
    const empty = body.querySelector(".console-empty");
    if (empty) empty.remove();

    const nearBottom = body.scrollTop + body.clientHeight >= body.scrollHeight - 40;
    const line = document.createElement("div");
    line.className = "ln " + (forcedClass || lineClass(text));
    line.textContent = text === "" ? " " : text;
    body.appendChild(line);

    while (body.childElementCount > 2500) body.removeChild(body.firstChild);
    if (nearBottom) body.scrollTop = body.scrollHeight;
  }

  function clearConsole(showEmpty) {
    const body = $("#consoleBody");
    if (!body) return;
    body.innerHTML = "";
    if (showEmpty !== false) {
      const empty = document.createElement("span");
      empty.className = "console-empty";
      empty.textContent = t("consoleEmpty");
      body.appendChild(empty);
    }
  }

  async function runAction(action) {
    if (DEMO) {
      toast(t("previewBanner"));
      return;
    }
    if (state.running) {
      toast(t("busy"));
      return;
    }

    clearConsole(true);
    state.offset = 0;

    try {
      const response = await fetch(
        API + "/api/run?action=" + encodeURIComponent(action),
        { method: "POST" }
      );
      const data = await response.json();
      if (!response.ok || !data.ok) {
        toast(data.error === "busy" ? t("busy") : (data.error || t("busy")));
        return;
      }
      setRunning(true, action);
      toast(fmt(t("started"), { action: t("actionNames")[action] || action }));
      pollLog();
    } catch (error) {
      toast(t("connectionLost"));
      setRunning(false);
    }
  }

  async function pollLog() {
    if (state.pollTimer) {
      clearTimeout(state.pollTimer);
      state.pollTimer = null;
    }
    try {
      const response = await fetch(API + "/api/log?since=" + state.offset, { cache: "no-store" });
      if (!response.ok) throw new Error("HTTP " + response.status);
      const data = await response.json();
      (data.lines || []).forEach((line) => appendLine(line));
      state.offset = data.next || state.offset;
      if (data.running) {
        state.pollTimer = setTimeout(pollLog, 400);
      } else {
        setRunning(false, data.action, data.code);
        refreshState();
      }
    } catch (error) {
      setRunning(false);
      appendLine("[X] " + t("connectionLost"), "err");
    }
  }

  async function stopJob() {
    if (DEMO) {
      toast(t("previewBanner"));
      return;
    }
    try {
      const response = await fetch(API + "/api/stop", { method: "POST" });
      const data = await response.json();
      toast(data.ok ? t("stopSent") : t("stopNone"));
    } catch (error) {
      toast(t("connectionLost"));
    }
  }

  async function copyLog() {
    const body = $("#consoleBody");
    if (!body) return;
    const text = body.innerText;
    try {
      await navigator.clipboard.writeText(text);
      toast(t("copied"));
    } catch (error) {
      const range = document.createRange();
      range.selectNodeContents(body);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      document.execCommand("copy");
      toast(t("copied"));
    }
  }

  async function openFolder() {
    if (DEMO) {
      toast(t("previewBanner"));
      return;
    }
    try {
      await fetch(API + "/api/open-folder", { method: "POST" });
    } catch (error) {
      toast(t("connectionLost"));
    }
  }

  let toastTimer = null;

  function toast(message) {
    const el = $("#toast");
    if (!el) return;
    el.textContent = message;
    el.classList.add("show");
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 3200);
  }

  function bind() {
    $$(".lang-switch button").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.lang = btn.dataset.lang;
        applyLang();
      });
    });

    const themeBtn = $("#themeToggle");
    if (themeBtn) {
      themeBtn.addEventListener("click", () => {
        state.theme = state.theme === "dark" ? "light" : "dark";
        applyTheme();
      });
    }

    $$(".action-card").forEach((card) => {
      card.addEventListener("click", () => runAction(card.dataset.action));
    });

    const refresh = $("#refreshState");
    if (refresh) refresh.addEventListener("click", refreshState);

    const stop = $("#stopJob");
    if (stop) stop.addEventListener("click", stopJob);

    const clear = $("#clearLog");
    if (clear) {
      clear.addEventListener("click", () => {
        clearConsole(true);
        toast(t("cleared"));
      });
    }

    const copy = $("#copyLog");
    if (copy) copy.addEventListener("click", copyLog);

    const folder = $("#openFolder");
    if (folder) folder.addEventListener("click", openFolder);

    const retry = $("#retryServer");
    if (retry) retry.addEventListener("click", () => location.reload());

    const guideToggle = $("#guideToggle");
    if (guideToggle) {
      guideToggle.addEventListener("click", () => {
        const steps = $("#steps");
        const hidden = steps.classList.toggle("hidden");
        guideToggle.setAttribute("aria-expanded", String(!hidden));
        guideToggle.classList.toggle("open", !hidden);
      });
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    applyTheme();
    applyLang();
    bind();

    if (DEMO) {
      enterPreview();
      updateButtons();
    } else {
      refreshState();
    }

    setInterval(() => {
      if (!state.running && !DEMO) refreshState();
    }, 15000);
  });
})();
