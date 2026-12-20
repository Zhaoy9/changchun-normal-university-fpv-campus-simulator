const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const path = require('node:path');
const {pathToFileURL} = require('node:url');

(async () => {
 const browser = await chromium.launch({channel:'msedge',headless:true});
 try {
  const page = await browser.newPage({viewport:{width:1440,height:810},offline:true});
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  const gallery = path.resolve(__dirname,'../comparison/index.html');
  await page.goto(pathToFileURL(gallery).href);
  const images = await page.evaluate(async () => {
   const pictures = [...document.querySelectorAll('main img')];
   for (const picture of pictures) await picture.decode();
   return pictures.length;
  });
  assert.equal(images,8);
  await page.locator('main img').first().click();
  assert(await page.locator('dialog').isVisible());
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('dialog').isVisible(),false);
  await page.setViewportSize({width:393,height:852});
  assert(await page.evaluate(() => document.body.scrollWidth<=393));
  assert.deepEqual(errors,[]);
  console.log('8 before/after images, dialog and mobile layout passed.');
 } finally {
  await browser.close();
 }
})().catch(e=>{console.error(e);process.exitCode=1});

