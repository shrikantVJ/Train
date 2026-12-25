// A crossing in the 3D world: is the train of the list there at its minute? node tools/ui.mjs tests/ui/flows/meet.mjs
export default async ({ p, shot, tap, text, wait, sleep, base }) => {
  await p.goto(`${base}?train=22102&t=2026-12-26T09:00&cam=chase&q=low`, { waitUntil: 'domcontentloaded' }); await wait(() => window.__ready === true, 170000); await sleep(9000); await tap('More'); await tap('Trains you will meet'); await wait(() => document.querySelector('.k-back .k-row em'), 60000); console.log((await text('.k-back .k-list')).split('\n').slice(0, 24).join(' | ')); await shot('m-list');
  // 12025 is due at 10:48:09 at km 1153. Hold the clock three seconds later, when the engines have just passed each other.
  await p.evaluate(() => { document.querySelectorAll('.k-back').forEach((x) => x.remove()); window.__hold = Date.parse('2026-12-26T10:48:12+05:30'); __khidki.setTime(window.__hold); }); await sleep(3000); console.log('line:', await text('.k-meet'));
  for (const [cam, n] of [['chase', 'chase'], ['orbit', 'orbit']]) { await p.evaluate((c) => { __khidki.engine.setCamera(c); clearInterval(window.__iv); window.__iv = setInterval(() => __khidki.setTime(window.__hold), 700); }, cam); await sleep(26000); await shot(`m-${n}`); }
};
