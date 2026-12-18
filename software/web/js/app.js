/* Web quản trị FaceAttend-IoT (vanilla JS, không cần build). */
const U = window.FAUtils;
const G = window.FAKioskGuide;
const API = (window.FA_API_BASE || "") + "/api";
const $ = (s) => document.querySelector(s);

/* ---------- giao diện Sáng / Tối & đồng hồ ---------- */
function applyTheme(t) {
  const dark = t === "dark";
  document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");
  localStorage.setItem("fa_theme", dark ? "dark" : "light");
  if ($("#btn-theme")) $("#btn-theme").textContent = dark ? "Chế độ Sáng" : "Chế độ Tối";
}
applyTheme(localStorage.getItem("fa_theme") || "light");
if ($("#btn-theme")) {
  $("#btn-theme").onclick = () => {
    const cur = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
    applyTheme(cur === "dark" ? "light" : "dark");
  };
}
function askConfirm(title, message) {
  return new Promise((resolve) => {
    const dlg = $("#confirm-dialog");
    if (!dlg || !dlg.showModal) return resolve(window.confirm(message));
    $("#confirm-title").textContent = title || "Xác nhận";
    $("#confirm-msg").textContent = message || "";
    const cleanup = (ans) => {
      $("#confirm-yes").onclick = null;
      $("#confirm-no").onclick = null;
      dlg.oncancel = null;
      if (dlg.open) dlg.close();
      resolve(ans);
    };
    $("#confirm-yes").onclick = () => cleanup(true);
    $("#confirm-no").onclick = () => cleanup(false);
    dlg.oncancel = () => cleanup(false);
    dlg.showModal();
  });
}
function updateClock() {
  if ($("#topbar-clock")) $("#topbar-clock").textContent = new Date().toLocaleTimeString("vi-VN", { hour12: false });
}
updateClock();
setInterval(updateClock, 1000);

/* ---------- đăng nhập ---------- */
let TOKEN = localStorage.getItem("fa_token") || "", ME = null;
async function api(path, opts = {}) {
  opts.headers = Object.assign({}, opts.headers || {}, TOKEN ? { Authorization: "Bearer " + TOKEN } : {});
  const r = await fetch(API + path, opts);
  if (r.status === 401 && !path.startsWith("/auth/")) { showLogin(); throw new Error("Phiên đăng nhập hết hạn"); }
  const isJson = (r.headers.get("content-type") || "").includes("json");
  const body = isJson ? await r.json() : await r.text();
  if (!r.ok) throw new Error((body && body.detail) || r.statusText);
  return body;
}
function toast(msg) {
  const t = $("#toast"); t.textContent = msg; t.classList.add("show");
  clearTimeout(toast._t); toast._t = setTimeout(() => t.classList.remove("show"), 2600);
}
const jsonOpts = (method, data) => ({ method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) });
async function download(path, filename) {
  const r = await fetch(API + path, { headers: { Authorization: "Bearer " + TOKEN } });
  if (!r.ok) return toast("Lỗi tải file");
  const a = document.createElement("a"); a.href = URL.createObjectURL(await r.blob()); a.download = filename; a.click();
}
const badge = (s) => `<span class="badge ${U.statusClass(s)}">${U.statusLabel(s)}</span>`;

/* ---------- điều hướng ---------- */
const loaders = {};
const VIEW_TITLES = {
  dashboard: "Tổng quan hôm nay", employees: "Quản lý nhân viên", attendance: "Bảng chấm công & Nghỉ có phép",
  report: "Thống kê công tháng", shifts: "Ca làm việc & lịch tuần",
  access: "Kiểm soát ra vào (RFID)", kiosk: "Chấm công khuôn mặt (Kiosk)",
  iot: "Thiết bị phần cứng & Wokwi", admins: "Quản lý tài khoản Quản trị viên",
};
function go(view) {
  const v = $("#view-" + view) ? view : "dashboard";
  document.querySelectorAll("aside button[data-view]").forEach((x) => x.classList.toggle("active", x.dataset.view === v));
  document.querySelectorAll("main > section").forEach((s) => s.classList.add("hidden"));
  $("#view-" + v).classList.remove("hidden");
  if ($("#topbar-title")) $("#topbar-title").textContent = VIEW_TITLES[v] || "FaceAttend-IoT";
  if (v !== "kiosk") stopKiosk();
  Promise.resolve((loaders[v] || (() => {}))()).catch((e) => toast("Lỗi: " + e.message));
}
document.querySelectorAll("aside button[data-view]").forEach((b) => b.addEventListener("click", () => go(b.dataset.view)));

function showLogin() {
  TOKEN = ""; localStorage.removeItem("fa_token");
  if (!$("#login-dialog").open) $("#login-dialog").showModal();
}
$("#login-dialog").addEventListener("cancel", (e) => e.preventDefault());
async function doLogin() {
  const f = $("#login-form");
  try {
    const r = await api("/auth/login", jsonOpts("POST", { username: f.username.value.trim(), password: f.password.value }));
    TOKEN = r.token; localStorage.setItem("fa_token", TOKEN); f.password.value = "";
    $("#login-dialog").close(); $("#login-err").classList.add("hidden");
    await afterLogin();
    if (r.user.must_change) toast("Bạn đang dùng mật khẩu mặc định – hãy bấm 'Đổi MK' ở góc dưới trái");
  } catch (e) { $("#login-err").textContent = e.message; $("#login-err").classList.remove("hidden"); }
}
$("#login-btn").onclick = doLogin;
$("#login-form").addEventListener("keydown", (e) => { if (e.key === "Enter") doLogin(); });
$("#btn-logout").onclick = () => { ME = null; showLogin(); };
$("#btn-my-chpw").onclick = async () => {
  const old = prompt("Mật khẩu hiện tại:"); if (old == null) return;
  const nw = prompt("Mật khẩu mới (ít nhất 6 ký tự):"); if (nw == null) return;
  try { await api("/auth/change-password", jsonOpts("POST", { old_password: old, new_password: nw })); toast("Đã đổi mật khẩu"); }
  catch (e) { toast("Lỗi: " + e.message); }
};

