
export interface ExpeditionContext {
  demo: boolean;
  location: any;
  members: any[];
  route: any;
  history: { role: string; text: string }[];
}

function valid(n: unknown): n is number {
  return typeof n === 'number' && Number.isFinite(n);
}

function age(timestamp: number) {
  if (!valid(timestamp)) return Infinity;
  const seconds = timestamp > 1e12
    ? timestamp / 1000
    : timestamp;

  const difference = Date.now() / 1000 - seconds;
  return difference >= 0 ? difference : Infinity;
}

function distance(a: any, b: any) {
  const rad = Math.PI / 180;

  const dLat = (b.latitude - a.latitude) * rad;
  const dLon = (b.longitude - a.longitude) * rad;

  const h =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(a.latitude * rad) *
    Math.cos(b.latitude * rad) *
    Math.sin(dLon / 2) ** 2;

  return 6371000 * 2 *
    Math.asin(Math.sqrt(Math.min(1, h)));
}

export function buildContext(ctx: ExpeditionContext) {
  const loc = ctx.location;

  const hasLocation =
    loc &&
    valid(loc.latitude) &&
    valid(loc.longitude) &&
    Math.abs(loc.latitude) <= 90 &&
    Math.abs(loc.longitude) <= 180;

  const fresh = hasLocation && age(loc.timestamp) < 90;

  const altitude = fresh && valid(loc.altitude_m)
    ? loc.altitude_m
    : null;

  const nearby = fresh
    ? ctx.members.filter(m =>
        m !== loc &&
        valid(m.latitude) &&
        valid(m.longitude) &&
        Math.abs(m.latitude) <= 90 &&
        Math.abs(m.longitude) <= 180 &&
        age(m.timestamp) < 90
      ).map(m => distance(loc, m))
    : [];

  return {
    mode: ctx.demo ? 'SIMULATED' : 'REAL',
    locationAvailable: Boolean(hasLocation),
    locationFresh: Boolean(fresh),
    latitude: hasLocation ? loc.latitude : null,
    longitude: hasLocation ? loc.longitude : null,
    altitude,
    speed: fresh && valid(loc.speed_mps)
      ? loc.speed_mps : null,
    battery: fresh && valid(loc.battery_percent)
      ? loc.battery_percent : null,
    nearbyMembers: nearby.filter(d => d <= 100).length,
    nearestMemberDistance: nearby.length
      ? Math.round(Math.min(...nearby))
      : null,
    routeAvailable: Boolean(ctx.route),
    timestamp: new Date().toISOString()
  };
}
