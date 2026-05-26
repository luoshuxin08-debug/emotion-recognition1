@echo off
echo === 使用 curl 测试 POST 请求 ===
echo.
echo 测试音频文件: backend/uploads/test_simple.wav
echo.
curl -X POST http://127.0.0.1:5000/api/predict -F "audio=@backend/uploads/test_simple.wav" -F "model=cnn1d_librosa" --max-time 30
echo.
echo === 测试完成 ===
pause
