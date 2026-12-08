
package com.trekko.prototype;

import android.app.ActivityManager;
import android.content.Context;
import android.os.Build;
import android.os.StatFs;

import com.getcapacitor.*;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.io.File;
import java.util.Arrays;

@CapacitorPlugin(name = "TrekkoModel")
public class TrekkoModelPlugin extends Plugin {

    @PluginMethod
    public void deviceInfo(PluginCall call) {

        ActivityManager manager =
            (ActivityManager) getContext()
                .getSystemService(Context.ACTIVITY_SERVICE);

        ActivityManager.MemoryInfo memory =
            new ActivityManager.MemoryInfo();

        manager.getMemoryInfo(memory);

        StatFs storage = new StatFs(
            getContext().getFilesDir().getAbsolutePath()
        );

        boolean arm64 = Arrays.asList(
            Build.SUPPORTED_ABIS
        ).contains("arm64-v8a");

        double ramGB = memory.totalMem / 1e9;
        double availableGB = memory.availMem / 1e9;
        double storageGB = storage.getAvailableBytes() / 1e9;

        boolean supported =
            arm64 && Build.VERSION.SDK_INT >= 30;

        boolean recommended =
            supported && ramGB >= 7.0;

        File model = new File(
            getContext().getFilesDir(),
            "qwen.gguf"
        );

        JSObject result = new JSObject();

        result.put("supported", supported);
        result.put("recommended", recommended);
        result.put("ramGB", ramGB);
        result.put("availableMemoryGB", availableGB);
        result.put("availableStorageGB", storageGB);
        result.put("lowMemory", memory.lowMemory);

        result.put(
            "cpuThreads",
            Math.max(1, Math.min(
                4,
                Runtime.getRuntime().availableProcessors() - 1
            ))
        );

        result.put(
            "modelPresent",
            model.isFile() &&
            model.length() == 986048512L
        );

        result.put(
            "recommendedMode",
            recommended ? "STANDARD_AI" : "REFERENCE_GUIDES"
        );

        call.resolve(result);
    }
}
