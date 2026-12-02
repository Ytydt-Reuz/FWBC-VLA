(function () {
  const lazyVideo = document.querySelector("[data-lazy-video]");

  if (lazyVideo) {
    lazyVideo.addEventListener(
      "click",
      () => {
        const source = lazyVideo.querySelector("source[data-src]");

        if (!source) {
          return;
        }

        source.src = source.dataset.src;
        source.removeAttribute("data-src");
        lazyVideo.load();
        lazyVideo.play().catch(() => {});
      },
      { once: true }
    );
  }

  const themeButton = document.getElementById("theme-button");
  if (themeButton) {
    const systemTheme = window.matchMedia("(prefers-color-scheme: dark)");
    const isDark = () => {
      const theme = document.documentElement.dataset.theme;
      return theme ? theme === "dark" : systemTheme.matches;
    };
    const updateThemeButton = () => {
      const dark = isDark();
      themeButton.dataset.dark = String(dark);
      themeButton.setAttribute("aria-label", dark ? "Switch to light theme" : "Switch to dark theme");
      themeButton.title = dark ? "Switch to light theme" : "Switch to dark theme";
    };
    themeButton.addEventListener("click", () => {
      const theme = isDark() ? "light" : "dark";
      document.documentElement.dataset.theme = theme;
      try {
        localStorage.setItem("fwbc-theme", theme);
      } catch (error) {}
      updateThemeButton();
    });
    systemTheme.addEventListener("change", updateThemeButton);
    updateThemeButton();
  }

  const menuButton = document.getElementById("menu-button");
  const navLinks = document.getElementById("nav-links");
  if (menuButton && navLinks) {
    const closeMenu = () => {
      navLinks.dataset.open = "false";
      menuButton.setAttribute("aria-expanded", "false");
      menuButton.setAttribute("aria-label", "Open navigation");
    };
    menuButton.addEventListener("click", () => {
      const open = menuButton.getAttribute("aria-expanded") !== "true";
      navLinks.dataset.open = String(open);
      menuButton.setAttribute("aria-expanded", String(open));
      menuButton.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
    });
    navLinks.addEventListener("click", (event) => {
      if (event.target.closest("a")) closeMenu();
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && menuButton.getAttribute("aria-expanded") === "true") {
        closeMenu();
        menuButton.focus();
      }
    });

    const sectionLinks = Array.from(navLinks.querySelectorAll('a[href^="#"]'))
      .map((link) => ({ link, section: document.getElementById(link.hash.slice(1)) }))
      .filter(({ section }) => section);
    let updatePending = false;
    const updateCurrentSection = () => {
      let active = null;
      sectionLinks.forEach(({ link, section }) => {
        if (section.getBoundingClientRect().top <= 180) active = link;
      });
      sectionLinks.forEach(({ link }) => {
        if (link === active) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      });
      updatePending = false;
    };
    window.addEventListener("scroll", () => {
      if (!updatePending) {
        updatePending = true;
        window.requestAnimationFrame(updateCurrentSection);
      }
    }, { passive: true });
    window.addEventListener("resize", updateCurrentSection);
    updateCurrentSection();
  }

  const copyButton = document.getElementById("copy-bibtex");
  const bibtex = document.getElementById("bibtex-code");
  const status = document.getElementById("copy-status");

  if (!copyButton || !bibtex || !status) {
    return;
  }

  copyButton.addEventListener("click", async () => {
    const text = bibtex.textContent.trim();

    try {
      await navigator.clipboard.writeText(text);
      status.textContent = "Copied.";
    } catch (error) {
      status.textContent = "Copy failed. Select the BibTeX text manually.";
    }

    window.setTimeout(() => {
      status.textContent = "";
    }, 2400);
  });
})();
