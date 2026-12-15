import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../api.dart';
import '../logic.dart';
import 'home_screen.dart';

class SetupScreen extends StatefulWidget {
  final String? initialServer;
  final String? initialCode;
  const SetupScreen({super.key, this.initialServer, this.initialCode});

  @override
  State<SetupScreen> createState() => _SetupScreenState();
}

class _SetupScreenState extends State<SetupScreen> {
  late final TextEditingController _server =
      TextEditingController(text: widget.initialServer ?? 'http://192.168.1.10:8000');
  late final TextEditingController _code = TextEditingController(text: widget.initialCode ?? '');
  final TextEditingController _pw = TextEditingController();
  String? _error;
  bool _busy = false;

  Future<void> _login() async {
    final server = normalizeServer(_server.text);
    final code = normalizeCode(_code.text);
    if (server == null) {
      setState(() => _error = 'Địa chỉ server không hợp lệ');
      return;
    }
    if (code.isEmpty || _pw.text.isEmpty) {
      setState(() => _error = 'Hãy nhập mã nhân viên và mật khẩu');
      return;
    }
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final api = ApiClient(server);
      final user = await api.login(code, _pw.text);
      final me = await api.me();
      if (me['employee'] == null) {
        setState(() => _error = 'Tài khoản quản trị không dùng app nhân viên – hãy dùng trang Web');
        return;
      }
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('server', server);
      await prefs.setString('code', code);
      await prefs.setString('token', api.token);
      if (!mounted) return;
      Navigator.of(context).pushReplacement(MaterialPageRoute(
          builder: (_) => HomeScreen(api: api, me: me, mustChangePassword: user['must_change'] == 1)));
    } on ApiException catch (e) {
      setState(() => _error = e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('FaceAttend · Đăng nhập'),
        backgroundColor: Theme.of(context).colorScheme.primary,
        foregroundColor: Colors.white,
      ),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          const Icon(Icons.face_retouching_natural, size: 72, color: Color(0xFF0F6E56)),
          const SizedBox(height: 12),
          const Text('Chấm công bằng khuôn mặt',
              textAlign: TextAlign.center, style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
          const SizedBox(height: 24),
          TextField(
            controller: _server,
            keyboardType: TextInputType.url,
            decoration: const InputDecoration(
              labelText: 'Địa chỉ server',
              helperText: 'IP máy chạy run_server.bat, cùng WiFi. Ví dụ 192.168.1.10',
              border: OutlineInputBorder(),
            ),
          ),
          const SizedBox(height: 16),
          TextField(
            controller: _code,
            textCapitalization: TextCapitalization.characters,
            decoration: const InputDecoration(labelText: 'Mã nhân viên (ví dụ NV001)', border: OutlineInputBorder()),
          ),
          const SizedBox(height: 16),
          TextField(
            controller: _pw,
            obscureText: true,
            decoration: const InputDecoration(
                labelText: 'Mật khẩu', helperText: 'Mặc định 123456 – đổi ngay sau lần đầu', border: OutlineInputBorder()),
            onSubmitted: (_) => _login(),
          ),
          if (_error != null) ...[
            const SizedBox(height: 12),
            Text(_error!, style: const TextStyle(color: Color(0xFFB3261E))),
          ],
          const SizedBox(height: 20),
          FilledButton(
            onPressed: _busy ? null : _login,
            style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(52)),
            child: _busy ? const CircularProgressIndicator(color: Colors.white) : const Text('Đăng nhập'),
          ),
        ],
      ),
    );
  }
}
