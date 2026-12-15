import 'dart:convert';
import 'dart:typed_data';

import 'package:http/http.dart' as http;

class ApiException implements Exception {
  final int status;
  final String message;
  ApiException(this.status, this.message);
  @override
  String toString() => message;
}

/// Gọi REST API của server FaceAttend (cùng API với Web, Desktop, ESP32).
/// v2: đăng nhập bằng mật khẩu, mọi request gửi kèm `Authorization: Bearer <token>`.
class ApiClient {
  final String base;
  final http.Client _http;
  final Duration timeout;
  String token;

  ApiClient(this.base, {http.Client? client, this.timeout = const Duration(seconds: 10), this.token = ''})
      : _http = client ?? http.Client();

  Uri _u(String path, [Map<String, String>? q]) => Uri.parse('$base/api$path').replace(queryParameters: q);

  Map<String, String> _headers([bool json = false]) => {
        if (token.isNotEmpty) 'Authorization': 'Bearer $token',
        if (json) 'Content-Type': 'application/json',
      };

  dynamic _decode(http.Response r) {
    final body = utf8.decode(r.bodyBytes);
    final data = body.isEmpty ? null : jsonDecode(body);
    if (r.statusCode >= 400) {
      final msg = (data is Map && data['detail'] != null) ? data['detail'].toString() : 'Lỗi ${r.statusCode}';
      throw ApiException(r.statusCode, msg);
    }
    return data;
  }

  Future<dynamic> _send(Future<http.Response> Function() call) async {
    try {
      return _decode(await call().timeout(timeout));
    } on ApiException {
      rethrow;
    } catch (e) {
      throw ApiException(0, 'Không kết nối được server $base');
    }
  }

  Future<dynamic> _get(String path, [Map<String, String>? q]) =>
      _send(() => _http.get(_u(path, q), headers: _headers()));

  Future<dynamic> _post(String path, [Object? body]) =>
      _send(() => _http.post(_u(path), headers: _headers(true), body: jsonEncode(body ?? {})));

  Future<dynamic> _put(String path, Object body) =>
      _send(() => _http.put(_u(path), headers: _headers(true), body: jsonEncode(body)));

  Future<Map<String, dynamic>> health() async => (await _get('/health')) as Map<String, dynamic>;

  // ---------- đăng nhập ----------
  /// Đăng nhập, lưu token vào client và trả về thông tin user (role, must_change...).
  Future<Map<String, dynamic>> login(String username, String password) async {
    final r = (await _post('/auth/login', {'username': username, 'password': password})) as Map<String, dynamic>;
    token = r['token'] as String;
    return r['user'] as Map<String, dynamic>;
  }

  Future<void> changePassword(String oldPw, String newPw) async =>
      _post('/auth/change-password', {'old_password': oldPw, 'new_password': newPw});

  /// {user, employee, leave_balance, shift_today, on_leave_today}
  Future<Map<String, dynamic>> me() async => (await _get('/me')) as Map<String, dynamic>;

  // ---------- của tôi ----------
  Future<List<Map<String, dynamic>>> myAttendance(String dayFrom) async {
    final list = await _get('/me/attendance', {'day_from': dayFrom, 'limit': '500'});
    return (list as List).cast<Map<String, dynamic>>();
  }

  Future<Map<String, dynamic>?> myMonthly(String month) async =>
      (await _get('/me/monthly', {'month': month})) as Map<String, dynamic>?;

  Future<List<Map<String, dynamic>>> mySchedule({int days = 14}) async =>
      ((await _get('/me/schedule', {'days': '$days'})) as List).cast<Map<String, dynamic>>();

  /// {balance: {...}, items: [...]}
  Future<Map<String, dynamic>> myLeaves() async => (await _get('/me/leaves')) as Map<String, dynamic>;

  Future<Map<String, dynamic>> createLeave(String type, String dayFrom, String dayTo, String reason) async =>
      (await _post('/me/leaves', {'type': type, 'day_from': dayFrom, 'day_to': dayTo, 'reason': reason}))
          as Map<String, dynamic>;

  Future<void> cancelLeave(int id) async => _post('/me/leaves/$id/cancel');

  Future<Map<String, dynamic>?> payslip(String month) async =>
      (await _get('/me/payslip', {'month': month})) as Map<String, dynamic>?;

  Future<void> setPin(int employeeId, String pin) async => _put('/employees/$employeeId/pin', {'pin': pin});

  Future<Map<String, dynamic>> recognize(Uint8List jpeg, {String deviceId = 'android-app'}) async {
    final req = http.MultipartRequest('POST', _u('/recognize', {'device_id': deviceId}))
      ..headers.addAll(_headers())
      ..files.add(http.MultipartFile.fromBytes('image', jpeg, filename: 'face.jpg'));
    try {
      final streamed = await _http.send(req).timeout(timeout);
      return _decode(await http.Response.fromStream(streamed)) as Map<String, dynamic>;
    } on ApiException {
      rethrow;
    } catch (e) {
      throw ApiException(0, 'Không kết nối được server $base');
    }
  }
}
