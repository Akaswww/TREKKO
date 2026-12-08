export type GPSObservation = {
  trekker_id: string;
  latitude: number;
  longitude: number;
  altitude_m: null;
  speed_mps: null;
  timestamp: number;
  synthetic: false;
  source: 'esp32-gps';
};

let buffer = '';

const listeners = new Set<
  (row: GPSObservation) => void
>();

export function subscribeGPS(
  listener: (row: GPSObservation) => void
) {
  listeners.add(listener);
  return () => { listeners.delete(listener); };
}

export function resetGPSBuffer() {
  buffer = '';
}

export function receiveGPSChunk(
  chunk: string,
  finalChunk: boolean
) {
  if (chunk.startsWith('ID=')) {
    buffer = '';
  }

  buffer += chunk;

  if (buffer.length > 256) {
    buffer = '';
    return;
  }

  if (!finalChunk) return;

  const message = buffer.trim();
  buffer = '';

  const match = message.match(
    /^ID=(\d+) LAT=(-?\d+\.\d{6}) LON=(-?\d+\.\d{6})$/
  );

  if (!match) return;

  const id = Number(match[1]);
  const latitude = Number(match[2]);
  const longitude = Number(match[3]);

  if (
    !Number.isInteger(id) ||
    id < 1 || id > 65534 ||
    !Number.isFinite(latitude) ||
    !Number.isFinite(longitude) ||
    Math.abs(latitude) > 90 ||
    Math.abs(longitude) > 180
  ) return;

  const row: GPSObservation = {
    trekker_id: 'TRK-' + String(id).padStart(3, '0'),
    latitude,
    longitude,
    altitude_m: null,
    speed_mps: null,
    timestamp: Date.now() / 1000,
    synthetic: false,
    source: 'esp32-gps'
  };

  listeners.forEach(listener => listener(row));
}
