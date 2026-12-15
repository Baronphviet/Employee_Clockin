# ADR-002: Dùng YuNet + SFace (OpenCV Zoo) thay vì face_recognition/dlib
- **Bối cảnh:** `face_recognition` (ageitgey) phổ biến nhưng cần biên dịch dlib (CMake + Visual C++ trên Windows), sinh viên thường cài thất bại. DeepFace kéo theo TensorFlow nặng.
- **Quyết định:** dùng `cv2.FaceDetectorYN` + `cv2.FaceRecognizerSF` có sẵn trong `opencv-python`; model ONNX từ opencv_zoo.
- **Hệ quả:** `pip install opencv-python` là đủ; ~25 ms/ảnh trên CPU. Ngưỡng tham khảo 0,363 (1–1), dự án dùng 0,40 (1–N).
