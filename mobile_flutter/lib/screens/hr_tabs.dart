import 'package:flutter/material.dart';

import '../api.dart';
import '../logic.dart';
import 'home_screen.dart' show toneColor;

const _muted = Color(0xFF6B736E);

void _snack(BuildContext context, String msg) =>
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(msg)));

/// ---------------------------------------------------------------- Nghỉ phép
class LeaveTab extends StatefulWidget {
  final ApiClient api;
  const LeaveTab({super.key, required this.api});

  @override
  State<LeaveTab> createState() => _LeaveTabState();
}

class _LeaveTabState extends State<LeaveTab> {
  Map<String, dynamic>? _data;
  String _type = 'ANNUAL';
  DateTime? _from, _to;
  final _reason = TextEditingController();
  String? _error;
  bool _busy = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final d = await widget.api.myLeaves();
      setState(() => _data = d);
    } on ApiException catch (e) {
      setState(() => _error = e.message);
    }
  }

  Future<void> _pick(bool isFrom) async {
    final now = DateTime.now();
    final d = await showDatePicker(
      context: context,
      initialDate: (isFrom ? _from : _to) ?? _from ?? now,
      firstDate: now.subtract(const Duration(days: 60)),
      lastDate: now.add(const Duration(days: 365)),
    );
    if (d == null) return;
    setState(() {
      if (isFrom) {
        _from = d;
      } else {
        _to = d;
      }
    });
  }

  Future<void> _submit() async {
    final from = _from == null ? null : isoDate(_from!), to = _to == null ? null : isoDate(_to!);
    final err = validateLeave(_type, from, to, isoDate(DateTime.now()));
    if (err != null) {
      setState(() => _error = err);
      return;
    }
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await widget.api.createLeave(_type, from!, to!, _reason.text.trim());
      _reason.clear();
      setState(() {
        _from = null;
        _to = null;
      });
      if (mounted) _snack(context, 'Đã gửi đơn, chờ trưởng phòng duyệt');
      await _load();
    } on ApiException catch (e) {
      setState(() => _error = e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final bal = (_data?['balance'] ?? {}) as Map;
    final items = ((_data?['items'] ?? []) as List).cast<Map<String, dynamic>>();
    final days = weekdaysBetween(_from == null ? null : isoDate(_from!), _to == null ? null : isoDate(_to!));
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(padding: const EdgeInsets.all(14), children: [
        Card(
          child: ListTile(
            title: const Text('Phép năm còn lại', style: TextStyle(color: _muted)),
            subtitle: Text('${bal['remaining'] ?? '–'} ngày',
                style: const TextStyle(fontSize: 28, fontWeight: FontWeight.bold, color: Color(0xFF0F6E56))),
            trailing: Text('Được ${bal['quota'] ?? '–'}\nĐã dùng ${bal['used'] ?? 0} · Chờ ${bal['pending'] ?? 0}',
                textAlign: TextAlign.right, style: const TextStyle(color: _muted)),
          ),
        ),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              const Text('Xin nghỉ', style: TextStyle(fontWeight: FontWeight.bold)),
              const SizedBox(height: 8),
              DropdownButtonFormField<String>(
                value: _type,
                decoration: const InputDecoration(labelText: 'Loại', border: OutlineInputBorder()),
                items: [for (final e in leaveTypeVi.entries) DropdownMenuItem(value: e.key, child: Text(e.value))],
                onChanged: (v) => setState(() => _type = v ?? 'ANNUAL'),
              ),
              const SizedBox(height: 8),
              Row(children: [
                Expanded(
                    child: OutlinedButton(
                        onPressed: () => _pick(true),
                        child: Text(_from == null ? 'Từ ngày' : formatDateVi(isoDate(_from!))))),
                const SizedBox(width: 8),
                Expanded(
                    child: OutlinedButton(
                        onPressed: () => _pick(false),
                        child: Text(_to == null ? 'Đến ngày' : formatDateVi(isoDate(_to!))))),
              ]),
              const SizedBox(height: 8),
              TextField(controller: _reason, decoration: const InputDecoration(labelText: 'Lý do', border: OutlineInputBorder())),
              if (days > 0) Padding(padding: const EdgeInsets.only(top: 6), child: Text('$days ngày làm việc', style: const TextStyle(color: _muted))),
              if (_error != null)
                Padding(padding: const EdgeInsets.only(top: 6), child: Text(_error!, style: const TextStyle(color: Color(0xFFB3261E)))),
              const SizedBox(height: 10),
              FilledButton(onPressed: _busy ? null : _submit, child: const Text('Gửi đơn')),
            ]),
          ),
        ),
        const Padding(padding: EdgeInsets.fromLTRB(4, 10, 4, 6), child: Text('Đơn của tôi', style: TextStyle(fontWeight: FontWeight.bold))),
        if (items.isEmpty) const Padding(padding: EdgeInsets.all(8), child: Text('Chưa có đơn')),
        for (final l in items)
          Card(
            child: ListTile(
              title: Text('${leaveTypeLabel(l['type'] as String?)} · ${l['days']} ngày'),
              subtitle: Text('${formatDateVi(l['day_from'] as String?)} → ${formatDateVi(l['day_to'] as String?)}'
                  '${(l['note'] ?? '').toString().isNotEmpty ? ' · ${l['note']}' : ''}'),
              trailing: l['status'] == 'PENDING'
                  ? TextButton(
                      onPressed: () async {
                        await widget.api.cancelLeave(l['id'] as int);
                        _load();
                      },
                      child: const Text('Huỷ'))
                  : Text(leaveStatusLabel(l['status'] as String?),
                      style: TextStyle(color: toneColor(leaveStatusTone(l['status'] as String?)), fontWeight: FontWeight.w600)),
            ),
          ),
      ]),
    );
  }
}

