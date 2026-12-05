/*
 * 언어 자동 선택: 첫 방문이면 브라우저 언어의 페이지로 옮긴다(지원하지 않는 언어는 영어).
 * 언어 메뉴에서 직접 고른 언어는 이 브라우저에 기억해 두고 다음부터 그 언어를 따른다.
 * 대상 주소는 빌드가 넣은 data-alt(같은 페이지의 언어별 상대 경로)에서만 고른다.
 */
(function () {
  "use strict";
  var KEY = "securebox.lang";
  var script = document.currentScript;
  var alt;
  try {
    alt = JSON.parse(script.getAttribute("data-alt"));
  } catch (e) {
    return;
  }

  function match(tag) {
    var parts = String(tag || "").toLowerCase().split(/[-_]/);
    var base = parts[0];
    if (base === "zh") {
      for (var i = 1; i < parts.length; i++) {
        if (parts[i] === "hant" || parts[i] === "tw" || parts[i] === "hk" || parts[i] === "mo") return "zh-TW";
      }
      return "zh-CN";
    }
    if (base === "tl" || base === "fil") return "fil";
    return Object.prototype.hasOwnProperty.call(alt, base) ? base : null;
  }

  function browserChoice() {
    var list = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language];
    for (var i = 0; i < list.length; i++) {
      var hit = match(list[i]);
      if (hit) return hit;
    }
    return "en";
  }

  var saved = null;
  try {
    saved = window.localStorage.getItem(KEY);
  } catch (e) {
    saved = null;
  }
  var want = saved && Object.prototype.hasOwnProperty.call(alt, saved) ? saved : browserChoice();
  if (want !== document.documentElement.lang && alt[want]) {
    window.location.replace(alt[want] + window.location.search + window.location.hash);
    return;
  }

  document.addEventListener("click", function (event) {
    var link = event.target && event.target.closest ? event.target.closest(".lang-switch a[hreflang]") : null;
    if (!link) return;
    try {
      window.localStorage.setItem(KEY, link.getAttribute("hreflang"));
    } catch (e) {
      /* 저장할 수 없으면 이번 이동만 따른다 */
    }
  });
})();
