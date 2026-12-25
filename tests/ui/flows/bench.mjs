// Looks at the panels on the interface bench, without the 3D world. Needs the dev server.
export default async ({ p, shot, tap, text, wait, sleep, base }) => {
  const B = base.replace('index.html', 'dev/ui.html'), paste = (t) => p.evaluate((t) => { const a = document.querySelector('textarea'); a.value = t; a.dispatchEvent(new Event('paste')); }, t), close = () => p.evaluate(() => document.querySelectorAll('.k-back').forEach((x) => x.remove()));
  await p.goto(B); await wait(() => document.querySelectorAll('.k-list .k-row').length > 2); await sleep(1500); await shot('ui-home'); await tap('I have a ticket'); await shot('ui-ticket0');
  await paste('0123456789'); await sleep(400); console.log('PNR only:', await text('.k-form .k-note'), '| box now:', await p.evaluate(() => document.querySelector('textarea').value));
  await paste('PNR:0123456789,TRN:22102,DOJ:25-12-26,3A,MDU-LTT,DP:16:00,TEST NAME,B3 33,Fare:1845.0,SC:17.7+PG'); await sleep(500); console.log('read:', await text('.k-form .k-note'), '|', await text('.k-pick')); await shot('ui-ticket1');
  await tap('Take me to my seat'); await wait(() => window.__ready === true); await sleep(1500); await shot('ui-ride'); await tap('More'); await shot('ui-more'); await tap('My seat'); await sleep(1200); await shot('ui-seat-b3'); console.log('side line:', await text('.k-pick'));
  await tap('S5', '.k-coach'); await sleep(300); await shot('ui-seat-s5'); await close(); await tap('More'); await tap('Wake me'); await sleep(300); await shot('ui-wake'); await tap('Set the alarm'); await sleep(400); await shot('ui-wake-set'); await tap('Dark screen'); await sleep(500); await shot('ui-dark'); await p.evaluate(() => document.querySelector('.k-dark')?.click()); await sleep(300); await shot('ui-ride-alarm');
};
