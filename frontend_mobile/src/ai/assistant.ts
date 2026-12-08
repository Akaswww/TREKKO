import {journeyAdvisor} from './recommendations/journeyAdvisor';
import {resolveFollowup} from './memory/conversation';

import { askOffline as generateAnswer } from './nativeAI';

import {
  buildContext,
  ExpeditionContext
} from './context/expedition';

import {
  getRecommendations
} from './recommendations/advisor';

export async function askOffline(
  question: string,
  ctx: ExpeditionContext
): Promise<string> {

  const data = buildContext(ctx);
  const q = question.toLowerCase();
  if (/sunset|sunrise|daylight|remaining distance|how long|arrival|\beta\b/i.test(question)) return journeyAdvisor(ctx);

  const prefix = ctx.demo
    ? 'Based on simulated expedition data:\n\n'
    : '';

  if (/where am i|my location/.test(q)) {
    if (!data.locationAvailable) {
      return 'No GPS observation is available.';
    }

    return prefix +
      `Latitude: ${data.latitude}\n` +
      `Longitude: ${data.longitude}\n` +
      `Location: ${
        data.locationFresh ? 'Recent' : 'Outdated'
      }`;
  }

  if (/my altitude|current altitude|how high am i/.test(q)) {
    return data.altitude !== null
      ? prefix + `Your altitude is ${data.altitude} metres.`
      : 'No recent altitude observation is available.';
  }

  if (/what should i do now|guide me now|next step/.test(q)) {
    return prefix + getRecommendations(ctx);
  }

  if (/group status|nearest member|falling behind/.test(q)) {
    if (data.nearestMemberDistance === null) {
      return 'No recent group location information is available.';
    }

    return prefix +
      `Nearest observed member: ` +
      `${data.nearestMemberDistance} metres away.\n` +
      `Members within 100 metres: ${data.nearbyMembers}.\n\n` +
      'GPS proximity does not confirm radio connectivity.';
  }

  if (/my battery|battery status/.test(q)) {
    return data.battery !== null
      ? prefix + `Device battery: ${data.battery}%.`
      : 'Recent battery information is unavailable.';
  }

  return generateAnswer(resolveFollowup(question, ctx.history), ctx.location);
}