/// ---------------------------------------------------------------- Phiếu lương
class PayTab extends StatefulWidget {
  final ApiClient api;
  const PayTab({super.key, required this.api});

  @override
  State<PayTab> createState() => _PayTabState();
}

class _PayTabState extends State<PayTab> {
  DateTime _month = DateTime(DateTime.now().year, DateTime.now().month);
  List<(String, String)> _rows = const [];
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  String get _m => isoDate(_month).substring(0, 7);

  Future<void> _load() async {
    try {
      final p = await widget.api.payslip(_m);
      setState(() {
        _rows = payslipRows(p);
        _error = null;
      });
    } on ApiException catch (e) {
      setState(() => _error = e.message);
    }
  }

  void _shift(int delta) {
    setState(() => _month = DateTime(_month.year, _month.month + delta));
    _load();
  }

  @override
  Widget build(BuildContext context) {
    return ListView(padding: const EdgeInsets.all(14), children: [
      Card(
        child: Row(children: [
          IconButton(onPressed: () => _shift(-1), icon: const Icon(Icons.chevron_left)),
          Expanded(
              child: Text('Phiếu lương tháng ${_month.month}/${_month.year}',
                  textAlign: TextAlign.center, style: const TextStyle(fontWeight: FontWeight.bold))),
          IconButton(onPressed: () => _shift(1), icon: const Icon(Icons.chevron_right)),
        ]),
      ),
      if (_error != null) Text(_error!, style: const TextStyle(color: Color(0xFFB3261E))),
      Card(
        child: Column(children: [
          for (var i = 0; i < _rows.length; i++)
            ListTile(
              dense: i < _rows.length - 1,
              title: Text(_rows[i].$1,
                  style: i == _rows.length - 1 ? const TextStyle(fontWeight: FontWeight.bold, color: Color(0xFF0F6E56)) : null),
              trailing: Text(_rows[i].$2,
                  style: TextStyle(
                      fontWeight: i == _rows.length - 1 ? FontWeight.bold : FontWeight.normal,
                      fontSize: i == _rows.length - 1 ? 18 : 14,
                      color: i == _rows.length - 1 ? const Color(0xFF0F6E56) : null)),
            ),
        ]),
      ),
      const Padding(
        padding: EdgeInsets.all(8),
        child: Text('Thực lĩnh = lương cơ bản ÷ ngày công chuẩn × (ngày có mặt + phép có lương) + phụ cấp − phạt đi muộn.',
            style: TextStyle(color: _muted, fontSize: 12)),
      ),
    ]);
  }
}

