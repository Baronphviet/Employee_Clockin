import 'dart:async';

import 'package:camera/camera.dart';
import 'package:flutter/material.dart';

import '../api.dart';
import '../logic.dart';
import 'home_screen.dart' show toneColor;

/// Mở camera trước, cứ 1,5 giây chụp 1 ảnh gửi lên /api/recognize cho tới khi nhận diện xong.
class CheckInScreen extends StatefulWidget {
  final ApiClient api;
  final int employeeId;
  const CheckInScreen({super.key, required this.api, required this.employeeId});

  @override
  State<CheckInScreen> createState() => _CheckInScreenState();
}

class _CheckInScreenState extends State<CheckInScreen> {
  CameraController? _cam;
  Timer? _timer;
  bool _busy = false;
  bool _done = false;
  RecognitionMessage _msg = const RecognitionMessage('Đang mở camera…', 'info', false);

  @override
  void initState() {
    super.initState();
    _start();
  }

  Future<void> _start() async {
    try {
      final cams = await availableCameras();
      final front = cams.firstWhere((c) => c.lensDirection == CameraLensDirection.front,
          orElse: () => cams.first);
      final ctrl = CameraController(front, ResolutionPreset.medium, enableAudio: false);
      await ctrl.initialize();
      if (!mounted) {
        await ctrl.dispose();
        return;
      }
      setState(() {
        _cam = ctrl;
        _msg = const RecognitionMessage('Nhìn thẳng vào camera…', 'info', false);
      });
      _timer = Timer.periodic(const Duration(milliseconds: 1500), (_) => _tick());
    } catch (e) {
      setState(() => _msg = RecognitionMessage('Không mở được camera: $e', 'err', false));
    }
  }

  Future<void> _tick() async {
    final cam = _cam;
    if (_busy || _done || cam == null || !cam.value.isInitialized) return;
    _busy = true;
    try {
      final shot = await cam.takePicture();
      final bytes = await shot.readAsBytes();
      final res = await widget.api.recognize(bytes);
      final m = recognitionMessage(res, widget.employeeId);
      if (!mounted) return;
      setState(() => _msg = m);
      if (m.done) {
        _done = true;
        _timer?.cancel();
      }
    } on ApiException catch (e) {
      if (mounted) setState(() => _msg = RecognitionMessage(e.message, 'err', false));
    } catch (_) {
      // bỏ qua khung lỗi, thử lại ở lần sau
    } finally {
      _busy = false;
    }
  }

  @override
  void dispose() {
    _timer?.cancel();
    _cam?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final cam = _cam;
    return Scaffold(
      backgroundColor: Colors.black,
      appBar: AppBar(title: const Text('Chấm công'), backgroundColor: Colors.black, foregroundColor: Colors.white),
      body: Column(children: [
        Expanded(
          child: Center(
            child: cam == null
                ? const CircularProgressIndicator()
                : ClipRRect(borderRadius: BorderRadius.circular(16), child: CameraPreview(cam)),
          ),
        ),
        Container(
          width: double.infinity,
          margin: const EdgeInsets.all(16),
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(14)),
          child: Column(children: [
            Text(_msg.text,
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: toneColor(_msg.tone))),
            if (_done) ...[
              const SizedBox(height: 12),
              FilledButton(onPressed: () => Navigator.of(context).pop(), child: const Text('Xong')),
            ],
          ]),
        ),
      ]),
    );
  }
}
