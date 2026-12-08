
import {
  buildContext,
  ExpeditionContext
} from '../context/expedition';

export function getRecommendations(
  ctx: ExpeditionContext
): string {
  const data = buildContext(ctx);
  const advice: string[] = [];

  if (!data.locationAvailable) {
    advice.push(
      'Obtain your GPS location before navigating.'
    );
  } else if (!data.locationFresh) {
    advice.push(
      'Your last GPS observation is outdated. ' +
      'Refresh your position before relying on it.'
    );
  }

  if (data.altitude !== null &&
      data.altitude >= 2500) {
    advice.push(
      'Pay attention to acclimatization and ' +
      'symptoms of altitude illness.'
    );
  }

  if (data.nearestMemberDistance !== null &&
      data.nearestMemberDistance > 200) {
    advice.push(
      'Your nearest recently observed group member ' +
      'is more than 200 metres away. ' +
      'Coordinate with your group.'
    );
  }

  if (data.battery !== null &&
      data.battery <= 20) {
    advice.push(
      'Device battery is low. Reduce unnecessary ' +
      'power consumption and prepare backup power.'
    );
  }

  if (!data.routeAvailable) {
    advice.push(
      'Import your planned trekking route ' +
      'before starting navigation.'
    );
  }

  advice.push(
    'Check weather, daylight, terrain and your ' +
    'physical condition before continuing.'
  );

  return advice.map(
    (item, i) => `${i + 1}. ${item}`
  ).join('\n\n');
}
