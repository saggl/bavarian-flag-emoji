import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import java.io.FileOutputStream;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.List;

public class Flags {
    public static void main(String[] args) throws Exception {
        List<String> samples = Files.readAllLines(Paths.get("/data/local/tmp/samples.txt"));
        Bitmap bitmap = Bitmap.createBitmap(160 * samples.size(), 160, Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(bitmap);
        canvas.drawColor(Color.WHITE);
        Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        paint.setTextSize(80);
        paint.setTextAlign(Paint.Align.CENTER);
        for (int i = 0; i < samples.size(); i++) {
            String sample = samples.get(i);
            canvas.drawText(sample, i * 160 + 80, 110, paint);
            System.out.println(i + " width=" + paint.measureText(sample) + " hasGlyph=" + paint.hasGlyph(sample));
        }
        try (FileOutputStream stream = new FileOutputStream("/data/local/tmp/android.png")) {
            if (!bitmap.compress(Bitmap.CompressFormat.PNG, 100, stream)) throw new IllegalStateException();
        }
    }
}
