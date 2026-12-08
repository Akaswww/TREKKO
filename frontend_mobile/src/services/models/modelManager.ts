
import {
  Capacitor,
  registerPlugin
} from '@capacitor/core';

export interface DeviceInfo {
  supported: boolean;
  recommended: boolean;
  ramGB: number;
  availableMemoryGB: number;
  availableStorageGB: number;
  lowMemory: boolean;
  cpuThreads: number;
  modelPresent: boolean;
  recommendedMode: string;
}

const plugin = registerPlugin<{
  deviceInfo(): Promise<DeviceInfo>;
}>('TrekkoModel');

export async function getDeviceInfo() {
  if (!Capacitor.isNativePlatform()) {
    return null;
  }

  return plugin.deviceInfo();
}
