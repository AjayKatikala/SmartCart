/* SmartCart frontend behaviour — vanilla JS, no external dependencies. */
(function () {
  "use strict";
  var prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  document.addEventListener("DOMContentLoaded", function () {
    initMobileNav();
    initLiveSearch();
    initToasts();
    initAddToCartFeedback();
    initReveal();
    initBackToTop();
    initNewsletter();
  });

  /* Mobile menu toggle */
  function initMobileNav() {
    var toggle = document.querySelector(".nav-toggle");
    var nav = document.getElementById("site-nav");
    if (!toggle || !nav) return;
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    });
    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) {
        nav.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  /* Live client-side filtering of product cards.
     Works alongside the server-side ?q= search: typing filters the cards
     already on the page instantly; submitting still does a full search. */
  function initLiveSearch() {
    var inputs = Array.prototype.slice.call(document.querySelectorAll(".js-live-search"));
    var cards = Array.prototype.slice.call(document.querySelectorAll(".product-card[data-search]"));
    if (!inputs.length || !cards.length) return;
    var countEl = document.getElementById("results-count");
    var noResults = document.getElementById("no-live-results");
    var grid = document.getElementById("product-grid");
    var clearBtn = document.getElementById("clear-live-search");
    var initialCount = countEl ? countEl.textContent : "";

    function applyFilter(rawValue, source) {
      var query = rawValue.trim().toLowerCase();
      inputs.forEach(function (input) {
        if (input !== source) input.value = rawValue;
      });
      var visible = 0;
      cards.forEach(function (card) {
        var match = !query || card.getAttribute("data-search").indexOf(query) !== -1;
        card.style.display = match ? "" : "none";
        if (match) {
          visible += 1;
          card.classList.add("in"); // never leave a filtered card hidden by reveal
        }
      });
      if (noResults) noResults.hidden = visible !== 0;
      if (grid) grid.style.display = visible === 0 ? "none" : "";
      if (countEl) {
        countEl.textContent = query
          ? visible + " product" + (visible === 1 ? "" : "s") + " matching “" + rawValue.trim() + "”"
          : initialCount;
      }
    }

    inputs.forEach(function (input) {
      input.addEventListener("input", function () {
        applyFilter(input.value, input);
      });
    });
    if (clearBtn) {
      clearBtn.addEventListener("click", function () {
        applyFilter("", null);
        if (inputs[0]) inputs[0].focus();
      });
    }
  }

  /* Toast messages: dismiss button + auto-dismiss */
  function initToasts() {
    document.querySelectorAll(".toast").forEach(function (toast) {
      function dismiss() {
        toast.classList.add("toast-hide");
        window.setTimeout(function () { toast.remove(); }, prefersReducedMotion ? 0 : 320);
      }
      var close = toast.querySelector(".toast-close");
      if (close) close.addEventListener("click", dismiss);
      window.setTimeout(dismiss, 6000);
    });
  }

  /* Add-to-cart / place-order button feedback (form still submits normally) */
  function initAddToCartFeedback() {
    document.querySelectorAll(".js-add-to-cart, .js-place-order").forEach(function (button) {
      var form = button.closest("form");
      if (!form) return;
      form.addEventListener("submit", function () {
        if (button.disabled) return;
        button.disabled = true;
        button.setAttribute("aria-busy", "true");
        button.textContent = button.classList.contains("js-place-order")
          ? "Placing your order…"
          : "Adding to cart…";
      });
    });
  }

  /* Scroll-reveal animations */
  function initReveal() {
    var items = document.querySelectorAll(".reveal");
    if (!items.length) return;
    if (prefersReducedMotion || !("IntersectionObserver" in window)) {
      items.forEach(function (item) { item.classList.add("in"); });
      return;
    }
    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry, index) {
          if (entry.isIntersecting) {
            window.setTimeout(function () {
              entry.target.classList.add("in");
            }, Math.min(index, 4) * 70);
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -30px 0px" }
    );
    items.forEach(function (item) { observer.observe(item); });
  }

  /* Back-to-top button */
  function initBackToTop() {
    var button = document.querySelector(".back-to-top");
    if (!button) return;
    function onScroll() {
      button.classList.toggle("show", window.scrollY > 600);
    }
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    button.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: prefersReducedMotion ? "auto" : "smooth" });
    });
  }

  /* Demo newsletter: acknowledge without sending anything anywhere */
  function initNewsletter() {
    var form = document.querySelector(".js-newsletter");
    if (!form) return;
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var input = form.querySelector("input[type='email']");
      showToast("Thanks — this is a demo newsletter, so nothing was sent or stored.");
      if (input) input.value = "";
    });
  }

  function showToast(message) {
    var stack = document.querySelector(".toast-stack");
    if (!stack) {
      stack = document.createElement("div");
      stack.className = "toast-stack";
      stack.setAttribute("aria-live", "polite");
      document.body.appendChild(stack);
    }
    var toast = document.createElement("div");
    toast.className = "toast";
    toast.setAttribute("role", "status");
    var text = document.createElement("p");
    text.textContent = message;
    var close = document.createElement("button");
    close.className = "toast-close";
    close.type = "button";
    close.setAttribute("aria-label", "Dismiss message");
    close.innerHTML = "&times;";
    toast.appendChild(text);
    toast.appendChild(close);
    stack.appendChild(toast);
    close.addEventListener("click", function () { toast.remove(); });
    window.setTimeout(function () { toast.remove(); }, 6000);
  }
})();
