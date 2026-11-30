// Sunrise and sunset for the Auto mode (PLAN §4.1). The helper add-on will
// compute these offline from a location; this is the same sunrise equation.

// The placeholder location: the Royal Observatory, Greenwich, a public
// reference point. The skin takes the real one from the weather settings.
export const PLACE = { name: 'Greenwich', lat: 51.4769, lon: -0.0005, timeZone: 'Europe/London' };

// The sun's centre this far below the horizon counts as rising or setting:
// refraction plus the disc's radius, as almanacs use.
const HORIZON = -0.833; // degrees
const OBLIQUITY = 23.4397; // degrees, Earth's axial tilt
const J2000 = 2451545; // Julian day of 2000-01-01 12:00 UTC
const UNIX_EPOCH_JD = 2440587.5;
const DAY_MS = 86_400_000;

const rad = Math.PI / 180;
const toJulian = (ms) => ms / DAY_MS + UNIX_EPOCH_JD;
const fromJulian = (jd) => (jd - UNIX_EPOCH_JD) * DAY_MS;

/**
 * Sunrise and sunset around `date` at `place`, as Dates. Inside a polar day or
 * night both are null and `polar` says which.
 */
export function sunTimes(date, { lat, lon } = PLACE) {
  // The day number of the place's local solar date (east is positive), then
  // the approximate solar noon on it.
  const n = Math.round(toJulian(date.getTime()) - J2000 + lon / 360);
  const jStar = n - lon / 360;
  const m = (357.5291 + 0.98560028 * jStar) % 360;
  const c = 1.9148 * Math.sin(m * rad) + 0.02 * Math.sin(2 * m * rad) + 0.0003 * Math.sin(3 * m * rad);
  const lambda = (m + c + 180 + 102.9372) % 360;
  const transit = J2000 + jStar + 0.0053 * Math.sin(m * rad) - 0.0069 * Math.sin(2 * lambda * rad);
  const sinDec = Math.sin(lambda * rad) * Math.sin(OBLIQUITY * rad);
  const cosDec = Math.cos(Math.asin(sinDec));
  const cosH = (Math.sin(HORIZON * rad) - Math.sin(lat * rad) * sinDec) / (Math.cos(lat * rad) * cosDec);
  if (cosH > 1) return { rise: null, set: null, polar: 'night' };
  if (cosH < -1) return { rise: null, set: null, polar: 'day' };
  const h = Math.acos(cosH) / rad / 360;
  return { rise: new Date(fromJulian(transit - h)), set: new Date(fromJulian(transit + h)), polar: null };
}

/** Auto's mode at `now`: light between sunrise and sunset, dark otherwise. */
export function autoMode(now = new Date(), place = PLACE) {
  const sun = sunTimes(now, place);
  const light = sun.polar ? sun.polar === 'day' : now >= sun.rise && now < sun.set;
  return { mode: light ? 'light' : 'dark', ...sun };
}
