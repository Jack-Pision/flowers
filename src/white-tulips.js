(() => {
  const width = 368, height = 552;
  const canvas = document.querySelector('#tulip-art');
  const still = document.querySelector('#still-art');
  const context = canvas.getContext('2d', { alpha: false });
  if (!context) return;

  // Each bloom pivots at the point where it meets its stem.
  const anchors = [
    [172, 135], [88, 190], [254, 190], [185, 247],
    [68, 288], [294, 288], [145, 338],
  ];
  const assetPaths = [
    './assets/white-tulips.png',
    './assets/white-tulips-background.png',
    './assets/white-tulips-foliage.png',
    ...anchors.map((_, i) => `./assets/white-tulips-flower-${i}.png`),
    './assets/white-tulips-foreground.png',
  ];

  function loadImage(src) {
    return new Promise((resolve, reject) => {
      const image = new Image();
      image.onload = () => resolve(image);
      image.onerror = reject;
      image.src = src;
    });
  }

  Promise.all(assetPaths.map(loadImage)).then(images => {
    const [original, background, foliage] = images;
    const blooms = images.slice(3, 3 + anchors.length);
    const foreground = images[images.length - 1];
    const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
    let frameId = null;
    let elapsed = 0;
    let lastFrame = null;

    context.imageSmoothingEnabled = false;
    canvas.hidden = false;
    still.hidden = true;

    // A shared wind field keeps each blossom aligned with its stem. The
    // foliage is fixed at the bottom and bends a little more towards the top.
    function windAt(y, time) {
      const heightAboveBase = Math.max(0, (height - y) / height);
      const breeze = 1.35 * Math.sin(time * .42 - y * .006)
        + .4 * Math.sin(time * .70 - y * .01);
      return breeze * heightAboveBase * heightAboveBase;
    }

    function drawStill() {
      context.drawImage(original, 0, 0);
    }

    function drawMoving(time) {
      context.drawImage(background, 0, 0);
      // Short horizontal bands bend the painted stems without blurring pixels.
      for (let y = 0; y < height; y += 4) {
        const bandHeight = Math.min(4, height - y);
        const shift = Math.round(windAt(y + bandHeight / 2, time));
        context.drawImage(foliage, 0, y, width, bandHeight, shift, y, width, bandHeight);
      }
      blooms.forEach((bloom, i) => {
        const [x, y] = anchors[i];
        const drift = Math.round(windAt(y, time));
        const angle = .014 * Math.sin(time * .42 - y * .006 - .18)
          + .004 * Math.sin(time * .72 + i * .8);
        context.save();
        context.translate(x + drift, y);
        context.rotate(angle);
        context.drawImage(bloom, -x, -y);
        context.restore();
      });
      context.drawImage(foreground, 0, 0);
    }

    function frame(now) {
      frameId = null;
      if (lastFrame !== null) elapsed += Math.min((now - lastFrame) / 1000, .05);
      lastFrame = now;
      drawMoving(elapsed);
      frameId = requestAnimationFrame(frame);
    }

    function updatePlayback() {
      if (frameId !== null) cancelAnimationFrame(frameId);
      frameId = null;
      lastFrame = null;
      if (motion.matches || document.hidden) {
        drawStill();
        return;
      }
      frameId = requestAnimationFrame(frame);
    }

    if (motion.addEventListener) motion.addEventListener('change', updatePlayback);
    else motion.addListener(updatePlayback);
    document.addEventListener('visibilitychange', updatePlayback);
    updatePlayback();
  }).catch(() => {
    // Keep the original still image visible if an animation layer cannot load.
  });
})();