async function afterLogin() {
  const me = await api("/me");
  ME = me;
  const u = me.user;
  document.body.className = "role-" + u.role;
  $("#whoami").innerHTML = `<strong style="color:#fff">${U.escapeHtml(u.display_name || u.username)}</strong><br>Quản trị viên · <span class="mono">${U.escapeHtml(u.username)}</span>`;
  go(U.viewsFor(u.role)[0]);
}

/* ---------- tổng quan ---------- */
loaders.dashboard = async () => {
  const today = U.isoDate(new Date());
  $("#today-label").textContent = "Ngày " + U.formatDateVi(today);
  try {
    const s = await api("/reports/daily?day=" + today);
    $("#st-total").textContent = s.total_employees; $("#st-present").textContent = s.present;
    $("#st-late").textContent = s.late; $("#st-absent").textContent = s.absent; $("#st-leave").textContent = s.on_leave || 0;
    const recs = await api("/attendance?limit=12");
    $("#recent-body").innerHTML = recs.map((r) => `<tr><td>${U.formatDateVi(r.day)} ${U.formatTime(r.ts)}</td>
      <td>${U.escapeHtml(r.name)} <span class="pill">${U.escapeHtml(r.code)}</span></td><td>${U.kindLabel(r.kind)}</td>
      <td>${badge(r.status)}</td><td class="mono">${U.escapeHtml(r.device_id)}</td><td class="num">${(+r.score).toFixed(2)}</td></tr>`).join("")
      || `<tr><td colspan="6" class="sub">Chưa có dữ liệu</td></tr>`;
  } catch (e) { toast("Lỗi: " + e.message); }
};
$("#btn-refresh").onclick = loaders.dashboard;

/* ---------- nhân viên ---------- */
let employees = [];
let shifts = [];
const shiftName = (id) => { const x = shifts.find((s) => s.id === id); return x ? x.name : "Mặc định"; };
const shiftNames = (e) => {
  const ids = Array.isArray(e.shift_ids) && e.shift_ids.length ? e.shift_ids : (e.shift_id ? [e.shift_id] : []);
  return ids.length ? ids.map(shiftName).join(", ") : "Mặc định";
};
async function loadShifts() { shifts = await api("/shifts"); return shifts; }
loaders.employees = async () => {
  await loadShifts();
  employees = await api("/employees?q=" + encodeURIComponent($("#emp-search").value || ""));
  $("#emp-body").innerHTML = employees.map((e) => `<tr>
    <td class="mono">${U.escapeHtml(e.code)}</td><td>${U.escapeHtml(e.name)}</td><td>${U.escapeHtml(e.department)}</td>
    <td>${U.escapeHtml(e.position)}</td><td>${U.contractLabel(e.contract_type)}</td><td>${U.escapeHtml(shiftNames(e))}</td>
    <td class="mono">${U.escapeHtml(e.rfid_uid || "–")}</td><td class="num">${e.faces ? e.faces : '<span class="badge warn">0</span>'}</td>
    <td>${e.active ? '<span class="badge ok">Đang làm</span>' : '<span class="badge muted">Nghỉ</span>'}</td>
    <td style="text-align:right;white-space:nowrap"><button class="btn sm" data-face="${e.id}">Khuôn mặt</button>
      <button class="btn sm" data-edit="${e.id}">Sửa</button> <button class="btn sm danger" data-del="${e.id}">Xoá</button></td></tr>`).join("")
    || `<tr><td colspan="10" class="sub">Chưa có nhân viên</td></tr>`;
};
$("#emp-search").addEventListener("input", () => { clearTimeout(loaders._s); loaders._s = setTimeout(loaders.employees, 250); });

let editingId = null;
const EMP_KEYS = ["code", "name", "department", "position", "email", "phone", "active", "hire_date", "contract_type",
  "annual_leave_days", "rfid_uid"];
