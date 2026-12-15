import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'api.dart';
import 'screens/home_screen.dart';
import 'screens/setup_screen.dart';

const brand = Color(0xFF0F6E56);

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const FaceAttendApp());
}

class FaceAttendApp extends StatelessWidget {
  const FaceAttendApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'FaceAttend',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: brand, primary: brand),
        scaffoldBackgroundColor: const Color(0xFFF4F5F1),
        useMaterial3: true,
      ),
      home: const StartGate(),
    );
  }
}

/// Màn khởi động: đã lưu server + token còn hạn thì vào thẳng Trang chủ, chưa thì vào Đăng nhập.
class StartGate extends StatefulWidget {
  const StartGate({super.key});

  @override
  State<StartGate> createState() => _StartGateState();
}

class _StartGateState extends State<StartGate> {
  @override
  void initState() {
    super.initState();
    _go();
  }

  Future<void> _go() async {
    final prefs = await SharedPreferences.getInstance();
    final server = prefs.getString('server');
    final code = prefs.getString('code');
    final token = prefs.getString('token');
    if (!mounted) return;
    if (server != null && token != null) {
      try {
        final api = ApiClient(server, token: token);
        final me = await api.me();
        if (!mounted) return;
        if (me['employee'] != null) {
          Navigator.of(context).pushReplacement(
              MaterialPageRoute(builder: (_) => HomeScreen(api: api, me: me)));
          return;
        }
      } catch (_) {
        // token hết hạn (12 giờ), server đổi IP hoặc tắt -> đăng nhập lại
      }
    }
    if (!mounted) return;
    Navigator.of(context).pushReplacement(
        MaterialPageRoute(builder: (_) => SetupScreen(initialServer: server, initialCode: code)));
  }

  @override
  Widget build(BuildContext context) =>
      const Scaffold(body: Center(child: CircularProgressIndicator()));
}
