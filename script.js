(() => {
  "use strict";

  document.documentElement.classList.add("js");

  const focusWithoutScroll = (element) => {
    if (!element || !element.isConnected || typeof element.focus !== "function") return;
    element.focus({ preventScroll: true });
  };

  const prepareStatus = (element) => {
    if (!element) return;
    element.setAttribute("role", "status");
    element.setAttribute("aria-live", "polite");
    element.setAttribute("aria-atomic", "true");
  };

  function initMenu() {
    const toggle = document.querySelector("[data-menu-toggle]");
    const navigation = document.getElementById("primary-nav");
    if (!toggle || !navigation) return;

    const desktop = window.matchMedia("(min-width: 900px)");
    toggle.setAttribute("aria-controls", navigation.id);
    toggle.setAttribute("type", "button");

    const setOpen = (open, restoreFocus = false) => {
      const expanded = Boolean(open && !desktop.matches);
      toggle.setAttribute("aria-expanded", String(expanded));
      document.body.classList.toggle("menu-open", expanded);
      navigation.inert = !desktop.matches && !expanded;
      if (restoreFocus) focusWithoutScroll(toggle);
    };

    toggle.addEventListener("click", () => {
      setOpen(toggle.getAttribute("aria-expanded") !== "true");
    });

    navigation.addEventListener("click", (event) => {
      if (event.target instanceof Element && event.target.closest("a[href]")) {
        setOpen(false);
      }
    });

    document.addEventListener("keydown", (event) => {
      if (event.defaultPrevented || document.querySelector("dialog[open]")) return;
      if (event.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
        event.preventDefault();
        setOpen(false, true);
      }
    });

    const handleBreakpoint = () => {
      const focusIsInNavigation = navigation.contains(document.activeElement);
      const focusIsOnToggle = document.activeElement === toggle;
      setOpen(false, !desktop.matches && focusIsInNavigation);
      if (desktop.matches && focusIsOnToggle) {
        focusWithoutScroll(navigation.querySelector("a[href]"));
      }
    };
    if (typeof desktop.addEventListener === "function") {
      desktop.addEventListener("change", handleBreakpoint);
    } else {
      desktop.addListener(handleBreakpoint);
    }

    setOpen(false);
  }

  function initFilters() {
    const filters = document.querySelector("[data-project-filters]");
    if (!filters) return;

    const buttons = Array.from(filters.querySelectorAll("[data-filter]"));
    const cards = Array.from(document.querySelectorAll("[data-project-card]"));
    if (!buttons.length || !cards.length) return;

    const status = document.querySelector("[data-filter-status]");
    prepareStatus(status);

    const applyFilter = (category) => {
      let visible = 0;
      cards.forEach((card) => {
        const categories = (card.dataset.categories || "").trim().split(/\s+/);
        const matches = category === "all" || categories.includes(category);
        card.hidden = !matches;
        if (matches) visible += 1;
      });

      buttons.forEach((button) => {
        button.setAttribute("aria-pressed", String(button.dataset.filter === category));
      });

      if (status) {
        const suffix = visible === 1 ? "" : "s";
        status.textContent = `${visible} projet${suffix} affiché${suffix} sur ${cards.length}.`;
      }
    };

    buttons.forEach((button) => {
      button.setAttribute("type", "button");
      button.addEventListener("click", () => applyFilter(button.dataset.filter || "all"));
    });

    const initial = buttons.find((button) => button.getAttribute("aria-pressed") === "true")
      || buttons.find((button) => button.dataset.filter === "all")
      || buttons[0];
    applyFilter(initial.dataset.filter || "all");
    filters.hidden = false;
  }

  function initLightbox() {
    const viewer = document.getElementById("image-viewer");
    if (!viewer || typeof viewer.showModal !== "function") return;

    const picture = viewer.querySelector("[data-viewer-image]");
    const caption = viewer.querySelector("[data-viewer-caption]");
    const closeButton = viewer.querySelector("[data-viewer-close]");
    if (!picture || !caption || !closeButton) return;

    let returnTarget = null;
    closeButton.setAttribute("type", "button");
    if (!viewer.hasAttribute("aria-label") && !viewer.hasAttribute("aria-labelledby")) {
      viewer.setAttribute("aria-label", "Aperçu de l’image");
    }
    if (caption.id && !viewer.hasAttribute("aria-describedby")) {
      viewer.setAttribute("aria-describedby", caption.id);
    }

    const closeViewer = () => {
      if (viewer.open) viewer.close();
    };

    document.addEventListener("click", (event) => {
      if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey
        || event.shiftKey || event.altKey || !(event.target instanceof Element)) return;

      const link = event.target.closest("a[data-lightbox][href]");
      if (!link || link.hasAttribute("download") || viewer.open) return;

      const thumbnail = link.querySelector("img");
      const description = (link.dataset.caption || (thumbnail && thumbnail.alt) || "").trim();
      picture.src = link.href;
      picture.alt = (thumbnail && thumbnail.alt) || description || "Capture du projet";
      caption.textContent = description;
      returnTarget = link;

      try {
        viewer.showModal();
      } catch {
        picture.removeAttribute("src");
        returnTarget = null;
        return;
      }

      event.preventDefault();
      focusWithoutScroll(closeButton);
    });

    closeButton.addEventListener("click", closeViewer);
    viewer.addEventListener("cancel", (event) => {
      event.preventDefault();
      closeViewer();
    });
    viewer.addEventListener("click", (event) => {
      if (event.target !== viewer) return;
      const bounds = viewer.getBoundingClientRect();
      if (event.clientX < bounds.left || event.clientX > bounds.right
        || event.clientY < bounds.top || event.clientY > bounds.bottom) {
        closeViewer();
      }
    });
    viewer.addEventListener("close", () => {
      picture.removeAttribute("src");
      picture.alt = "";
      caption.textContent = "";
      focusWithoutScroll(returnTarget);
      returnTarget = null;
    });
  }

  function initEmailCopy() {
    const buttons = document.querySelectorAll("[data-copy-email]");
    const status = document.querySelector("[data-copy-status]");
    prepareStatus(status);

    buttons.forEach((button) => {
      let copying = false;
      button.hidden = false;
      button.setAttribute("type", "button");
      button.addEventListener("click", async () => {
        if (copying) return;
        copying = true;
        button.setAttribute("aria-busy", "true");
        if (status) status.textContent = "";

        try {
          const email = (button.dataset.email || "").trim();
          if (!email || !window.isSecureContext || !navigator.clipboard
            || typeof navigator.clipboard.writeText !== "function") {
            throw new Error("Clipboard unavailable");
          }
          await navigator.clipboard.writeText(email);
          if (status) status.textContent = "Adresse e-mail copiée.";
        } catch {
          if (status) status.textContent = "Sélectionnez l’adresse pour la copier.";
        } finally {
          copying = false;
          button.removeAttribute("aria-busy");
        }
      });
    });
  }

  // Sommaire des fiches : signale la section en cours de lecture.
  function initSectionNav() {
    const nav = document.querySelector(".project-nav");
    if (!nav) return;

    const entries = Array.from(nav.querySelectorAll('a[href^="#"]'))
      .map((link) => ({ link, target: document.getElementById(decodeURIComponent(link.hash.slice(1))) }))
      .filter((entry) => entry.target);
    if (!entries.length) return;

    let current = null;
    let pending = false;

    const update = () => {
      pending = false;
      // Une section devient active lorsqu’elle atteint le haut de l’écran, sous l’en-tête fixe.
      const header = document.querySelector(".site-header");
      const padding = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
      const offset = Math.max(header ? header.offsetHeight : 0, padding) + 40;
      let active = null;
      entries.forEach((entry) => {
        if (entry.target.getBoundingClientRect().top <= offset) active = entry;
      });
      const last = entries[entries.length - 1];
      const lastBottom = last.target.getBoundingClientRect().bottom;
      if (active && lastBottom <= window.innerHeight && window.innerHeight + window.scrollY
        >= document.documentElement.scrollHeight - 2) {
        active = last;
      }
      if (active === current) return;
      if (current) current.link.removeAttribute("aria-current");
      if (active) active.link.setAttribute("aria-current", "true");
      current = active;
    };

    const schedule = () => {
      if (pending) return;
      pending = true;
      window.requestAnimationFrame(update);
    };

    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    window.addEventListener("hashchange", schedule);
    update();
  }

  function init() {
    initMenu();
    initFilters();
    initLightbox();
    initEmailCopy();
    initSectionNav();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init, { once: true });
  } else {
    init();
  }
})();
