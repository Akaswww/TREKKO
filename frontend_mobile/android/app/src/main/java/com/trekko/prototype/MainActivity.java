
package com.trekko.prototype;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    @Override
    public void onCreate(Bundle savedInstanceState) {

        registerPlugin(TrekkoAIPlugin.class);
        registerPlugin(TrekkoPredictionPlugin.class);
        registerPlugin(TrekkoEmbeddingPlugin.class);
        registerPlugin(TrekkoModelPlugin.class);

        super.onCreate(savedInstanceState);
    }
}
