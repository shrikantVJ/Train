/** Every sentence about how sure we are lives here, so the app says one thing in one way. */
import type { PositionSource } from '../core/contracts';
export { routeQuality as qualityOf } from '../data';
export const GENERATED = 'Scenery and stations here are generated, not surveyed.';
export const SOURCE: Record<PositionSource, { short: string; why: string }> = {
  timetable: { short: 'Estimated', why: 'Worked out from the timetable. The real train may be early or late, and nothing here reads its true position.' },
  gps: { short: 'Your GPS', why: 'Matched to the track from this phone’s own GPS in the last 30 minutes. It stays on this phone.' },
  user: { short: 'Set by you', why: 'Based on the station you told us you passed in the last 30 minutes. After that it goes back to an estimate.' },
  reported: { short: 'Reported', why: 'Based on a status report from another source in the last 30 minutes.' },
};
export const timetableNote = (no: string) => (no === '22102' ? 'Estimated from train times published in December 2026. It may be early or late.' : 'Estimated from an open timetable of about 2016. Times may have changed, so check before you travel.');
