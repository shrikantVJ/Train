/** One copy of the whole timetable for the interface: search on the map, crossings on a ride. */
import { Network } from '../data/network';
import { getBytes } from '../data/pack';
let net: Promise<Network> | null = null;
export const timetable = (): Promise<Network> => (net ??= getBytes('data/india.bin.gz').then((b) => new Network(b)).catch((e) => { net = null; throw e; }));
