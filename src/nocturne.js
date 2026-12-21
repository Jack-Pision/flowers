const host = document.querySelector("#night-scene");
const pixelInput = document.querySelector("#pixel-size");
const pixelValue = document.querySelector("#pixel-value");
const canvas = document.createElement("canvas");
const context = canvas.getContext("2d", { alpha: false });
const artwork = new Image();

canvas.setAttribute("role", "img");
canvas.setAttribute("aria-label", "A bouquet of golden lilies and unopened buds against a sunset sky, rendered as pixel art");
host.appendChild(canvas);

function render() {
  if (!artwork.complete || !artwork.naturalWidth) return;
  // Level 1 preserves the authored pixel grid; larger levels group pixels.
  const grouping = Number(pixelInput.value);
  canvas.width = Math.max(1, Math.floor(artwork.naturalWidth / grouping));
  canvas.height = Math.max(1, Math.floor(artwork.naturalHeight / grouping));
  context.imageSmoothingEnabled = false;
  context.drawImage(artwork, 0, 0, canvas.width, canvas.height);
}

pixelInput.addEventListener("input", () => {
  pixelValue.textContent = String(pixelInput.value).padStart(2, "0");
  render();
});
artwork.addEventListener("load", render);
artwork.addEventListener("error", () => {
  host.textContent = "The artwork could not be loaded.";
});
artwork.src = "./assets/nocturne-pixel.png";
