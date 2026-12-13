const preview = document.querySelector("[data-wallpapers]");
const theme = preview.querySelector("#wallpaper-theme");
const appearance = preview.querySelector("#wallpaper-appearance");
const image = preview.querySelector("#wallpaper-image");
const fullsize = preview.querySelector("#wallpaper-fullsize");
const previewTitle = preview.querySelector("#preview-title").textContent;
const captions = preview.querySelectorAll("[data-caption]");
const samples = preview.querySelectorAll("[data-sample]");

function updatePreview() {
  const selectedTheme = theme.selectedOptions[0];
  const modeLabel = appearance.selectedOptions[0].text;
  const quote = selectedTheme.dataset.quote;
  const highContrast = appearance.value.startsWith("contrast-");
  const asset = highContrast ? `three-languages-${appearance.value}` : appearance.value;
  const wallpaper = `${preview.dataset.wallpapers}/${theme.value}/${asset}`;
  image.srcset = `${wallpaper}-768.webp 768w, ${wallpaper}.webp 1280w`;
  image.src = `${wallpaper}.webp`;
  fullsize.href = `${wallpaper}.webp`;
  const languages = highContrast ? ` — ${preview.dataset.contrastLanguages}` : "";
  image.alt = `${previewTitle}: ${selectedTheme.text} (${modeLabel})${languages}`;
  for (const caption of captions) {
    caption.hidden = caption.dataset.caption !== quote;
  }
  for (const sample of samples) {
    sample.setAttribute("aria-pressed", String(sample.dataset.sample === quote));
  }
}

theme.addEventListener("change", updatePreview);
appearance.addEventListener("change", updatePreview);
for (const sample of samples) {
  sample.addEventListener("click", () => {
    theme.value = sample.dataset.theme;
    updatePreview();
  });
}
updatePreview();
preview.querySelector(".preview-controls").hidden = false;
preview.querySelector(".examples").hidden = false;

const quotes = document.querySelector(".quotes");
const languageSelects = Array.from(quotes.querySelectorAll("[data-quote-language-slot]"));
const quoteTranslations = JSON.parse(document.querySelector("#quote-translations").textContent);
const quoteBlocks = quotes.querySelectorAll("[data-quote]");
const quoteLanguages = languageSelects.map(select => select.value);

function updateQuoteLanguages() {
  for (const block of quoteBlocks) {
    for (const translation of block.querySelectorAll("[data-quote-language]")) {
      const code = quoteLanguages[Number(translation.dataset.quoteLanguage)];
      const data = quoteTranslations[code];
      const label = translation.querySelector(".quote-language");
      const text = translation.querySelector("p");
      label.lang = text.lang = code;
      label.dir = text.dir = data.dir;
      label.textContent = data.name;
      text.textContent = data.quotes[block.dataset.quote];
    }
  }
}

for (const [slot, select] of languageSelects.entries()) {
  select.addEventListener("change", () => {
    const duplicate = quoteLanguages.indexOf(select.value);
    if (duplicate !== -1 && duplicate !== slot) {
      quoteLanguages[duplicate] = quoteLanguages[slot];
      languageSelects[duplicate].value = quoteLanguages[duplicate];
    }
    quoteLanguages[slot] = select.value;
    updateQuoteLanguages();
  });
}
updateQuoteLanguages();
quotes.querySelector(".quote-controls").hidden = false;
