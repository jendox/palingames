(function () {
  const STORAGE_KEY = "palin_promo_banner_dismissed";

  function readDismissedKey() {
    try {
      return window.localStorage.getItem(STORAGE_KEY);
    } catch {
      return null;
    }
  }

  function writeDismissedKey(value) {
    try {
      window.localStorage.setItem(STORAGE_KEY, value);
    } catch {
      // Ignore storage failures; the banner can reappear on the next page view.
    }
  }

  async function copyTextToClipboard(text) {
    if (navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(text);
      return true;
    }
    const textarea = document.createElement("textarea");
    textarea.value = text;
    textarea.setAttribute("readonly", "");
    textarea.style.position = "fixed";
    textarea.style.left = "-9999px";
    document.body.appendChild(textarea);
    textarea.select();
    let copied = false;
    try {
      copied = document.execCommand("copy");
    } finally {
      document.body.removeChild(textarea);
    }
    return copied;
  }

  function showCopyFeedback(button) {
    const feedback = button.parentElement?.querySelector("[data-promo-site-banner-copy-feedback]");
    if (!feedback) {
      return;
    }
    feedback.classList.remove("hidden");
    window.setTimeout(() => {
      feedback.classList.add("hidden");
    }, 2000);
  }

  function initPromoSiteBanner() {
    const banner = document.querySelector("[data-promo-site-banner]");
    if (!banner) {
      return;
    }

    const dismissKey = banner.dataset.promoDismissKey || "";
    const promoCode = banner.dataset.promoCode || "";
    if (readDismissedKey() === dismissKey) {
      banner.remove();
      return;
    }

    banner.classList.remove("hidden");

    const dismissButton = banner.querySelector("[data-promo-site-banner-dismiss]");
    dismissButton?.addEventListener("click", () => {
      writeDismissedKey(dismissKey);
      banner.remove();
    });

    const copyButton = banner.querySelector("[data-promo-site-banner-copy]");
    copyButton?.addEventListener("click", async () => {
      if (!promoCode) {
        return;
      }
      try {
        const copied = await copyTextToClipboard(promoCode);
        if (copied) {
          showCopyFeedback(copyButton);
        }
      } catch {
        // Non-destructive: ignore clipboard errors.
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initPromoSiteBanner);
  } else {
    initPromoSiteBanner();
  }
})();