const EMP_DEFAULT = { active: "1", contract_type: "OFFICIAL", annual_leave_days: 12 };
async function openEmpDialog(emp) {
  editingId = emp ? emp.id : null;
  $("#emp-dialog-title").textContent = emp ? "Sửa nhân viên" : "Thêm nhân viên";
  const f = $("#emp-form");
  f.contract_type.innerHTML = U.CONTRACT_TYPES.map((c) => `<option value="${c}">${U.contractLabel(c)}</option>`).join("");
  const chosen = new Set((emp && Array.isArray(emp.shift_ids) && emp.shift_ids.length)
    ? emp.shift_ids : (emp && emp.shift_id ? [emp.shift_id] : []));
  $("#emp-shifts-box").innerHTML = shifts.map((s) => `
    <label style="display:flex;align-items:center;gap:6px;font-weight:400;color:var(--ink)">
      <input type="checkbox" name="shift_ids_chk" value="${s.id}" ${chosen.has(s.id) ? "checked" : ""} />
      ${U.escapeHtml(s.name)} (${s.start}–${s.end}${s.end < s.start ? " +1" : ""})
    </label>`).join("") || `<span class="sub" style="margin:0">Chưa có ca làm việc</span>`;
  for (const k of EMP_KEYS) f[k].value = emp ? (emp[k] == null ? "" : emp[k]) : (EMP_DEFAULT[k] != null ? EMP_DEFAULT[k] : "");
  document.querySelectorAll("[data-err]").forEach((x) => (x.textContent = ""));
  $("#emp-pin-bar").classList.toggle("hidden", !emp);
  if (emp) {
    $("#emp-pin-info").textContent = `Mã PIN cửa RFID: ${emp.has_pin ? "đã đặt" : "chưa đặt"}`;
  }
  $("#emp-dialog").showModal();
}
async function askPin(empId) {
  const pin = prompt("PIN mở cửa mới (4–8 chữ số):"); if (pin == null) return;
  const err = U.validatePin(pin); if (err) return toast(err);
  await api(`/employees/${empId}/pin`, jsonOpts("PUT", { pin })); toast("Đã đặt PIN");
}
$("#emp-pin").onclick = () => askPin(editingId);
$("#btn-add-emp").onclick = () => openEmpDialog(null);
$("#emp-cancel").onclick = () => $("#emp-dialog").close();
$("#emp-save").onclick = async () => {
  const f = $("#emp-form");
  const data = Object.fromEntries(new FormData(f).entries());
  delete data.shift_ids_chk;
  data.active = +data.active;
  data.base_salary = 0; data.allowance = 0;
  data.annual_leave_days = data.annual_leave_days === "" ? 12 : +data.annual_leave_days;
  data.shift_ids = [...document.querySelectorAll("#emp-shifts-box input:checked")].map((cb) => +cb.value);
  data.shift_id = data.shift_ids.length ? data.shift_ids[0] : null;
  const errs = U.validateEmployee(data);
  if (data.rfid_uid) data.rfid_uid = U.normalizeUid(data.rfid_uid);
  document.querySelectorAll("[data-err]").forEach((x) => (x.textContent = errs[x.dataset.err] || ""));
  if (Object.keys(errs).length) return;
  try {
    await api(editingId ? "/employees/" + editingId : "/employees", jsonOpts(editingId ? "PUT" : "POST", data));
    $("#emp-dialog").close(); toast("Đã lưu nhân viên"); loaders.employees();
  } catch (e) { toast("Lỗi: " + e.message); }
};
$("#emp-body").addEventListener("click", async (ev) => {
  const btn = ev.target.closest("button");
  if (!btn) return;
  const d = btn.dataset;
  if (d.edit) return openEmpDialog(employees.find((e) => e.id == d.edit));
  if (d.face) return openFaceDialog(employees.find((e) => e.id == d.face));
  if (d.del) {
    const emp = employees.find((e) => e.id == d.del);
    const ok = await askConfirm("Xoá nhân viên", `Bạn chắc chắn muốn xoá "${emp ? emp.name : "#" + d.del}" và toàn bộ dữ liệu chấm công?`);
    if (!ok) return;
    try {
      await api("/employees/" + d.del, { method: "DELETE" });
      toast("Đã xoá nhân viên");
      loaders.employees();
    } catch (e) {
      toast("Không xoá được: " + e.message);
    }
  }
});

/* ---------- đăng ký khuôn mặt ---------- */
let faceEmp = null, faceStream = null;
async function startCam(video) {
  const s = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 }, audio: false });
  video.srcObject = s; return s;
}
function grab(video) {
  const c = document.createElement("canvas");
  c.width = video.videoWidth || 640; c.height = video.videoHeight || 480;
  c.getContext("2d").drawImage(video, 0, 0, c.width, c.height);
  return new Promise((res) => c.toBlob(res, "image/jpeg", 0.85));
}
async function uploadFace(blob) {
  const fd = new FormData(); fd.append("image", blob, "face.jpg");
  try {
    const r = await api(`/employees/${faceEmp.id}/faces`, { method: "POST", body: fd });
    $("#face-result").className = "result ok";
    $("#face-result").textContent = `Đã đăng ký ảnh thứ ${r.faces} (độ sáng ${r.quality.brightness}, mặt ${r.quality.face_px}px)`;
  } catch (e) { $("#face-result").className = "result err"; $("#face-result").textContent = e.message; }
}
async function openFaceDialog(emp) {
  faceEmp = emp; $("#face-emp-name").textContent = emp.name; $("#face-dialog").showModal();
  try { faceStream = await startCam($("#face-video")); } catch (e) { $("#face-result").textContent = "Không mở được camera: " + e.message + " (vẫn có thể tải ảnh lên)"; }
}
$("#face-capture").onclick = async () => uploadFace(await grab($("#face-video")));
$("#face-file").onchange = async (e) => { for (const f of e.target.files) await uploadFace(f); e.target.value = ""; };
$("#face-clear").onclick = async () => {
  if (!(await askConfirm("Xoá ảnh mặt", "Xoá toàn bộ ảnh khuôn mặt đã đăng ký của nhân viên này?"))) return;
  await api(`/employees/${faceEmp.id}/faces`, { method: "DELETE" });
  $("#face-result").textContent = "Đã xoá ảnh mặt";
};
$("#face-close").onclick = () => { $("#face-dialog").close(); };
$("#face-dialog").addEventListener("close", () => { if (faceStream) faceStream.getTracks().forEach((t) => t.stop()); faceStream = null; loaders.employees(); });

/* ---------- bảng chấm công & nghỉ có phép thủ công ---------- */
async function fillDeptOptions(selId) {
  const emps = await api("/employees");
  employees = emps;
  const depts = [...new Set(emps.map((e) => e.department).filter(Boolean))].sort();
  const sel = $(selId), cur = sel.value;
  sel.innerHTML = '<option value="">Tất cả phòng</option>' + depts.map((d) => `<option value="${U.escapeHtml(d)}">${U.escapeHtml(d)}</option>`).join("");
  if (depts.includes(cur)) sel.value = cur;
}
function setAttRange(preset) {
  const d = new Date(), to = U.isoDate(d);
  if (preset === "today") { $("#att-from").value = to; $("#att-to").value = to; }
  else if (preset === "week") { d.setDate(d.getDate() - 6); $("#att-from").value = U.isoDate(d); $("#att-to").value = to; }
  else if (preset === "month") { $("#att-from").value = to.slice(0, 8) + "01"; $("#att-to").value = to; }
}
document.querySelectorAll("[data-range]").forEach((b) => b.addEventListener("click", () => {
  setAttRange(b.dataset.range);
  loaders.attendance();
}));

