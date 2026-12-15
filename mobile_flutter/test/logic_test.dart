import 'package:faceattend_app/logic.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  group('định dạng', () {
    test('nhãn trạng thái + tông màu', () {
      expect(statusLabel('LATE'), 'Đi muộn');
      expect(statusLabel('XYZ'), 'XYZ');
      expect(statusTone('ON_TIME'), 'ok');
      expect(statusTone('EARLY_LEAVE'), 'warn');
      expect(kindLabel('IN'), 'Vào');
    });
    test('ngày giờ', () {
      expect(formatTime('2026-12-14T08:05:33'), '08:05');
      expect(formatTime(null), '');
      expect(formatDateVi('2026-12-14'), '14/12/2026');
      expect(isoDate(DateTime(2026, 1, 5)), '2026-01-05');
    });
    test('normalizeCode', () {
      expect(normalizeCode('  nv001 '), 'NV001');
      expect(normalizeCode(null), '');
    });
  });

  group('normalizeServer', () {
    test('thêm http và cổng 8000', () {
      expect(normalizeServer('192.168.1.10'), 'http://192.168.1.10:8000');
      expect(normalizeServer('http://192.168.1.10:9000/'), 'http://192.168.1.10:9000');
      expect(normalizeServer('https://abc.trycloudflare.com'), 'https://abc.trycloudflare.com');
    });
    test('rỗng thì null', () {
      expect(normalizeServer('  '), isNull);
    });
  });

  group('todayView', () {
    test('chưa chấm công', () {
      expect(todayView([], '2026-12-14').detail, 'Chưa chấm công');
    });
    test('giờ vào sớm nhất, giờ ra muộn nhất', () {
      final recs = [
        {'day': '2026-12-14', 'kind': 'IN', 'ts': '2026-12-14T08:15:00', 'status': 'LATE', 'minutes_off': 15},
        {'day': '2026-12-14', 'kind': 'OUT', 'ts': '2026-12-14T12:00:00', 'status': 'EARLY_LEAVE', 'minutes_off': 300},
        {'day': '2026-12-14', 'kind': 'OUT', 'ts': '2026-12-14T17:10:00', 'status': 'NORMAL_OUT', 'minutes_off': 0},
        {'day': '2026-12-13', 'kind': 'IN', 'ts': '2026-12-13T07:00:00', 'status': 'ON_TIME', 'minutes_off': 0},
      ];
      final v = todayView(recs, '2026-12-14');
      expect(v.big, '08:15');
      expect(v.detail, 'Ra lúc 17:10');
      expect(v.badge, 'Đi muộn 15 phút');
      expect(v.tone, 'warn');
    });
  });

  test('groupByDay + workHours', () {
    final g = groupByDay([
      {'day': '2026-12-14', 'kind': 'OUT', 'ts': '2026-12-14T17:05:00', 'status': 'NORMAL_OUT', 'minutes_off': 0},
      {'day': '2026-12-14', 'kind': 'IN', 'ts': '2026-12-14T08:20:00', 'status': 'LATE', 'minutes_off': 20},
      {'day': '2026-12-13', 'kind': 'IN', 'ts': '2026-12-13T07:50:00', 'status': 'ON_TIME', 'minutes_off': 0},
    ]);
    expect(g.length, 2);
    expect(g.first.day, '2026-12-14');
    expect(g.first.minutesLate, 20);
    expect(workHours(g.first.inTs, g.first.outTs), 8.8);
    expect(g[1].outTs, isNull);
    expect(workHours(null, 'x'), 0);
  });

  group('recognitionMessage', () {
    test('lỗi / không mặt / không nhận ra', () {
      expect(recognitionMessage(null, 1).tone, 'err');
      expect(recognitionMessage({'reason': 'no_face'}, 1).tone, 'warn');
      expect(recognitionMessage({'recognized': false, 'score': 0.2}, 1).text, contains('0.20'));
    });
    test('chống chấm hộ', () {
      final m = recognitionMessage({
        'recognized': true,
        'employee': {'id': 2, 'name': 'Bình'},
        'attendance': {'kind': 'IN', 'ts': '2026-12-14T08:00:00', 'status': 'ON_TIME'}
      }, 1);
      expect(m.tone, 'warn');
      expect(m.done, isFalse);
      expect(m.text, contains('không phải bạn'));
    });
    test('thành công và trùng', () {
      final ok = recognitionMessage({
        'recognized': true,
        'employee': {'id': 1, 'name': 'An'},
        'attendance': {'kind': 'IN', 'ts': '2026-12-14T07:59:00', 'status': 'ON_TIME'}
      }, 1);
      expect(ok.text, 'Vào 07:59 · Đúng giờ');
      expect(ok.done, isTrue);
      final dup = recognitionMessage({
        'recognized': true,
        'employee': {'id': 1, 'name': 'An'},
        'attendance': {'duplicate': true, 'ts': '2026-12-14T07:59:00'}
      }, 1);
      expect(dup.tone, 'info');
    });
  });

  group('v2 quản lý nhân viên', () {
    test('formatMoney', () {
      expect(formatMoney(12500000), '12.500.000 ₫');
      expect(formatMoney(0), '0 ₫');
      expect(formatMoney(-20000), '-20.000 ₫');
      expect(formatMoney(999), '999 ₫');
      expect(formatMoney(null), '0 ₫');
    });
    test('weekdaysBetween + validateLeave', () {
      expect(weekdaysBetween('2026-12-14', '2026-12-20'), 5);
      expect(weekdaysBetween('2026-12-19', '2026-12-20'), 0);
      expect(validateLeave('SICK', '2026-12-14', '2026-12-15', '2026-12-14'), isNull);
      expect(validateLeave('X', '2026-12-14', '2026-12-15', '2026-12-14'), 'Chọn loại nghỉ');
      expect(validateLeave('ANNUAL', '2026-12-16', '2026-12-15', '2026-12-14'), contains('sau ngày'));
      expect(validateLeave('ANNUAL', '2026-12-19', '2026-12-20', '2026-12-14'), contains('cuối tuần'));
      expect(validateLeave('ANNUAL', '2026-12-01', '2026-12-02', '2026-12-10'), contains('xin trước'));
    });
    test('PIN + nhãn', () {
      expect(validatePin('1234'), isNull);
      expect(validatePin('12'), isNotNull);
      expect(leaveTypeLabel('ANNUAL'), 'Phép năm');
      expect(leaveStatusTone('REJECTED'), 'err');
      expect(roleLabel('MANAGER'), 'Trưởng phòng');
    });
    test('payslipRows', () {
      final rows = payslipRows({
        'standard_days': 23, 'days_present': 20, 'paid_leave': 1, 'unpaid_leave': 0, 'absent': 2,
        'base_salary': 23000000, 'allowance': 500000, 'late_minutes': 15, 'late_penalty': 15000,
        'net_salary': 21485000,
      });
      expect(rows.length, 9);
      expect(rows.last, ('Thực lĩnh', '21.485.000 ₫'));
      expect(rows[7].$2, '-15.000 ₫');
      expect(payslipRows(null), isEmpty);
    });
    test('scheduleLine', () {
      expect(scheduleLine({'day': '2026-12-14', 'shift': 'Ca sáng 06:00–14:00', 'leave': null, 'weekend': false}),
          ('T2 14/12', 'Ca sáng 06:00–14:00', 'ok'));
      expect(scheduleLine({'day': '2026-12-15', 'shift': 'x', 'leave': 'SICK', 'weekend': false}).$2, 'Nghỉ: Ốm');
      expect(scheduleLine({'day': '2026-12-20', 'shift': 'x', 'leave': null, 'weekend': true}).$1, 'CN 20/12');
    });
  });
}
