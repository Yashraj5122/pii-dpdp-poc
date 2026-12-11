const { chromium } = require('playwright-core');
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox'] });
  try {
    const page = await browser.newPage({ viewport: { width: 1100, height: 800 } });
    await page.goto('http://127.0.0.1:3187/');
    if (await page.title() !== 'Synthetic access | POC') throw new Error('Unexpected site');
    await page.getByLabel('Username').fill('hr-demo');
    await page.getByLabel('Password').fill(process.env.DEMO_PASSWORD);
    await page.getByRole('button', { name: 'Sign in' }).click();
    await page.getByText('People in your scope').waitFor();
    await page.getByRole('button', { name: /Synthetic Record 1/ }).click();
    await page.getByText('MASKED RECORD').waitFor();
    await page.getByLabel('Reason for reveal').fill('Synthetic browser test');
    await page.getByRole('button', { name: /Reveal contact details/ }).click();
    await page.getByText(/Reveal recorded/).waitFor();
    await page.getByRole('button', { name: 'Hide details' }).click();
    await page.getByText(/Reveal recorded/).waitFor({state:'hidden'});
    await page.getByRole('button', { name: 'Sign out' }).click();
    await page.getByRole('button', { name: 'Sign in' }).waitFor();
    console.log('Browser login, scoped list, detail, reveal, hide and logout passed.');
  } finally { await browser.close(); }
})().catch(() => { console.error('Browser flow failed.'); process.exitCode = 1; });