loaders.attendance = async () => {
  if (!$("#att-from").value) setAttRange("week");
  await fillDeptOptions("#att-dept");
  const p = new URLSearchParams({
    day_from: $("#att-from").value,
    day_to: $("#att-to").value,
    q: $("#att-q").value.trim(),
    department: $("#att-dept").value,
    status: $("#att-status").value,
  });
  $("#btn-export").onclick = (ev) => {
    ev.preventDefault();
    download(`/attendance/export.csv?day_from=${$("#att-from").value}&day_to=${$("#att-to").value}`, "chamcong.csv");
  };
  const rows = await api("/attendance/overview?" + p.toString());
  const cLeave = rows.filter((r) => r.status === "LEAVE").length;
  const cLate = rows.filter((r) => r.status === "LATE").length;
  const cAbsent = rows.filter((r) => r.status === "ABSENT").length;
  $("#att-summary").textContent = `Hiển thị ${rows.length} dòng · Đi muộn: ${cLate} · Vắng không phép: ${cAbsent} · Nghỉ có phép: ${cLeave}`;

  $("#att-body").innerHTML = rows.map((g) => {
    const isLeave = g.status === "LEAVE";
    const isAbsent = g.status === "ABSENT";
    const leaveTag = g.leave_id
      ? `${badge("LEAVE")} <span class="sub" style="margin:0">${U.escapeHtml(U.leaveTypeLabel(g.leave_type))}${g.reason ? " · " + U.escapeHtml(g.reason) : ""}</span>`
      : "";
    const statusHtml = isLeave
      ? leaveTag
      : `${badge(g.status)}${g.minutes_late ? ` <span class="sub" style="margin:0">${g.minutes_late} phút</span>` : ""}${isAbsent && g.reason ? ` <span class="sub" style="margin:0">${U.escapeHtml(g.reason)}</span>` : ""}${leaveTag ? " " + leaveTag : ""}`;
    const actions = [
      g.leave_id ? `<button class="btn sm danger" data-del-leave="${g.leave_id}">Xoá phép</button>` : "",
      (g.record_ids && g.record_ids.length) ? `<button class="btn sm danger" data-del-att="${g.record_ids.join(",")}">Xoá</button>` : "",
    ].filter(Boolean).join(" ");
    return `<tr>
      <td>${U.formatDateVi(g.day)}</td>
      <td class="mono">${U.escapeHtml(g.code)}</td>
      <td>${U.escapeHtml(g.name)}</td>
      <td>${U.escapeHtml(g.department || "–")}</td>
      <td>${U.escapeHtml(g.shift_name || "Mặc định")}</td>
      <td class="mono">${U.formatTime(g.in) || "–"}</td>
      <td class="mono">${U.formatTime(g.out) || "–"}</td>
      <td class="num">${g.hours || "–"}</td>
      <td>${statusHtml}</td>
      <td style="text-align:right;white-space:nowrap">${actions}</td>
    </tr>`;
  }).join("") || `<tr><td colspan="10" class="sub">Không có dữ liệu phù hợp bộ lọc</td></tr>`;
};
$("#btn-att-filter").onclick = loaders.attendance;
$("#att-q").addEventListener("input", () => { clearTimeout(loaders._aq); loaders._aq = setTimeout(loaders.attendance, 250); });
$("#att-dept").onchange = loaders.attendance;
$("#att-status").onchange = loaders.attendance;

$("#att-body").addEventListener("click", async (ev) => {
  const btn = ev.target.closest("button"); if (!btn) return;
  if (btn.dataset.delLeave) {
    if (!(await askConfirm("Xoá ngày nghỉ có phép", "Huỷ và xoá bản ghi nghỉ có phép này?"))) return;
    try { await api("/leaves/" + btn.dataset.delLeave, { method: "DELETE" }); toast("Đã xoá ngày nghỉ phép"); loaders.attendance(); }
    catch (e) { toast("Lỗi: " + e.message); }
  }
  if (btn.dataset.delAtt) {
    if (!(await askConfirm("Xoá bản ghi chấm công", "Xoá toàn bộ lượt quét của dòng chấm công này?"))) return;
    try {
      for (const id of btn.dataset.delAtt.split(",")) await api("/attendance/" + id, { method: "DELETE" });
      toast("Đã xoá bản ghi chấm công"); loaders.attendance();
    } catch (e) { toast("Lỗi: " + e.message); }
  }
});

$("#btn-add-leave").onclick = async () => {
  const emps = employees.length ? employees : await api("/employees");
  const f = $("#ml-form"), today = U.isoDate(new Date());
  f.employee_id.innerHTML = emps.map((e) => `<option value="${e.id}">${U.escapeHtml(e.code + " – " + e.name)}</option>`).join("");
  f.day_from.value = today; f.day_to.value = today; f.reason.value = "";
  $("#manual-leave-dialog").showModal();
};
$("#ml-save").onclick = async () => {
  const f = $("#ml-form");
  const body = {
    employee_id: +f.employee_id.value,
    type: f.type.value,
    day_from: f.day_from.value,
    day_to: f.day_to.value,
    reason: f.reason.value.trim(),
  };
  try {
    await api("/leaves/manual", jsonOpts("POST", body));
    $("#manual-leave-dialog").close();
    toast("Đã ghi nhận nghỉ có phép");
    loaders.attendance();
  } catch (e) { toast("Lỗi: " + e.message); }
};

