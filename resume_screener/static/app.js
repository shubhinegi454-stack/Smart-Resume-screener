/* Smart Resume Screener: small, dependency-free interactions. The pages still work (and show everything) without JavaScript. */
(function () {
  "use strict";
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---- toast ---- */
  var toastTimer;
  function toast(msg) {
    var t = $("#toast"); if (!t) return;
    t.textContent = msg; t.classList.add("show"); clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.classList.remove("show"); }, 2200);
  }

  /* ---- theme ---- */
  var tt = $("#theme-toggle");
  if (tt) tt.addEventListener("click", function () {
    var next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem("theme", next); } catch (e) {}
  });

  /* ---- time-of-day greeting ---- */
  var g = $("#greeting");
  if (g) { var h = new Date().getHours(); g.textContent = (h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening") + ". Check a resume."; }

  /* ---- tabs (every role=tablist) ---- */
  function tabsFor(list) {
    var tabs = $$('[role="tab"]', list);
    function show(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab; t.setAttribute("aria-selected", on); t.tabIndex = on ? 0 : -1;
        var p = document.getElementById(t.getAttribute("aria-controls")); if (p) p.classList.toggle("active", on);
      });
      if (focus) tab.focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { show(t); });
      t.addEventListener("keydown", function (e) {
        if (e.key === "ArrowRight") { e.preventDefault(); show(tabs[(i + 1) % tabs.length], true); }
        if (e.key === "ArrowLeft") { e.preventDefault(); show(tabs[(i - 1 + tabs.length) % tabs.length], true); }
      });
    });
    show(tabs.filter(function (t) { return t.getAttribute("aria-selected") === "true"; })[0] || tabs[0]);
    list.showTab = show; list.tabList = tabs;
  }
  var lists = $$('[role="tablist"]'); lists.forEach(tabsFor);
  function openRolesTab() {
    var home = $("#tab-roles"); if (home) home.click();
  }
  if (location.hash === "#roles") openRolesTab();
  window.addEventListener("hashchange", function () { if (location.hash === "#roles") openRolesTab(); });
  $$("[data-nav-roles]").forEach(function (a) { a.addEventListener("click", function () { if ($("#tab-roles")) { openRolesTab(); } }); });

  /* ---- file drop zones ---- */
  var OK = /\.(pdf|docx|txt)$/i, MAX = 5 * 1024 * 1024;
  $$("[data-drop]").forEach(function (box) {
    var input = $("input[type=file]", box), info = $(".drop-file", box), name = $(".drop-name", box),
        nxt = box.nextElementSibling, err = (nxt && nxt.classList.contains("drop-error")) ? nxt : $(".drop-error", box);
    function clear() { input.value = ""; box.classList.remove("has-file"); info.hidden = true; }
    function check() {
      err.hidden = true; var f = input.files && input.files[0];
      if (!f) return clear();
      var bad = !OK.test(f.name) ? "That file type is not supported. Choose a PDF, DOCX or TXT file."
        : f.size > MAX ? "That file is larger than 5 MB. Choose a smaller file or save it again with fewer images." : "";
      if (bad) { clear(); err.textContent = bad; err.hidden = false; return; }
      name.textContent = f.name + " (" + (f.size < 1048576 ? Math.max(1, Math.round(f.size / 1024)) + " KB" : (f.size / 1048576).toFixed(1) + " MB") + ")";
      info.hidden = false; box.classList.add("has-file");
    }
    input.addEventListener("change", check);
    $(".drop-clear", box).addEventListener("click", function () { clear(); err.hidden = true; });
    ["dragenter", "dragover"].forEach(function (ev) { box.addEventListener(ev, function () { box.classList.add("is-over"); }); });
    ["dragleave", "drop"].forEach(function (ev) { box.addEventListener(ev, function () { box.classList.remove("is-over"); }); });
  });

  /* ---- sample job descriptions ---- */
  var SAMPLES = {
    software: "Software Engineer\n\nRequirements\n- 1+ years of experience building software\n- Bachelor's degree in Computer Science or a related field\n- Python or Java, SQL and REST API\n- Data Structures, Algorithms and OOP\n- Git for version control\n\nNice to have\n- Docker, AWS\n- Agile and Jira",
    analyst: "Data Analyst\n\nRequirements\n- Bachelor's degree in Computer Science, Statistics or a related field\n- SQL, Excel and Python with Pandas\n- Data Analysis and Data Visualization with Power BI or Tableau\n- Statistics fundamentals\n\nNice to have\n- Data Cleaning and ETL\n- Matplotlib",
    ml: "Machine Learning Engineer\n\nRequirements\n- 1+ years of experience in machine learning\n- Bachelor's degree in Computer Science\n- Python, scikit-learn, Pandas and NumPy\n- Machine Learning fundamentals and Git\n\nNice to have\n- TensorFlow or PyTorch\n- Docker and AWS\n- Deep Learning and NLP"
  };
  $$("[data-sample]").forEach(function (b) {
    b.addEventListener("click", function () {
      var ta = $("#jd_text"), title = $("#title"); ta.value = SAMPLES[b.dataset.sample];
      if (title && !title.value) title.value = SAMPLES[b.dataset.sample].split("\n")[0];
      ta.focus(); toast("Sample job description added. Edit it or use it as it is.");
    });
  });

  /* ---- loading screen on submit ---- */
  $$("form[data-loading]").forEach(function (f) {
    f.addEventListener("submit", function () {
      if (!f.checkValidity()) return;
      var ov = $("#overlay"), msg = $("#overlay-msg"); if (!ov) return;
      var steps = ["Reading the resume", "Removing personal details", "Finding skills and experience", "Comparing with the job", "Writing your report"], i = 0;
      msg.textContent = steps[0]; ov.classList.add("show");
      setInterval(function () { i = Math.min(i + 1, steps.length - 1); msg.textContent = steps[i]; }, 1400);
      $$("button[type=submit]", f).forEach(function (b) { b.disabled = true; });
    });
  });

  /* ---- result animations: rays light up one by one, number counts up, bars fill ---- */
  function countUp(el, to, decimals, ms) {
    if (reduce) return; var t0 = null;
    function step(ts) {
      if (t0 === null) t0 = ts; var p = Math.min(1, (ts - t0) / ms), e = 1 - Math.pow(1 - p, 3);
      el.textContent = (to * e).toFixed(decimals) + (el.dataset.suffix || ""); if (p < 1) requestAnimationFrame(step);
    }
    el.textContent = (0).toFixed(decimals) + (el.dataset.suffix || ""); requestAnimationFrame(step);
  }
  $$(".donut").forEach(function (d) {
    var prog = $(".prog", d), num = $(".num", d); if (reduce || !prog) return;
    var final = prog.getAttribute("stroke-dashoffset"), full = prog.getAttribute("stroke-dasharray").split(" ")[0];
    prog.setAttribute("stroke-dashoffset", full);
    requestAnimationFrame(function () { requestAnimationFrame(function () {
      prog.setAttribute("stroke-dashoffset", final);
      if (num) countUp(num, parseFloat(num.dataset.count), 1, 1200);
    }); });
  });
  $$(".bar i[data-w]").forEach(function (b) {
    if (reduce) return; b.style.width = "0"; setTimeout(function () { b.style.width = b.dataset.w + "%"; }, 120);
  });
  $$("[data-count]:not(.num)").forEach(function (el) { countUp(el, parseFloat(el.dataset.count), 0, 900); });

  /* ---- copy interview questions ---- */
  var cq = $("#copy-q");
  if (cq) cq.addEventListener("click", function () {
    var text = $$(".q-list li span").map(function (s, i) { return (i + 1) + ". " + s.textContent.trim(); }).join("\n");
    function done() { toast("Questions copied"); }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(done, fallback); else fallback();
    function fallback() {
      var ta = document.createElement("textarea"); ta.value = text; document.body.appendChild(ta); ta.select();
      try { document.execCommand("copy"); done(); } catch (e) { toast("Copy did not work. Select the questions and copy them by hand."); }
      document.body.removeChild(ta);
    }
  });
  var pb = $("#print-btn"); if (pb) pb.addEventListener("click", function () { window.print(); });

  /* ---- saved openings (kept in this browser only) ---- */
  var KEY = "savedOpenings";
  function loadSaved() { try { return JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (e) { return []; } }
  function storeSaved(a) { try { localStorage.setItem(KEY, JSON.stringify(a)); } catch (e) {} }
  var saved = loadSaved();
  $$(".job").forEach(function (job) {
    var btn = $(".save", job), id = job.dataset.id;
    btn.setAttribute("aria-pressed", saved.indexOf(id) > -1);
    btn.addEventListener("click", function () {
      saved = loadSaved(); var i = saved.indexOf(id);
      if (i > -1) saved.splice(i, 1); else saved.push(id); storeSaved(saved);
      btn.setAttribute("aria-pressed", i === -1); toast(i === -1 ? "Saved in this browser" : "Removed from saved"); applyFilters();
    });
    var more = $(".more", job), box = $(".job-more", job);
    more.addEventListener("click", function () { var open = box.hidden; box.hidden = !open; more.setAttribute("aria-expanded", open); more.textContent = open ? "Hide skills" : "Skills"; });
  });

  /* ---- filter sample openings ---- */
  var fl = $("[data-filters]"), applyFilters = function () {};
  if (fl) {
    var mode = $("#f-mode"), level = $("#f-level"), q = $("#f-q"), only = $("#f-saved"), items = $$(".job"), count = $("#f-count"), empty = $("#f-empty");
    applyFilters = function () {
      var n = 0, term = q.value.trim().toLowerCase(), keep = only.getAttribute("aria-pressed") === "true", sv = loadSaved();
      items.forEach(function (it) {
        var ok = (!mode.value || it.dataset.mode === mode.value) && (!level.value || it.dataset.level === level.value) &&
                 (!term || it.dataset.text.indexOf(term) > -1) && (!keep || sv.indexOf(it.dataset.id) > -1);
        it.hidden = !ok; if (ok) n++;
      });
      count.textContent = "Showing " + n + " of " + items.length; empty.hidden = n > 0;
    };
    [mode, level].forEach(function (c) { c.addEventListener("change", applyFilters); }); q.addEventListener("input", applyFilters);
    only.addEventListener("click", function () { only.setAttribute("aria-pressed", only.getAttribute("aria-pressed") !== "true"); applyFilters(); });
    $("#f-clear").addEventListener("click", function () { mode.value = ""; level.value = ""; q.value = ""; only.setAttribute("aria-pressed", "false"); applyFilters(); });
    applyFilters();
    var top = $("#top-search");
    if (top) top.addEventListener("input", function () {
      q.value = top.value; applyFilters();
      var panel = q.closest(".panel");
      if (panel) { var tab = $('[role="tab"][aria-controls="' + panel.id + '"]'); if (tab && tab.getAttribute("aria-selected") !== "true") tab.click(); }
      if (top.value && q.scrollIntoView) q.scrollIntoView({ block: "center" });
    });
  }

  /* ---- about dialog and mobile menu ---- */
  var dlg = $("#about"), ao = $("#about-open");
  if (dlg && ao) ao.addEventListener("click", function () { if (dlg.showModal) dlg.showModal(); else dlg.setAttribute("open", ""); });
  var mb = $("#menu-btn"), side = $("#side");
  if (mb && side) mb.addEventListener("click", function () { var o = side.classList.toggle("open"); mb.setAttribute("aria-expanded", o); });
})();
