const preview = document.querySelector("[data-wallpapers]");
const theme = preview.querySelector("#wallpaper-theme");
const appearance = preview.querySelector("#wallpaper-appearance");
const image = preview.querySelector("#wallpaper-image");
const previewTitle = preview.querySelector("#preview-title").textContent;
const captions = preview.querySelectorAll("[data-caption]");
const samples = preview.querySelectorAll("[data-sample]");

function updatePreview() {
  const selectedTheme = theme.selectedOptions[0];
  const modeLabel = appearance.selectedOptions[0].text;
  const quote = selectedTheme.dataset.quote;
  const wallpaper = `${preview.dataset.wallpapers}/${theme.value}/${appearance.value}`;
  image.srcset = `${wallpaper}-768.webp 768w, ${wallpaper}.webp 1280w`;
  image.src = `${wallpaper}.webp`;
  image.alt = `${previewTitle}: ${selectedTheme.text} (${modeLabel})`;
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
