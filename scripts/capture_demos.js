#!/usr/bin/env node
/**
 * Captures high-resolution screenshots of all FrogNet-Pi screens & menus
 * from the running demo_server.py for user review.
 */
const path = require('path');
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright-core');

const OUT_DIR = process.env.OUT_DIR || path.join(__dirname, '..', 'docs', 'screenshots');
const BASE_URL = process.env.BASE_URL || 'http://127.0.0.1:8765';
const CHROMIUM_BIN = process.env.CHROMIUM_BIN || undefined;

(async () => {
  const browser = await chromium.launch({
    executablePath: CHROMIUM_BIN,
    headless: true,
  });

  const context = await browser.newContext({
    viewport: { width: 1440, height: 920 },
    deviceScaleFactor: 2,
  });

  const page = await context.newPage();

  // 1. Populated Frog & Toad Collage (24H window)
  console.log('1. Capturing Populated Frog & Toad Collage...');
  await page.goto(`${BASE_URL}/`, { waitUntil: 'networkidle' });
  await page.waitForTimeout(1800);
  await page.screenshot({ path: path.join(OUT_DIR, 'demo-1-frog-collage.png') });

  // 2. Empty Lily Pad State (click 1H window where 0 detections occurred)
  console.log('2. Capturing Empty Lily Pad View...');
  await page.click('#winPick button[data-h="1"]');
  await page.waitForTimeout(1200);
  await page.screenshot({ path: path.join(OUT_DIR, 'demo-2-empty-lilypad.png') });

  // Restore 24H window for subsequent views
  await page.click('#winPick button[data-h="24"]');
  await page.waitForTimeout(1200);

  // 3. Open Top-Right Menu Drawer (showing Live Audio + Admin Overlays + Classic Console links)
  console.log('3. Capturing Open Menu Drawer...');
  await page.click('#menuBtn');
  await page.waitForTimeout(900);
  await page.screenshot({ path: path.join(OUT_DIR, 'demo-3-menu-drawer.png') });

  // Close menu drawer
  await page.click('#menuBtn');
  await page.waitForTimeout(600);

  // 4. Stats View (Detection Timeline + Today's Chorus Rhythm + Top Species)
  console.log('4. Capturing Stats View...');
  await page.click('#slider button[data-i="1"]');
  await page.waitForTimeout(1400);
  await page.screenshot({ path: path.join(OUT_DIR, 'demo-4-stats-view.png') });

  // 5. Amphibian Atlas (Postage Stamp Collection by Amphibian Family)
  console.log('5. Capturing Amphibian Atlas...');
  await page.click('#slider button[data-i="2"]');
  await page.waitForTimeout(2200);
  await page.screenshot({ path: path.join(OUT_DIR, 'demo-5-amphibian-atlas.png') });

  // 6. Species Postcard Modal (Green Treefrog with resting/leaping pose toggle & iNaturalist link)
  console.log('6. Capturing Species Postcard Modal...');
  await page.evaluate(() => {
    location.hash = '#sci=Dryophytes%20cinereus';
  });
  await page.waitForTimeout(1600);
  await page.screenshot({ path: path.join(OUT_DIR, 'demo-6-species-postcard.png') });

  // Close postcard first before opening Settings overlay
  console.log('7. Capturing Native Settings Screen...');
  await page.keyboard.press('Escape');
  await page.waitForTimeout(500);
  await page.evaluate(() => {
    location.hash = '#admin=settings';
  });
  await page.waitForTimeout(1200);
  await page.screenshot({ path: path.join(OUT_DIR, 'demo-7-settings-menu.png') });

  // 8. Classic BirdNET-Pi Frog Detection & Management Console (/index.php)
  console.log('8. Capturing Classic BirdNET-Pi Frog Detection Console...');
  await page.goto(`${BASE_URL}/index.php`, { waitUntil: 'networkidle' });
  await page.waitForTimeout(1000);
  await page.screenshot({ path: path.join(OUT_DIR, 'demo-8-classic-console.png') });

  await browser.close();
  console.log('All 8 demo screenshots captured!');
})();
