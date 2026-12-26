(function () {
  "use strict";

  var defaults = {
    brandName: "AV Rental — Signals",
    tagline: "Dry-hire software built for the second week of the show.",
    mode: "pre-release",
    trialUrl: "https://rental-erp.zalfie.com/trial/",
    repoUrl: "https://github.com/Persistentwanderer/AV_Rental",
    docsUrl: "https://github.com/Persistentwanderer/AV_Rental/blob/signals/docs/ovh-mks-trial-deployment.md",
    waitlistUrl: "mailto:hello@example.com?subject=AV%20Rental%20Signals%20Trial%20Release%20Notice",
    contactEmail: "hello@example.com",
    ovhRegion: "GRA11 (EU)",
    resetScheduleLabel: "Every 6 hours (00:00, 06:00, 12:00, 18:00 UTC)",
    upstreamStatusNote: "Upstream signals-rental/framework-core source is not yet publicly released. This distribution kit fails fast until official code is installed — no placeholder app is served."
  };

  var simStates = [
    {
      summary: "Planned festival tree created: Root job R0 owns independent child rentals Truck A and Truck B (with nested accessories under Truck B).",
      nodes: [
        { name: "Root R0 — Festival", badge: "Planned", pill: "info", stateClass: "", window: "12–14 Nov", version: "v1", detail: "Parent context only; no forced line collapse." },
        { name: "Truck A (Child A)", badge: "Planned", pill: "info", stateClass: "", window: "12–14 Nov", version: "v1", detail: "12× Wash Fixtures, 4× Power Distro" },
        { name: "Truck B (Child B)", badge: "Planned", pill: "info", stateClass: "", window: "12–14 Nov", version: "v1", detail: "Fixture → Clamp → Power Cable (nested)" }
      ]
    },
    {
      summary: "Both trucks dispatched independently. Fulfilment events are recorded separately on A and B.",
      nodes: [
        { name: "Root R0 — Festival", badge: "Active", pill: "info", stateClass: "", window: "12–14 Nov", version: "v1", detail: "Tracks R0 → [A, B] tree." },
        { name: "Truck A (Child A)", badge: "Dispatched", pill: "ok", stateClass: "changed", window: "12–14 Nov", version: "v2", detail: "Own dispatch trace; all lines on hire." },
        { name: "Truck B (Child B)", badge: "Dispatched", pill: "ok", stateClass: "changed", window: "12–14 Nov", version: "v2", detail: "Own dispatch trace; nested accessories out." }
      ]
    },
    {
      summary: "Partial return logged on Truck A with 2 damaged washes & 1 missing cable dispositioned. Truck B's manifest and version remain untouched.",
      nodes: [
        { name: "Root R0 — Festival", badge: "Active", pill: "info", stateClass: "", window: "12–14 Nov", version: "v1", detail: "Unchanged by Truck A's return." },
        { name: "Truck A (Child A)", badge: "Part Returned", pill: "warn", stateClass: "changed", window: "12–14 Nov", version: "v3", detail: "Returned partial; 2 damaged, 1 missing." },
        { name: "Truck B (Child B)", badge: "Dispatched", pill: "ok", stateClass: "", window: "12–14 Nov", version: "v2", detail: "Untouched: manifest & counts unchanged." }
      ]
    },
    {
      summary: "Extending Truck A creates follow-on child A1 (15–17 Nov). Truck A's original window/version and Truck B stay completely unchanged.",
      nodes: [
        { name: "Truck A (Original)", badge: "Part Returned", pill: "warn", stateClass: "", window: "12–14 Nov", version: "v3", detail: "Original ID, dates & lines preserved." },
        { name: "Truck A1 (Extension)", badge: "New Enquiry", pill: "ok", stateClass: "created", window: "15–17 Nov", version: "v1", detail: "Fresh child linked under A with copied lines." },
        { name: "Truck B (Sibling)", badge: "Dispatched", pill: "ok", stateClass: "", window: "12–14 Nov", version: "v2", detail: "Still untouched: 12–14 Nov, v2." }
      ]
    }
  ];

  function copyText(text, btn) {
    function markCopied() {
      var original = btn.textContent;
      btn.textContent = "Copied";
      btn.classList.add("copied");
      setTimeout(function () {
        btn.textContent = original;
        btn.classList.remove("copied");
      }, 1500);
    }

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(markCopied).catch(function () {
        fallbackCopy(text, markCopied);
      });
      return;
    }
    fallbackCopy(text, markCopied);
  }

  function fallbackCopy(text, done) {
    var area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "absolute";
    area.style.left = "-9999px";
    document.body.appendChild(area);
    area.select();
    try {
      document.execCommand("copy");
      done();
    } catch (_err) {
      // ignore clipboard errors in restricted environments
    }
    document.body.removeChild(area);
  }

  function renderSim(index) {
    var state = simStates[index] || simStates[0];
    var grid = document.getElementById("sim-grid");
    var note = document.getElementById("sim-note");
    if (!grid || !note) return;

    grid.textContent = "";
    state.nodes.forEach(function (n) {
      var card = document.createElement("div");
      card.className = "node-card" + (n.stateClass ? " " + n.stateClass : "");

      var head = document.createElement("div");
      head.className = "node-head";

      var name = document.createElement("span");
      name.className = "node-name";
      name.textContent = n.name;

      var pill = document.createElement("span");
      pill.className = "pill " + n.pill;
      pill.textContent = n.badge;

      head.appendChild(name);
      head.appendChild(pill);

      var win = document.createElement("div");
      win.className = "node-meta";
      win.textContent = "Window: " + n.window + " · Version: " + n.version;

      var detail = document.createElement("p");
      detail.style.margin = "8px 0 0";
      detail.style.fontSize = "13px";
      detail.style.color = "var(--muted)";
      detail.textContent = n.detail;

      card.appendChild(head);
      card.appendChild(win);
      card.appendChild(detail);
      grid.appendChild(card);
    });

    note.textContent = state.summary;

    document.querySelectorAll(".sim-tab").forEach(function (tab) {
      var isActive = Number(tab.getAttribute("data-sim-step")) === index;
      tab.classList.toggle("active", isActive);
      tab.setAttribute("aria-selected", isActive ? "true" : "false");
    });
  }

  function applyConfig(cfg) {
    var merged = Object.assign({}, defaults, cfg || {});
    var isLive = merged.mode === "live";

    document.title = merged.brandName + " — Public Trial & OVH MKS Distribution Kit";
    document.querySelectorAll("[data-bind='brandName']").forEach(function (el) {
      el.textContent = merged.brandName;
    });
    document.querySelectorAll("[data-bind='ovhRegion']").forEach(function (el) {
      el.textContent = merged.ovhRegion;
    });
    document.querySelectorAll("[data-bind='resetScheduleLabel']").forEach(function (el) {
      el.textContent = merged.resetScheduleLabel;
    });

    var heroHeadline = document.getElementById("hero-headline");
    if (heroHeadline) heroHeadline.textContent = merged.tagline;

    var statusStrip = document.getElementById("status-strip");
    var heroBadge = document.getElementById("hero-badge");
    var primaryCta = document.getElementById("primary-cta");
    var secondaryCta = document.getElementById("secondary-cta");
    var navCta = document.getElementById("nav-cta");

    if (isLive) {
      if (statusStrip) {
        statusStrip.classList.add("live");
        statusStrip.textContent = "Live Trial Online: Shared sandbox resets " + merged.resetScheduleLabel + ". Hosted in OVH region " + merged.ovhRegion + ".";
      }
      if (heroBadge) heroBadge.textContent = "Public Free Trial · Self-Hostable on OVH MKS";
      if (primaryCta) {
        primaryCta.textContent = "Launch Free Trial →";
        primaryCta.setAttribute("href", merged.trialUrl);
      }
      if (secondaryCta) {
        secondaryCta.textContent = "Self-Host on OVH MKS";
        secondaryCta.setAttribute("href", merged.docsUrl);
      }
      if (navCta) {
        navCta.textContent = "Open Trial";
        navCta.setAttribute("href", merged.trialUrl);
      }
    } else {
      if (statusStrip) {
        statusStrip.classList.remove("live");
        statusStrip.textContent = "Pre-release: " + merged.upstreamStatusNote;
      }
      if (heroBadge) heroBadge.textContent = "Open-Source Distribution Kit · Upstream Signals Pending";
      if (primaryCta) {
        primaryCta.textContent = "Join Release Notice →";
        primaryCta.setAttribute("href", merged.waitlistUrl);
      }
      if (secondaryCta) {
        secondaryCta.textContent = "Browse Deployment Kit";
        secondaryCta.setAttribute("href", merged.repoUrl);
      }
      if (navCta) {
        navCta.textContent = "Get Notified";
        navCta.setAttribute("href", merged.waitlistUrl);
      }
    }

    document.querySelectorAll("[data-href='repoUrl']").forEach(function (el) {
      el.setAttribute("href", merged.repoUrl);
    });
    document.querySelectorAll("[data-href='docsUrl']").forEach(function (el) {
      el.setAttribute("href", merged.docsUrl);
    });
    document.querySelectorAll("[data-href='contactEmail']").forEach(function (el) {
      el.setAttribute("href", "mailto:" + merged.contactEmail);
      el.textContent = merged.contactEmail;
    });
  }

  document.querySelectorAll(".sim-tab").forEach(function (tab) {
    tab.addEventListener("click", function () {
      renderSim(Number(tab.getAttribute("data-sim-step")));
    });
  });

  document.querySelectorAll("[data-copy-code]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var id = btn.getAttribute("data-copy-code");
      var el = document.getElementById(id);
      if (el) copyText(el.textContent.trim(), btn);
    });
  });

  renderSim(0);

  fetch("./site-config.json", { cache: "no-store" })
    .then(function (res) {
      if (!res.ok) throw new Error("site-config fetch failed");
      return res.json();
    })
    .then(applyConfig)
    .catch(function () {
      applyConfig(defaults);
    });
})();
