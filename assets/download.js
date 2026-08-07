/*
 * Download helper for /codex/download/.
 *
 * Progressive enhancement only: the page ships working links to the official
 * GitHub releases page. This script upgrades them to a direct, architecture-
 * correct asset link for the current release. If the API is rate-limited,
 * blocked or slow, the static fallback stays exactly as it was.
 *
 * Nothing is proxied or rehosted — every URL points at github.com.
 */
(function () {
  "use strict";

  var REPO = "openai/codex";
  var API = "https://api.github.com/repos/" + REPO + "/releases/latest";
  var RELEASES = "https://github.com/" + REPO + "/releases";

  // asset basename per platform+arch, from the codex release naming scheme
  var TARGETS = {
    "windows-x64": "codex-x86_64-pc-windows-msvc.exe",
    "windows-arm64": "codex-aarch64-pc-windows-msvc.exe",
    "macos-arm64": "codex-aarch64-apple-darwin.tar.gz",
    "macos-x64": "codex-x86_64-apple-darwin.tar.gz",
    "linux-x64": "codex-x86_64-unknown-linux-musl.tar.gz",
    "linux-arm64": "codex-aarch64-unknown-linux-musl.tar.gz"
  };

  var LABELS = {
    windows: "Windows",
    macos: "macOS",
    linux: "Linux"
  };

  function detectOS() {
    var d = navigator.userAgentData;
    var p = (d && d.platform) || navigator.platform || "";
    var ua = navigator.userAgent || "";
    var s = (p + " " + ua).toLowerCase();
    if (s.indexOf("win") > -1) return "windows";
    if (s.indexOf("mac") > -1 || s.indexOf("darwin") > -1) return "macos";
    if (s.indexOf("linux") > -1 || s.indexOf("android") > -1) return "linux";
    return null;
  }

  // Architecture is only reliably available in Chromium via high-entropy hints.
  function detectArch() {
    var d = navigator.userAgentData;
    if (d && d.getHighEntropyValues) {
      return d.getHighEntropyValues(["architecture"]).then(function (v) {
        return v.architecture === "arm" ? "arm64" : "x64";
      }).catch(function () { return null; });
    }
    // Apple Silicon and ARM Windows both commonly surface in the UA string.
    var ua = (navigator.userAgent || "").toLowerCase();
    if (ua.indexOf("arm64") > -1 || ua.indexOf("aarch64") > -1) {
      return Promise.resolve("arm64");
    }
    return Promise.resolve(null);
  }

  function render(os, arch, tag, assets) {
    var box = document.getElementById("dl-primary");
    if (!box) return;

    var key = os + "-" + (arch || "x64");
    var wanted = TARGETS[key];
    var url = null;

    if (assets && wanted) {
      for (var i = 0; i < assets.length; i++) {
        if (assets[i].name === wanted) { url = assets[i].browser_download_url; break; }
      }
    }
    if (!url && wanted && tag) {
      url = "https://github.com/" + REPO + "/releases/download/" + tag + "/" + wanted;
    }
    if (!url) return; // keep the static fallback

    var archNote = arch ? (arch === "arm64" ? "ARM64" : "x64") : "x64 (assumed)";
    var verNote = tag ? tag.replace(/^rust-/, "") : "latest";

    box.innerHTML =
      '<p class="dl-detected">Detected <b>' + LABELS[os] + " &middot; " + archNote + "</b>" +
      (tag ? ' &middot; Codex <b>' + esc(verNote) + "</b>" : "") + "</p>" +
      '<a class="dl-btn" href="' + url + '" rel="nofollow noopener">Download ' + esc(wanted) + "</a>" +
      '<p class="dl-note">Hosted by GitHub, from the official <code>' + REPO + "</code> release. " +
      'Wrong machine? <a href="' + RELEASES + '" rel="nofollow noopener">Browse all assets</a>.</p>';
  }

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  var os = detectOS();
  if (!os) return;

  detectArch().then(function (arch) {
    // The static markup stays untouched until the API answers. If the request is
    // blocked, rate-limited or times out, that fallback is what the user keeps.
    var ctl = typeof AbortController !== "undefined" ? new AbortController() : null;
    if (ctl) setTimeout(function () { ctl.abort(); }, 4000);

    fetch(API, ctl ? { signal: ctl.signal } : undefined)
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (rel) {
        if (rel && rel.tag_name) render(os, arch, rel.tag_name, rel.assets);
      })
      .catch(function () { /* static fallback already rendered */ });
  });
})();
