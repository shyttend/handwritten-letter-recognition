package com.example.handwrittenenglishletterrecognition;
import android.content.Context;
import android.graphics.*;
import android.util.AttributeSet;
import android.view.MotionEvent;
import android.view.View;

public class DrawingView extends View {
    private Path path = new Path();
    private Paint paint = new Paint();
    private Canvas drawCanvas;
    private Bitmap canvasBitmap;

    public DrawingView(Context context, AttributeSet attrs) {
        super(context, attrs);
        paint.setColor(Color.WHITE); // 白色笔迹
        paint.setAntiAlias(true);
        paint.setStrokeWidth(50f); // 笔触粗一点好识别
        paint.setStyle(Paint.Style.STROKE);
        paint.setStrokeJoin(Paint.Join.ROUND);
        paint.setStrokeCap(Paint.Cap.ROUND);
    }

    @Override
    protected void onSizeChanged(int w, int h, int oldw, int oldh) {
        super.onSizeChanged(w, h, oldw, oldh);
        canvasBitmap = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888);
        drawCanvas = new Canvas(canvasBitmap);
    }

    @Override
    protected void onDraw(Canvas canvas) {
        canvas.drawBitmap(canvasBitmap, 0, 0, null);
        canvas.drawPath(path, paint);
    }

    @Override
    public boolean onTouchEvent(MotionEvent event) {
        float x = event.getX();
        float y = event.getY();
        switch (event.getAction()) {
            case MotionEvent.ACTION_DOWN: path.moveTo(x, y); break;
            case MotionEvent.ACTION_MOVE: path.lineTo(x, y); break;
            case MotionEvent.ACTION_UP:
                drawCanvas.drawPath(path, paint);
                path.reset();
                break;
        }
        invalidate();
        return true;
    }

    public void clear() {
        canvasBitmap.eraseColor(Color.BLACK);
        invalidate();
    }

    // 获取缩放后的 28x28 位图，供预测使用
    public Bitmap getResizedBitmap() {
        return Bitmap.createScaledBitmap(canvasBitmap, 400, 400, true);
    }
}