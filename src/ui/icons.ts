/** Line icons drawn for Khidki on a 24 grid. */
const P = {
  back: '<path d="M14.5 5.5 8 12l6.5 6.5"/>', close: '<path d="m6.5 6.5 11 11m0-11-11 11"/>', search: '<circle cx="10.8" cy="10.8" r="6"/><path d="m15.4 15.4 4.6 4.6"/>',
  view: '<rect x="4" y="4.5" width="16" height="15" rx="3"/><path d="M4 11h16M4 14.8h16"/>', bay: '<path d="M12 3.5v3M8 13.5a4 4 0 0 1 8 0z"/><path d="M12 6.5a7 7 0 0 0-7 7h14a7 7 0 0 0-7-7ZM10 17a2 2 0 0 0 4 0"/>',
  stations: '<path d="M4 8.5h16M6.5 8.5V18m11-9.5V18M3 18h18M9.5 8.5v3.5h5V8.5M4 8.5 6 5h12l2 3.5"/>', photo: '<path d="M4 8.2h3.6L9.2 6h5.6l1.6 2.2H20V18H4z"/><circle cx="12" cy="13" r="3.2"/>', more: '<path d="M5 7.5h14M5 12h14M5 16.5h9"/>',
  swap: '<path d="M8 5v13m0 0-3-3m3 3 3-3M16 19V6m0 0-3 3m3-3 3 3"/>', star: '<path d="m12 4.6 2.3 4.7 5.2.7-3.8 3.6.9 5.1-4.6-2.4-4.6 2.4.9-5.1L4.500 10l5.200-.7z"/>', near: '<circle cx="12" cy="12" r="5.5"/><path d="M12 3v3.500M12 17.500V21M3 12h3.500M17.500 12H21"/><circle cx="12" cy="12" r="1.200" fill="currentColor"/>',
  sound: '<path d="M4.500 10v4h3l4.500 3.500v-11L7.500 10z"/><path d="M15.500 9.500a3.600 3.600 0 0 1 0 5M18 7.200a7 7 0 0 1 0 9.600"/>', mute: '<path d="M4.500 10v4h3l4.500 3.500v-11L7.500 10z"/><path d="m16 10 4 4m0-4-4 4"/>', seat: '<path d="M7 4.500v9h8.500a2 2 0 0 1 2 2V19M7 13.500V19M7 16.500h10.500"/>',
  phone: '<rect x="7.500" y="3.500" width="9" height="17" rx="2"/><path d="M11 17.500h2"/>', info: '<circle cx="12" cy="12" r="8"/><path d="M12 11v5M12 8v.1"/>', tune: '<path d="M4 8h9m4 0h3M4 16h3m4 0h9"/><circle cx="15" cy="8" r="2"/><circle cx="9" cy="16" r="2"/>', next: '<path d="m9.500 5.500 6.500 6.500-6.500 6.500"/>',
} as const;
export type IconName = keyof typeof P;
export function icon(n: IconName, size = 22): SVGSVGElement { const t = document.createElement('template'); t.innerHTML = `<svg viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${P[n]}</svg>`; return t.content.firstChild as SVGSVGElement; }
