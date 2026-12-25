/** Pairs of neighbouring stops with no path in the open rail data; the line between them is drawn straight. Found by re-routing every two-point hop of tools/data/build.py. */
export const GAPS = new Set('SWQ-WRD DHCA-DSNB DWM-WRD DSNB-HRSR DSNB-GEDE DHH-VTG JRLE-LGL DJ-DJRZ KRX-SIY LGL-MGLE MEG-MXN MEG-NCH DKU-KNHN MCF-RIM AVP-KDRI KRX-SPY AVP-MCF MAE-NRL APU-DLCR SNKX-SPY DTR-SNKX BZGT-PKGM P-TBD AMDI-RTK BOV-SB04 BOV-KDRI AMDI-DKU MBB-NLSF AVP-CATD KPKD-KRDH CATD-SIY BOV-P RTG-TDH'.split(' '));
export const isGap = (a: string, b: string) => GAPS.has(a < b ? `${a}-${b}` : `${b}-${a}`);