$("#btn-add-att").onclick = async () => {
  const emps = employees.length ? employees : await api("/employees");
  const f = $("#ma-form");
  f.employee_id.innerHTML = emps.map((e) => `<option value="${e.id}">${U.escapeHtml(e.code + " – " + e.name)}</option>`).join("");
  const d = new Date();
  f.ts.value = `${U.isoDate(d)}T${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
  $("#manual-att-dialog").showModal();
};
$("#ma-save").onclick = async () => {
  const f = $("#ma-form");
  const ts = f.ts.value.length === 16 ? f.ts.value + ":00" : f.ts.value;
  try {
    await api(`/attendance/manual?employee_id=${+f.employee_id.value}&ts=${encodeURIComponent(ts)}`, { method: "POST" });
    $("#manual-att-dialog").close();
    toast("Đã ghi nhận chấm công thủ công");
    loaders.attendance();
  } catch (e) { toast("Lỗi: " + e.message); }
};

/* ---------- thống kê tháng ---------- */
let reportRows = [];
function renderReport() {
  const q = ($("#rep-q").value || "").trim().toLowerCase();
  const dept = $("#rep-dept").value;
  const rows = reportRows.filter((r) =>
    (!q || (r.code || "").toLowerCase().includes(q) || (r.name || "").toLowerCase().includes(q)) &&
    (!dept || (r.department || "") === dept)
  );
  const totDays = rows.reduce((a, r) => a + (r.days_present || 0), 0);
  const totLeave = rows.reduce((a, r) => a + (r.leave_days || 0), 0);
  const totLate = rows.reduce((a, r) => a + (r.late_count || 0), 0);
  const rate = totDays ? Math.max(0, Math.round(((totDays - totLate) / totDays) * 100)) : 0;
  $("#rep-kpi-days").textContent = totDays;
  $("#rep-kpi-leave").textContent = totLeave;
  $("#rep-kpi-late").textContent = totLate;
  $("#rep-kpi-rate").textContent = totDays ? `${rate}%` : "–";

  $("#rep-body").innerHTML = rows.map((r) => {
    const rRate = r.days_present ? Math.max(0, Math.round(((r.days_present - r.late_count) / r.days_present) * 100)) : 0;
    const barCls = rRate >= 85 ? "" : rRate >= 60 ? "warn" : "err";
    return `<tr>
      <td class="mono">${U.escapeHtml(r.code)}</td><td>${U.escapeHtml(r.name)}</td><td>${U.escapeHtml(r.department || "–")}</td>
      <td class="num">${r.days_present}</td><td class="num">${r.leave_days || 0}</td><td class="num">${r.late_count}</td>
      <td class="num">${r.late_minutes}</td><td class="num">${r.early_leave_count}</td>
      <td><span class="bar-track"><span class="bar-fill ${barCls}" style="width:${rRate}%"></span></span><span class="mono">${r.days_present ? rRate + "%" : "–"}</span></td>
    </tr>`;
  }).join("") || `<tr><td colspan="9" class="sub">Không có dữ liệu</td></tr>`;
}
loaders.report = async () => {
  if (!$("#rep-month").value) $("#rep-month").value = U.isoDate(new Date()).slice(0, 7);
  await fillDeptOptions("#rep-dept");
  reportRows = await api("/reports/monthly?month=" + $("#rep-month").value);
  renderReport();
};
$("#btn-rep").onclick = loaders.report;
$("#rep-q").addEventListener("input", renderReport);
$("#rep-dept").onchange = renderReport;

/* ---------- kiosk webcam + hướng dẫn & chống giả mạo ---------- */
let kioskStream = null, kioskTimer = null, busy = false, kioskEpoch = 0;
const sleep = (ms) => new Promise((res) => setTimeout(res, ms));

function setKioskGuide(g, arrowText = "", progressPct = 0) {
  const stage = $("#kiosk-stage");
  if (stage && g && g.stageClass) {
    stage.className = "camera-stage " + g.stageClass;
  }
  if ($("#kiosk-hud") && g && g.hudText) $("#kiosk-hud").textContent = g.hudText;
  const arr = $("#kiosk-arrow");
  if (arr) {
    arr.textContent = arrowText || "";
    arr.classList.toggle("hidden", !arrowText);
  }
  if ($("#kiosk-bar")) $("#kiosk-bar").style.width = `${progressPct}%`;
  const steps = document.querySelectorAll("#kiosk-steps li");
  const order = ["align", "challenge", "done"];
  const idx = order.indexOf((g && g.activeStep) || "align");
  steps.forEach((li, i) => {
    li.classList.toggle("done", i < idx || (g && g.activeStep === "done" && i <= idx));
    li.classList.toggle("active", i === idx && g.activeStep !== "done");
  });
}

function updateLivenessBadge() {
  const b = $("#liveness-badge");
  if (!b) return;
  const on = !$("#kiosk-liveness") || $("#kiosk-liveness").checked;
  b.innerHTML = `<span class="dot"></span>Anti-Spoofing: ${on ? "BẬT" : "TẮT"}`;
  b.style.color = on ? "var(--ok)" : "var(--warn)";
  b.style.background = on ? "var(--ok-bg)" : "var(--warn-bg)";
}
if ($("#kiosk-liveness")) $("#kiosk-liveness").addEventListener("change", updateLivenessBadge);

function scheduleKiosk(delayMs) {
  clearTimeout(kioskTimer);
  kioskTimer = setTimeout(kioskTick, delayMs);
}

async function waitWithCountdown(totalSec, baseMsg, myEpoch) {
  for (let s = totalSec; s >= 1; s--) {
    if (!kioskStream || myEpoch !== kioskEpoch) return false;
    if ($("#kiosk-hud")) $("#kiosk-hud").textContent = `${baseMsg} (lượt tiếp theo sau ${s}s)`;
    await sleep(1000);
  }
  return kioskStream && myEpoch === kioskEpoch;
}

async function kioskTick() {
  if (busy || !kioskStream) return;
  busy = true;
  const myEpoch = kioskEpoch;
  let nextDelay = 1200;
  try {
    const useLiveness = $("#kiosk-liveness") ? $("#kiosk-liveness").checked : true;
    const rec = $("#kiosk-record").checked;
    const fd = new FormData();
    if (useLiveness) {
      const probeBlob = await grab($("#kiosk-video"));
      if (!kioskStream || myEpoch !== kioskEpoch) { busy = false; return; }
      const probeFd = new FormData();
      probeFd.append("image", probeBlob, "probe.jpg");
      const fc = await api("/liveness/frame-check", { method: "POST", body: probeFd });
      if (!kioskStream || myEpoch !== kioskEpoch) { busy = false; return; }
      if (!fc.has_face || !(fc.framing && fc.framing.ok)) {
        const hint = (fc.framing && fc.framing.hints && fc.framing.hints[0]) || "Đưa khuôn mặt vào chính giữa khung oval";
        setKioskGuide({ stageClass: "state-align", hudText: "Bước 1/2: " + hint, activeStep: "align" }, "", 15);
        $("#kiosk-result").className = "result warn";
        $("#kiosk-result").textContent = hint;
        busy = false;
        scheduleKiosk(1200);
        return;
      }

      setKioskGuide(G.stepState("ALIGNING"), "GIỮ YÊN MẶT TRONG KHUNG", 40);
      const frontBlob = await grab($("#kiosk-video"));
      const ch = await api("/liveness/challenge", { method: "POST" });
      if (!kioskStream || myEpoch !== kioskEpoch) { busy = false; return; }

      const arrow = ch.action === "turn_left" ? "← QUAY NHẸ ĐẦU SANG TRÁI" : "QUAY NHẸ ĐẦU SANG PHẢI →";
      setKioskGuide(G.stepState("CHALLENGE", ch.instruction), arrow, 75);
      await sleep(1700);
      if (!kioskStream || myEpoch !== kioskEpoch) { busy = false; return; }
      const actionBlob = await grab($("#kiosk-video"));

      setKioskGuide(G.stepState("VERIFYING"), "ĐANG XÁC THỰC…", 95);
      fd.append("image", frontBlob, "front.jpg");
      fd.append("challenge_image", actionBlob, "action.jpg");
      fd.append("challenge_id", ch.challenge_id);
      fd.append("mirrored", "false");
    } else {
      setKioskGuide(G.stepState("ALIGNING"), "", 50);
      fd.append("image", await grab($("#kiosk-video")), "frame.jpg");
    }
    const res = await api(`/recognize?device_id=web-kiosk&record=${rec}&require_liveness=${useLiveness}`, {
      method: "POST",
      body: fd,
    });
    if (myEpoch !== kioskEpoch) { busy = false; return; }
    const g = G.guideStateFromResponse(res);
    setKioskGuide(g, "", res.recognized ? 100 : 0);
    const m = U.recognitionMessage(res);
    $("#kiosk-result").className = "result " + m.tone;
    $("#kiosk-result").textContent = m.text;
    $("#kiosk-raw").textContent = JSON.stringify(res, null, 2);

    if (res.recognized) {
      busy = false;
      const keep = await waitWithCountdown(3, g.hudText, myEpoch);
      if (keep) scheduleKiosk(200);
      return;
    }
    nextDelay = res.reason === "cooldown_spoof" ? ((res.retry_after || 5) * 1000) : 3000;
  } catch (e) {
    setKioskGuide({ stageClass: "state-spoof", hudText: e.message, activeStep: "align" }, "", 0);
    $("#kiosk-result").className = "result err";
    $("#kiosk-result").textContent = e.message;
    nextDelay = 3000;
  }
  busy = false;
  if (kioskStream && myEpoch === kioskEpoch) scheduleKiosk(nextDelay);
}
function stopKiosk() {
  kioskEpoch++;
  clearTimeout(kioskTimer); kioskTimer = null;
  if (kioskStream) kioskStream.getTracks().forEach((t) => t.stop()); kioskStream = null;
  $("#btn-kiosk").textContent = "Bật camera";
  setKioskGuide(G.stepState("IDLE"), "", 0);
}
$("#btn-kiosk").onclick = async () => {
  if (kioskStream) return stopKiosk();
  try { kioskStream = await startCam($("#kiosk-video")); } catch (e) { $("#kiosk-result").textContent = "Không mở được camera: " + e.message; return; }
  $("#btn-kiosk").textContent = "Tắt camera";
  setKioskGuide(G.stepState("ALIGNING"), "", 10);
  kioskTick();
};

/* ---------- IoT & Wokwi ---------- */
loaders.iot = async () => {
  const s = await api("/iot/status");
  $("#iot-status").innerHTML = `<p><span class="pill ${s.mode === "connected" ? "on" : ""}">${s.mode}</span></p>
    <table><tr><td>Broker</td><td class="mono">${s.host || "(chưa cấu hình – chế độ offline)"}:${s.port}</td></tr>
    <tr><td>Topic</td><td class="mono">${s.topic}</td></tr><tr><td>Đã gửi</td><td>${s.sent}</td></tr><tr><td>Đang chờ gửi</td><td>${s.pending}</td></tr></table>`;
  const devs = await api("/devices");
  $("#dev-body").innerHTML = devs.map((d) => `<tr><td class="mono">${U.escapeHtml(d.id)}</td><td>${U.formatDateVi(d.last_seen)} ${U.formatTime(d.last_seen)}</td><td class="num">${d.frames}</td></tr>`).join("")
    || `<tr><td colspan="3" class="sub">Chưa có thiết bị gửi dữ liệu</td></tr>`;
  const ev = await api("/iot/events?limit=30");
  $("#iot-body").innerHTML = ev.map((e) => `<tr><td>${new Date(e.ts).toLocaleTimeString("vi-VN")}</td><td>${U.escapeHtml(e.type)}</td><td class="mono">${U.escapeHtml(JSON.stringify(e.data))}</td></tr>`).join("")
    || `<tr><td colspan="3" class="sub">Chưa có sự kiện</td></tr>`;
};

/* ---------- ca làm việc + lịch ---------- */
let editingShift = null;
loaders.shifts = async () => {
  await loadShifts();
  $("#shift-body").innerHTML = shifts.map((s) => `<tr><td>${U.escapeHtml(s.name)} ${(s.overnight || s.end < s.start) ? '<span class="badge info">Qua đêm</span>' : ""}</td><td class="mono">${s.start}–${s.end}</td><td class="num">${s.grace}'</td>
    <td style="text-align:right"><button class="btn sm" data-sedit="${s.id}">Sửa</button> <button class="btn sm danger" data-sdel="${s.id}">Xoá</button></td></tr>`).join("");
  if (!$("#sch-from").value) {
    const d = new Date(); d.setDate(d.getDate() - ((d.getDay() + 6) % 7)); $("#sch-from").value = U.isoDate(d);
  }
  const rows = await api(`/schedule?day_from=${$("#sch-from").value}&days=7`);
  const days = rows.length ? rows[0].days.map((d) => d.day) : [];
  const wd = ["CN", "T2", "T3", "T4", "T5", "T6", "T7"];
  $("#sch-table").className = "sched";
  $("#sch-table").innerHTML = `<thead><tr><th>Nhân viên</th>${days.map((d) => `<th>${wd[new Date(d + "T00:00").getDay()]} ${U.formatDateVi(d).slice(0, 5)}</th>`).join("")}</tr></thead><tbody>` +
    rows.map((r) => `<tr><td>${U.escapeHtml(r.name)} <span class="pill">${U.escapeHtml(r.code)}</span></td>` + r.days.map((d) => {
      const cls = d.leave ? "leave" : d.weekend ? "off" : "";
      const txt = d.leave ? U.leaveTypeLabel(d.leave) : d.weekend ? "Nghỉ" : U.escapeHtml(d.shift);
      return `<td class="cell ${cls}" data-emp="${r.employee_id}" data-day="${d.day}" title="${d.override ? "Đã đổi ca" : ""}">${txt}${d.override ? " ✱" : ""}</td>`;
    }).join("") + "</tr>").join("") + "</tbody>";
};
$("#btn-sch").onclick = loaders.shifts;
$("#sch-table").addEventListener("click", async (ev) => {
  const td = ev.target.closest("td.cell"); if (!td) return;
  const opts = shifts.map((s, i) => `${i + 1}. ${s.name} (${s.start}–${s.end})`).join("\n");
  const ans = prompt(`Đổi ca ngày ${U.formatDateVi(td.dataset.day)}:\n${opts}\n0. Bỏ đổi ca (về ca mặc định)`, "1");
  if (ans == null) return;
  const i = parseInt(ans, 10);
  if (isNaN(i) || i < 0 || i > shifts.length) return toast("Số không hợp lệ");
  await api("/schedule/override", jsonOpts("PUT", { employee_id: +td.dataset.emp, day: td.dataset.day, shift_id: i ? shifts[i - 1].id : null }));
  toast("Đã cập nhật lịch"); loaders.shifts();
});
function openShift(s) {
  editingShift = s ? s.id : null; const f = $("#shift-form");
  f.name.value = s ? s.name : ""; f.start.value = s ? s.start : "08:00"; f.end.value = s ? s.end : "17:00"; f.grace.value = s ? s.grace : 10;
  $("#shift-dialog").showModal();
}
$("#btn-add-shift").onclick = () => openShift(null);
$("#shift-body").addEventListener("click", async (ev) => {
  const btn = ev.target.closest("button"); if (!btn) return;
  if (btn.dataset.sedit) openShift(shifts.find((s) => s.id == btn.dataset.sedit));
  if (btn.dataset.sdel && await askConfirm("Xoá ca làm việc", "Xoá ca này? Nhân viên đang dùng sẽ về ca mặc định.")) {
    await api("/shifts/" + btn.dataset.sdel, { method: "DELETE" }); loaders.shifts();
  }
});
$("#shift-save").onclick = async () => {
  const f = $("#shift-form");
  const d = { name: f.name.value.trim(), start: f.start.value, end: f.end.value, grace: +f.grace.value || 0 };
  try {
    await api(editingShift ? "/shifts/" + editingShift : "/shifts", jsonOpts(editingShift ? "PUT" : "POST", d));
    $("#shift-dialog").close(); toast("Đã lưu ca"); loaders.shifts();
  } catch (e) { toast("Lỗi: " + e.message); }
};

/* ---------- khu vực + nhật ký ra vào ---------- */
let zones = [], editingZone = null;
loaders.access = async () => {
  zones = await api("/zones");
  const emps = await api("/employees");
  const nameOf = (id) => (emps.find((e) => e.id === id) || {}).code || "#" + id;
  $("#zone-body").innerHTML = zones.map((z) => {
    const req = ["RFID", z.require_pin && "PIN", z.require_face && "Khuôn mặt", z.only_in_shift && "trong ca"].filter(Boolean).join(" + ");
    return `<tr><td>${U.escapeHtml(z.name)} ${z.is_entrance ? '<span class="badge ok">chấm công</span>' : ""}</td><td class="mono">${U.escapeHtml(z.device_id)}</td>
      <td class="mono">${U.escapeHtml(z.camera_id || "–")}</td><td>${req}</td><td>${z.all_staff ? "Tất cả" : z.employee_ids.map(nameOf).join(", ") || "<span class='sub'>chưa ai</span>"}</td>
      <td style="text-align:right"><button class="btn sm" data-zedit="${z.id}">Sửa</button> <button class="btn sm danger" data-zdel="${z.id}">Xoá</button></td></tr>`;
  }).join("");
  $("#zone-emps").innerHTML = emps.map((e) => `<option value="${e.id}">${U.escapeHtml(e.code + " – " + e.name)}</option>`).join("");
  await loadLogs();
};
async function loadLogs() {
  const logs = await api("/access/logs?limit=100");
  $("#log-body").innerHTML = logs.map((l) => `<tr><td>${U.formatDateVi(l.ts)} ${l.ts.slice(11, 19)}</td><td>${U.escapeHtml(l.zone || l.device_id)}</td>
    <td>${l.name ? U.escapeHtml(l.name) + ` <span class="pill">${U.escapeHtml(l.code)}</span>` : '<span class="sub">?</span>'}</td>
    <td class="mono">${U.escapeHtml(l.uid || "–")}</td><td>${U.escapeHtml(l.method || "")}</td>
    <td><span class="badge ${U.accessClass(l.result)}">${U.accessLabel(l.result)}</span></td><td class="sub" style="margin:0">${U.escapeHtml(l.reason || "")}</td></tr>`).join("")
    || `<tr><td colspan="7" class="sub">Chưa có lượt quẹt thẻ</td></tr>`;
}
$("#btn-logs").onclick = loadLogs;
function openZone(z) {
  editingZone = z ? z.id : null; const f = $("#zone-form");
  for (const k of ["name", "device_id", "camera_id"]) f[k].value = z ? z[k] || "" : "";
  for (const k of ["is_entrance", "all_staff", "require_pin", "require_face", "only_in_shift"]) f[k].checked = z ? !!z[k] : false;
  [...$("#zone-emps").options].forEach((o) => (o.selected = !!z && z.employee_ids.includes(+o.value)));
  $("#zone-dialog").showModal();
}
$("#btn-add-zone").onclick = () => openZone(null);
$("#zone-body").addEventListener("click", async (ev) => {
  const btn = ev.target.closest("button"); if (!btn) return;
  if (btn.dataset.zedit) openZone(zones.find((z) => z.id == btn.dataset.zedit));
  if (btn.dataset.zdel && await askConfirm("Xoá khu vực", "Xoá khu vực kiểm soát ra vào này?")) {
    await api("/zones/" + btn.dataset.zdel, { method: "DELETE" }); loaders.access();
  }
});
$("#zone-save").onclick = async () => {
  const f = $("#zone-form"), d = {};
  for (const k of ["name", "device_id", "camera_id"]) d[k] = f[k].value.trim();
  for (const k of ["is_entrance", "all_staff", "require_pin", "require_face", "only_in_shift"]) d[k] = f[k].checked ? 1 : 0;
  d.employee_ids = [...$("#zone-emps").selectedOptions].map((o) => +o.value);
  try { await api(editingZone ? "/zones/" + editingZone : "/zones", jsonOpts(editingZone ? "PUT" : "POST", d)); $("#zone-dialog").close(); loaders.access(); }
  catch (e) { toast("Lỗi: " + e.message); }
};

/* ---------- quản lý tài khoản quản trị viên ---------- */
loaders.admins = async () => {
  const rows = await api("/admins");
  const meId = ME && ME.user ? ME.user.id : -1;
  $("#admin-body").innerHTML = rows.map((a) => {
    const isMe = a.id === meId;
    return `<tr>
      <td class="mono">${U.escapeHtml(a.username)} ${isMe ? '<span class="badge info">Bạn</span>' : ""}</td>
      <td>${U.escapeHtml(a.display_name || "–")}</td>
      <td>${a.active ? '<span class="badge ok">Hoạt động</span>' : '<span class="badge err">Đã khoá</span>'}</td>
      <td class="mono">${U.formatDateVi(a.created_at)}</td>
      <td style="text-align:right;white-space:nowrap">
        <button class="btn sm" data-adm-pw="${a.id}">Đặt MK</button>
        ${isMe ? "" : `<button class="btn sm" data-adm-toggle="${a.id}" data-cur="${a.active}">${a.active ? "Khoá" : "Mở"}</button>
        <button class="btn sm danger" data-adm-del="${a.id}" data-uname="${U.escapeHtml(a.username)}">Xoá</button>`}
      </td>
    </tr>`;
  }).join("");
};
$("#btn-add-admin").onclick = () => {
  $("#adm-form").reset();
  $("#admin-dialog").showModal();
};
$("#adm-save").onclick = async () => {
  const f = $("#adm-form");
  try {
    await api("/admins", jsonOpts("POST", {
      username: f.username.value.trim(),
      display_name: f.display_name.value.trim(),
      password: f.password.value,
    }));
    $("#admin-dialog").close();
    toast("Đã tạo tài khoản quản trị viên");
    loaders.admins();
  } catch (e) { toast("Lỗi: " + e.message); }
};
$("#admin-body").addEventListener("click", async (ev) => {
  const btn = ev.target.closest("button"); if (!btn) return;
  const d = btn.dataset;
  if (d.admPw) {
    const pw = prompt("Nhập mật khẩu mới (ít nhất 6 ký tự):"); if (!pw) return;
    try { await api("/admins/" + d.admPw, jsonOpts("PUT", { password: pw })); toast("Đã cập nhật mật khẩu"); }
    catch (e) { toast("Lỗi: " + e.message); }
  }
  if (d.admToggle) {
    const next = d.cur === "1" ? 0 : 1;
    try { await api("/admins/" + d.admToggle, jsonOpts("PUT", { active: next })); toast(next ? "Đã mở khoá tài khoản" : "Đã khoá tài khoản"); loaders.admins(); }
    catch (e) { toast("Lỗi: " + e.message); }
  }
  if (d.admDel) {
    if (!(await askConfirm("Xoá quản trị viên", `Xoá vĩnh viễn tài khoản "${d.uname}"?`))) return;
    try { await api("/admins/" + d.admDel, { method: "DELETE" }); toast("Đã xoá tài khoản"); loaders.admins(); }
    catch (e) { toast("Lỗi: " + e.message); }
  }
});

/* ---------- khởi động ---------- */
api("/health").then((h) => {
  $("#sysinfo").innerHTML = `Server v${h.version}<br>att_codec: ${h.attcodec}<br>Mẫu mặt: ${h.faces_loaded}<br>Liveness: ${h.liveness || "off"}<br>IoT: ${h.iot}`;
  updateLivenessBadge();
}).catch(() => ($("#sysinfo").textContent = "Mất kết nối server"));
if (TOKEN) afterLogin().catch(() => showLogin()); else showLogin();
