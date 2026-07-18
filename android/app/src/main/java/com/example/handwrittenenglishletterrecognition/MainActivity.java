package com.example.handwrittenenglishletterrecognition;

import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.Matrix;
import android.os.Bundle;
import android.util.Base64;
import android.widget.Button;
import android.widget.EditText;
import android.widget.TextView;
import android.widget.Toast;
import androidx.appcompat.app.AppCompatActivity;
import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.net.Socket;
import org.json.JSONObject;

public class MainActivity extends AppCompatActivity {

    private DrawingView drawingView;
    private TextView tvResult;
    private EditText etIpAddress; // 新增：IP输入框

    // 用于存储和读取 IP 的配置常量
    private static final String PREFS_NAME = "ServerConfig";
    private static final String KEY_IP = "last_ip";
    private static final int SERVER_PORT = 8888;

    private String currentServerIp; // 动态存储当前的 IP

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        // 1. 绑定界面组件
        drawingView = findViewById(R.id.drawingView);
        tvResult = findViewById(R.id.tv_result);
        etIpAddress = findViewById(R.id.et_ip_address); // 对应新布局中的 ID
        Button btnClear = findViewById(R.id.btn_clear);
        Button btnPredict = findViewById(R.id.btn_predict);
        Button btnSaveIp = findViewById(R.id.btn_save_ip); // 对应新布局中的连接/保存按钮

        // 2. 初始化 IP 地址（优先从本地存储读取）
        SharedPreferences prefs = getSharedPreferences(PREFS_NAME, MODE_PRIVATE);
        currentServerIp = prefs.getString(KEY_IP, "10.190.47.203"); // 默认值
        etIpAddress.setText(currentServerIp);

        // 3. 连接设置按钮逻辑：保存输入的 IP 地址
        btnSaveIp.setOnClickListener(v -> {
            String inputIp = etIpAddress.getText().toString().trim();
            if (!inputIp.isEmpty()) {
                currentServerIp = inputIp;
                // 持久化保存到手机
                prefs.edit().putString(KEY_IP, inputIp).apply();
                Toast.makeText(this, "连接设置已更新: " + inputIp, Toast.LENGTH_SHORT).show();
            } else {
                Toast.makeText(this, "请输入有效的 IP 地址", Toast.LENGTH_SHORT).show();
            }
        });

        // 4. 清除按钮逻辑
        btnClear.setOnClickListener(v -> {
            drawingView.clear();
            tvResult.setText("识别结果: ");
        });

        // 5. 识别按钮逻辑
        btnPredict.setOnClickListener(v -> {
            Bitmap bitmap = drawingView.getResizedBitmap();
            if (bitmap == null) {
                Toast.makeText(this, "请先在黑色区域书写", Toast.LENGTH_SHORT).show();
                return;
            }
            // 预处理：镜像+旋转
            Bitmap processed = preprocessBitmap(bitmap);
            // 使用当前动态的 IP 发送数据
            sendImageToServer(processed, currentServerIp);
        });
    }

    private Bitmap preprocessBitmap(Bitmap source) {
        Matrix matrix = new Matrix();
        matrix.postScale(1, -1); // 对应 Image.FLIP_TOP_BOTTOM
        matrix.postRotate(90);    // 对应 rotate(-90) 的逆向补偿
        return Bitmap.createBitmap(source, 0, 0, source.getWidth(), source.getHeight(), matrix, true);
    }

    private void sendImageToServer(Bitmap bitmap, String ip) {
        ByteArrayOutputStream baos = new ByteArrayOutputStream();
        bitmap.compress(Bitmap.CompressFormat.PNG, 100, baos);
        String base64Image = Base64.encodeToString(baos.toByteArray(), Base64.NO_WRAP);

        // 安卓网络操作必须在子线程
        new Thread(() -> {
            try (Socket socket = new Socket(ip, SERVER_PORT); // 使用传入的动态 IP
                 DataOutputStream out = new DataOutputStream(socket.getOutputStream());
                 DataInputStream in = new DataInputStream(socket.getInputStream())) {

                // 设置连接超时时间（防止卡死）
                socket.setSoTimeout(5000);

                // 1. 构造协议 JSON
                JSONObject json = new JSONObject();
                json.put("action", "predict");
                json.put("image_data", base64Image);
                byte[] requestBytes = json.toString().getBytes("UTF-8");

                // 2. 发送长度头和数据
                out.writeInt(requestBytes.length);
                out.write(requestBytes);
                out.flush();

                // 3. 读取返回
                int responseLen = in.readInt();
                byte[] responseBytes = new byte[responseLen];
                in.readFully(responseBytes);

                // 4. 解析结果
                String responseStr = new String(responseBytes, "UTF-8");
                JSONObject responseJson = new JSONObject(responseStr);
                String result = responseJson.getString("predicted_class");

                // 更新 UI
                runOnUiThread(() -> tvResult.setText("识别结果: " + result));

            } catch (Exception e) {
                e.printStackTrace();
                runOnUiThread(() -> {
                    Toast.makeText(this, "连接 " + ip + " 失败: " + e.getMessage(), Toast.LENGTH_LONG).show();
                });
            }
        }).start();
    }
}