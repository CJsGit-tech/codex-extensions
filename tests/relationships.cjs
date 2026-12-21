// Exercise the built report offline with the same browser runtime as print.cjs.
const {chromium} = require('playwright');
const {pathToFileURL} = require('node:url');
const assert = require('node:assert/strict');

(async () => {
  const browser = await chromium.launch(process.env.DR_CHROME
    ? {executablePath: process.env.DR_CHROME} : {channel: 'chrome'});
  try {
    const page = await browser.newPage({offline: true});
    const errors = [];
    page.on('pageerror', err => errors.push(err.message));
    await page.goto(pathToFileURL(process.argv[2]).href + '#relations');
    const graph = page.locator('#relations');
    const select = graph.locator('select');
    const count = () => graph.locator('li:visible').count();
    assert.equal(await count(), 6);
    for (const width of [320, 1100]) {
      await page.setViewportSize({width, height: 800});
      assert.ok(await graph.evaluate(el => el.scrollWidth <= el.clientWidth + 1));
      await select.selectOption({label: '星河'});
      assert.equal(await count(), 2);
      await select.selectOption({label: '甲公司'});
      assert.equal(await count(), 5);
      await select.selectOption({label: '乙公司'});
      assert.equal(await count(), 1);
      await graph.locator('a[href="#s2"]').click();
      await page.locator('#sources:visible').waitFor();
      await page.goBack();
      await select.waitFor();
      await select.selectOption('');
      assert.equal(await count(), 6);
    }
    assert.deepEqual(errors, []);
    console.log('PASS offline relationship selection and citation navigation at 320 and 1100px');
  } finally {
    await browser.close();
  }
})().catch(err => {console.error(err); process.exitCode = 1});
