package org.example.flagtest;

import android.app.Activity;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.os.Bundle;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;

public class Flags extends Activity {
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        try (InputStream input = getAssets().open("samples.txt");
             OutputStream output = openFileOutput("android.png", MODE_PRIVATE)) {
            String[] samples = new String(input.readAllBytes(), StandardCharsets.UTF_8).split("\n");
            Bitmap bitmap = Bitmap.createBitmap(160 * samples.length, 160, Bitmap.Config.ARGB_8888);
            Canvas canvas = new Canvas(bitmap);
            canvas.drawColor(Color.WHITE);
            Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
            paint.setTextSize(80);
            paint.setTextAlign(Paint.Align.CENTER);
            for (int i = 0; i < samples.length; i++) {
                canvas.drawText(samples[i], i * 160 + 80, 110, paint);
            }
            if (!bitmap.compress(Bitmap.CompressFormat.PNG, 100, output)) throw new IOException("PNG");
        } catch (IOException e) {
            throw new IllegalStateException(e);
        }
        finish();
    }
}
