import 'dart:convert';
import 'dart:typed_data';

import 'package:faceattend_app/api.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

http.Response jsonRes(Object? body, [int status = 200]) => http.Response.bytes(
    utf8.encode(jsonEncode(body)), status,
    headers: {'content-type': 'application/json; charset=utf-8'});

void main() {
  test('login lưu token và các request sau gửi Bearer', () async {
    final seen = <http.Request>[];
    final api = ApiClient('http://s:8000', client: MockClient((req) async {
      seen.add(req);
      if (req.url.path == '/api/auth/login') {
        final d = jsonDecode(req.body) as Map;
        expect(d, {'username': 'NV001', 'password': '123456'});
        return jsonRes({'token': 'tok', 'user': {'id': 2, 'role': 'EMPLOYEE', 'must_change': 1}});
      }
      return jsonRes({'user': {'id': 2}, 'employee': {'id': 1, 'name': 'Nguyễn Văn An'}});
    }));
    final u = await api.login('NV001', '123456');
    expect(u['role'], 'EMPLOYEE');
    expect(api.token, 'tok');
    final me = await api.me();
    expect(me['employee']['name'], 'Nguyễn Văn An');
    expect(seen.last.headers['Authorization'], 'Bearer tok');
    expect(seen.first.headers.containsKey('Authorization'), isFalse);
  });

  test('sai mật khẩu -> ApiException 401 có thông điệp server', () async {
    final api = ApiClient('http://s:8000',
        client: MockClient((_) async => jsonRes({'detail': 'Sai tên đăng nhập hoặc mật khẩu'}, 401)));
    expect(() => api.login('NV001', 'x'),
        throwsA(isA<ApiException>().having((e) => e.status, 'status', 401)
            .having((e) => e.message, 'message', 'Sai tên đăng nhập hoặc mật khẩu')));
  });

  test('mất kết nối thành status 0', () async {
    final api = ApiClient('http://s:8000', client: MockClient((_) async => throw Exception('down')));
    expect(() => api.health(), throwsA(isA<ApiException>().having((e) => e.status, 'status', 0)));
  });

  test('myAttendance và myMonthly (null khi chưa có)', () async {
    late Uri seen;
    final api = ApiClient('http://s:8000', token: 't', client: MockClient((req) async {
      seen = req.url;
      if (req.url.path.endsWith('/monthly')) return jsonRes(null);
      return jsonRes([
        {'day': '2026-12-14', 'kind': 'IN'}
      ]);
    }));
    final r = await api.myAttendance('2026-12-01');
    expect(seen.path, '/api/me/attendance');
    expect(seen.queryParameters, {'day_from': '2026-12-01', 'limit': '500'});
    expect(r.length, 1);
    expect(await api.myMonthly('2026-12'), isNull);
  });

  test('createLeave gửi JSON, cancelLeave gọi đúng đường dẫn', () async {
    final seen = <http.Request>[];
    final api = ApiClient('http://s:8000', token: 't', client: MockClient((req) async {
      seen.add(req);
      return jsonRes({'id': 5, 'status': 'PENDING', 'days': 2});
    }));
    final lv = await api.createLeave('ANNUAL', '2026-12-14', '2026-12-15', 'Về quê');
    expect(lv['days'], 2);
    expect(jsonDecode(seen.first.body)['type'], 'ANNUAL');
    expect(seen.first.headers['Content-Type'], startsWith('application/json'));
    await api.cancelLeave(5);
    expect(seen.last.url.path, '/api/me/leaves/5/cancel');
    expect(seen.last.method, 'POST');
  });

  test('setPin dùng PUT', () async {
    late http.Request r;
    final api = ApiClient('http://s:8000', token: 't', client: MockClient((req) async {
      r = req;
      return jsonRes({'ok': true});
    }));
    await api.setPin(3, '2468');
    expect(r.method, 'PUT');
    expect(r.url.path, '/api/employees/3/pin');
    expect(jsonDecode(r.body), {'pin': '2468'});
  });

  test('recognize gửi multipart có ảnh và token', () async {
    String? ctype, auth;
    List<int> body = [];
    final api = ApiClient('http://s:8000', token: 'abc', client: MockClient((req) async {
      ctype = req.headers['content-type'];
      auth = req.headers['Authorization'];
      body = req.bodyBytes;
      expect(req.url.queryParameters['device_id'], 'android-app');
      return jsonRes({'recognized': true});
    }));
    final r = await api.recognize(Uint8List.fromList([0xff, 0xd8, 1, 2]));
    expect(r['recognized'], isTrue);
    expect(ctype, startsWith('multipart/form-data'));
    expect(auth, 'Bearer abc');
    expect(latin1.decode(body), contains('name="image"'));
  });
}
