/* Hàm thuần (không đụng DOM) dùng chung cho Web & App -> unit test được bằng Node. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.FAUtils = factory();
})(typeof self !== "undefined" ? self : this, function () {
  const STATUS_VI = {
    ON_TIME: "Đúng giờ",
    LATE: "Đi muộn",
    EARLY_LEAVE: "Về sớm",
    NORMAL_OUT: "Ra ca",
    LEAVE: "Nghỉ có phép",
    ABSENT: "Vắng không phép",
  };
  const KIND_VI = { IN: "Vào", OUT: "Ra" };

  function statusLabel(s) {
    return STATUS_VI[s] || s || "";
  }
  function kindLabel(k) {
    return KIND_VI[k] || k || "";
  }
  function statusClass(s) {
    return { ON_TIME: "ok", NORMAL_OUT: "ok", LATE: "warn", EARLY_LEAVE: "warn", LEAVE: "info", ABSENT: "err" }[s] || "muted";
  }
  function pad(n) {
    return String(n).padStart(2, "0");
  }
  function isoDate(d) {
    return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate());
  }
  function formatTime(iso) {
    if (!iso) return "";
    const t = iso.split("T")[1] || "";
    return t.slice(0, 5);
  }
  function formatDateVi(iso) {
    if (!iso) return "";
    const [y, m, d] = iso.slice(0, 10).split("-");
    return d + "/" + m + "/" + y;
  }
  function escapeHtml(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    })[c]);
  }
  function validateEmployee(e) {
    const errors = {};
    if (!e.code || !String(e.code).trim()) errors.code = "Bắt buộc nhập mã nhân viên";
    else if (!/^[A-Za-z0-9_-]{2,20}$/.test(String(e.code).trim())) errors.code = "Mã 2-20 ký tự, không dấu";
    if (!e.name || !String(e.name).trim()) errors.name = "Bắt buộc nhập họ tên";
    if (e.email && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(e.email)) errors.email = "Email không hợp lệ";
    if (e.phone && !/^[0-9+ ]{8,15}$/.test(e.phone)) errors.phone = "Số điện thoại không hợp lệ";
    if (e.base_salary !== undefined && e.base_salary !== "" && !(+e.base_salary >= 0)) errors.base_salary = "Lương không hợp lệ";
    if (e.rfid_uid && !normalizeUid(e.rfid_uid)) errors.rfid_uid = "UID dạng 01:02:03:04";
    return errors;
  }
  /* Gộp các lượt VÀO/RA thành 1 dòng / nhân viên / ngày (cho bảng công). */
  function groupByDay(records) {
    const map = {};
    for (const r of records) {
      const key = r.day + "|" + r.employee_id;
      const g = (map[key] = map[key] || {
        day: r.day, employee_id: r.employee_id, name: r.name, code: r.code,
        in: null, out: null, status: null, minutes_late: 0,
      });
      if (r.kind === "IN") {
        if (!g.in || r.ts < g.in) { g.in = r.ts; g.status = r.status; g.minutes_late = r.status === "LATE" ? r.minutes_off : 0; }
      } else if (!g.out || r.ts > g.out) {
        g.out = r.ts;
      }
    }
    return Object.values(map).sort((a, b) => (a.day < b.day ? 1 : a.day > b.day ? -1 : a.name.localeCompare(b.name)));
  }
  function workHours(inIso, outIso) {
    if (!inIso || !outIso) return 0;
    const ms = new Date(outIso) - new Date(inIso);
    return Math.max(0, Math.round((ms / 36e5) * 10) / 10);
  }
  function recognitionMessage(res) {
    if (!res) return { text: "Lỗi kết nối", tone: "err" };
    if (res.reason === "no_face") return { text: "Không thấy khuôn mặt, hãy đưa mặt vào giữa khung", tone: "warn" };
    if (res.reason === "spoof_suspected") return { text: "Từ chối: phát hiện nghi vấn giả mạo (ảnh in / màn hình)", tone: "err" };
    if (res.reason === "cooldown_spoof") return { text: `Tạm khoá ${res.retry_after || 5}s do nghi vấn giả mạo liên tiếp`, tone: "err" };
    if (res.reason === "liveness_failed") return { text: "Xác thực người thật chưa đạt — hãy làm đúng hướng dẫn quay đầu", tone: "err" };
    if (res.reason === "challenge_required") return { text: "Yêu cầu thực hiện xác thực người thật 2 bước", tone: "warn" };
    if (res.reason === "challenge_expired") return { text: "Hết thời gian thử thách xác thực — đang thử lại", tone: "warn" };
    if (res.not_you) return { text: "Khuôn mặt không khớp tài khoản đang đăng nhập", tone: "err" };
    if (!res.recognized) return { text: "Không nhận ra (điểm " + (res.score || 0).toFixed(2) + ")", tone: "err" };
    const a = res.attendance || {};
    if (a.reason === "in_cooldown_20m") {
      return {
        text: `${res.employee.name} – đã chấm vào ca (${a.shift || ""}), khóa chống trùng còn ${a.remaining_min || 20} phút`,
        tone: "info",
      };
    }
    if (a.reason === "too_early_out") {
      return {
        text: `${res.employee.name} – đang trong ca (${a.shift || ""}), chỉ chấm ra sau ${a.shift_end || "hết ca"}`,
        tone: "warn",
      };
    }
    if (a.reason === "already_checked_out") {
      return {
        text: `${res.employee.name} – đã chấm ra ca này rồi (chỉ tính 1 lần ra/ca)`,
        tone: "info",
      };
    }
    if (a.reason === "outside_shift_window") {
      return {
        text: `${res.employee.name} – từ chối: ngoài giờ ca làm (chỉ nhận trước ca 30 phút đến hết ca)`,
        tone: "err",
      };
    }
    if (a.duplicate) return { text: res.employee.name + " – đã chấm công lúc " + formatTime(a.ts), tone: "info" };
    if (!a.kind) return { text: res.employee.name + " – nhận diện hợp lệ (điểm " + (res.score || 0).toFixed(2) + ")", tone: "ok" };
    return {
      text: res.employee.name + " – " + kindLabel(a.kind) + " " + formatTime(a.ts) + " (" + statusLabel(a.status) + ")",
      tone: a.status === "LATE" || a.status === "EARLY_LEAVE" ? "warn" : "ok",
    };
  }

  /* ===== v2: quản lý nhân viên ===== */
  const LEAVE_VI = { ANNUAL: "Phép năm", SICK: "Ốm", PERSONAL: "Việc riêng", UNPAID: "Không lương" };
  const LEAVE_STATUS_VI = { PENDING: "Chờ duyệt", APPROVED: "Đã duyệt", REJECTED: "Từ chối", CANCELLED: "Đã huỷ" };
  const CONTRACT_VI = { PROBATION: "Thử việc", OFFICIAL: "Chính thức", PART_TIME: "Bán thời gian", RESIGNED: "Đã nghỉ việc" };
  const ROLE_VI = { ADMIN: "Quản trị", MANAGER: "Trưởng phòng", EMPLOYEE: "Nhân viên" };
  const ACCESS_VI = { GRANTED: "Mở cửa", DENIED: "Từ chối", NEED_PIN: "Chờ PIN", NEED_FACE: "Chờ khuôn mặt", FORCED: "Cửa bị cạy" };
  /* Màn hình nào hiện cho vai trò nào (phân quyền phía giao diện; server vẫn kiểm tra lại). */
  const VIEWS_BY_ROLE = {
    ADMIN: ["dashboard", "kiosk", "attendance", "report", "employees", "shifts", "access", "iot", "admins"],
  };
  function leaveTypeLabel(t) { return LEAVE_VI[t] || t || ""; }
  function leaveStatusLabel(s) { return LEAVE_STATUS_VI[s] || s || ""; }
  function leaveStatusClass(s) { return { APPROVED: "ok", PENDING: "warn", REJECTED: "err" }[s] || "muted"; }
  function contractLabel(c) { return CONTRACT_VI[c] || c || ""; }
  function roleLabel(r) { return ROLE_VI[r] || r || ""; }
  function accessLabel(r) { return ACCESS_VI[r] || r || ""; }
  function accessClass(r) { return { GRANTED: "ok", DENIED: "err", FORCED: "err" }[r] || "warn"; }
  function viewsFor(role) { return VIEWS_BY_ROLE[role] || []; }
  function canSee(role, view) { return viewsFor(role).indexOf(view) >= 0; }
  /* 12500000 -> "12.500.000 ₫" (không phụ thuộc Intl để chạy giống nhau trên Node/trình duyệt) */
  function formatMoney(n) {
    const v = Math.round(+n || 0), neg = v < 0;
    const s = String(Math.abs(v)).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
    return (neg ? "-" : "") + s + " ₫";
  }
  function minToHHMM(m) { return pad(Math.floor(m / 60)) + ":" + pad(m % 60); }
  function validatePin(p) { return /^\d{4,8}$/.test(String(p || "")) ? "" : "PIN gồm 4–8 chữ số"; }
  function normalizeUid(uid) {
    const hex = String(uid || "").replace(/[^0-9a-fA-F]/g, "").toUpperCase();
    if (!hex) return "";
    if (/[:\s-]/.test(uid)) {
      return String(uid).trim().split(/[:\s-]+/).map((x) => x.toUpperCase().padStart(2, "0")).join(":");
    }
    return hex.length % 2 ? "" : hex.match(/../g).join(":");
  }
  function weekdaysBetween(fromIso, toIso) {
    if (!fromIso || !toIso || fromIso > toIso) return 0;
    let n = 0;
    const d = new Date(fromIso + "T00:00:00"), end = new Date(toIso + "T00:00:00");
    while (d <= end) { const w = d.getDay(); if (w !== 0 && w !== 6) n++; d.setDate(d.getDate() + 1); }
    return n;
  }
  function validateLeave(l, todayIso) {
    const e = {};
    if (!LEAVE_VI[l.type]) e.type = "Chọn loại nghỉ";
    if (!l.day_from) e.day_from = "Chọn ngày bắt đầu";
    if (!l.day_to) e.day_to = "Chọn ngày kết thúc";
    if (l.day_from && l.day_to && l.day_from > l.day_to) e.day_to = "Ngày kết thúc phải sau ngày bắt đầu";
    else if (l.day_from && l.day_to && !weekdaysBetween(l.day_from, l.day_to)) e.day_to = "Khoảng này toàn ngày nghỉ cuối tuần";
    if (todayIso && l.day_from && l.day_from < todayIso && l.type === "ANNUAL") e.day_from = "Phép năm phải xin trước";
    return e;
  }
  return { statusLabel, kindLabel, statusClass, isoDate, formatTime, formatDateVi, escapeHtml,
    validateEmployee, groupByDay, workHours, recognitionMessage,
    leaveTypeLabel, leaveStatusLabel, leaveStatusClass, contractLabel, roleLabel, accessLabel, accessClass,
    viewsFor, canSee, formatMoney, minToHHMM, validatePin, normalizeUid, weekdaysBetween, validateLeave,
    LEAVE_TYPES: Object.keys(LEAVE_VI), CONTRACT_TYPES: Object.keys(CONTRACT_VI) };
});