/// ---------------------------------------------------------------- Lịch ca + bảo mật
class ScheduleTab extends StatefulWidget {
  final ApiClient api;
  final int employeeId;
  const ScheduleTab({super.key, required this.api, required this.employeeId});

  @override
  State<ScheduleTab> createState() => _ScheduleTabState();
}

class _ScheduleTabState extends State<ScheduleTab> {
  List<Map<String, dynamic>> _days = [];
  final _old = TextEditingController(), _new = TextEditingController(), _pin = TextEditingController();

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final d = await widget.api.mySchedule();
      if (mounted) setState(() => _days = d);
    } on ApiException {
      // giữ danh sách trống, người dùng kéo xuống để thử lại ở tab khác
    }
  }

  Future<void> _changePw() async {
    try {
      await widget.api.changePassword(_old.text, _new.text);
      _old.clear();
      _new.clear();
      if (mounted) _snack(context, 'Đã đổi mật khẩu');
    } on ApiException catch (e) {
      if (mounted) _snack(context, e.message);
    }
  }

  Future<void> _setPin() async {
    final err = validatePin(_pin.text);
    if (err != null) {
      _snack(context, err);
      return;
    }
    try {
      await widget.api.setPin(widget.employeeId, _pin.text);
      _pin.clear();
      if (mounted) _snack(context, 'Đã đặt PIN mở cửa');
    } on ApiException catch (e) {
      if (mounted) _snack(context, e.message);
    }
  }

  @override
  Widget build(BuildContext context) {
    return ListView(padding: const EdgeInsets.all(14), children: [
      const Padding(padding: EdgeInsets.fromLTRB(4, 0, 4, 6), child: Text('14 ngày tới', style: TextStyle(fontWeight: FontWeight.bold))),
      Card(
        child: Column(children: [
          for (final d in _days)
            () {
              final (label, what, tone) = scheduleLine(d);
              return ListTile(
                dense: true,
                title: Text(label, style: const TextStyle(fontWeight: FontWeight.w600)),
                trailing: Text(what, style: TextStyle(color: toneColor(tone), fontWeight: FontWeight.w600)),
              );
            }(),
        ]),
      ),
      const SizedBox(height: 10),
      Card(
        child: Padding(
          padding: const EdgeInsets.all(14),
          child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            const Text('Bảo mật', style: TextStyle(fontWeight: FontWeight.bold)),
            const SizedBox(height: 8),
            TextField(controller: _old, obscureText: true, decoration: const InputDecoration(labelText: 'Mật khẩu hiện tại', border: OutlineInputBorder())),
            const SizedBox(height: 8),
            TextField(controller: _new, obscureText: true, decoration: const InputDecoration(labelText: 'Mật khẩu mới (≥ 6 ký tự)', border: OutlineInputBorder())),
            const SizedBox(height: 8),
            OutlinedButton(onPressed: _changePw, child: const Text('Đổi mật khẩu')),
            const Divider(height: 28),
            TextField(
                controller: _pin,
                keyboardType: TextInputType.number,
                obscureText: true,
                decoration: const InputDecoration(labelText: 'PIN mở cửa (4–8 số)', border: OutlineInputBorder())),
            const SizedBox(height: 8),
            OutlinedButton(onPressed: _setPin, child: const Text('Đặt PIN cửa')),
          ]),
        ),
      ),
    ]);
  }
}
