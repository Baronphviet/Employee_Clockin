// Unit test hàm thuần của phân hệ quản lý nhân viên (v2)
const test = require("node:test");
const assert = require("node:assert");
const U = require("../js/utils.js");

test("định dạng tiền VND", () => {
  assert.strictEqual(U.formatMoney(12500000), "12.500.000 ₫");
  assert.strictEqual(U.formatMoney(0), "0 ₫");
  assert.strictEqual(U.formatMoney(-20000), "-20.000 ₫");
  assert.strictEqual(U.formatMoney("999"), "999 ₫");
});

test("phân quyền màn hình theo vai trò", () => {
  assert.ok(U.canSee("ADMIN", "iot"));
  assert.ok(U.canSee("ADMIN", "admins"));
  assert.ok(!U.canSee("ADMIN", "payroll") && !U.canSee("ADMIN", "leaves") && !U.canSee("ADMIN", "me"));
  assert.deepStrictEqual(U.viewsFor("EMPLOYEE"), []);
  assert.ok(!U.canSee("HACKER", "admins"));
});

test("chuẩn hoá UID thẻ RFID giống server", () => {
  assert.strictEqual(U.normalizeUid("1:2:3:4"), "01:02:03:04");
  assert.strictEqual(U.normalizeUid("c0 ff ee 99"), "C0:FF:EE:99");
  assert.strictEqual(U.normalizeUid("01020304"), "01:02:03:04");
  assert.strictEqual(U.normalizeUid("123"), "");
  assert.ok(U.validateEmployee({ code: "NV1", name: "A", rfid_uid: "xyz" }).rfid_uid);
});

test("PIN", () => {
  assert.strictEqual(U.validatePin("1234"), "");
  assert.ok(U.validatePin("12"));
  assert.ok(U.validatePin("12a4"));
});

test("đếm ngày làm việc và kiểm tra đơn nghỉ", () => {
  assert.strictEqual(U.weekdaysBetween("2026-12-14", "2026-12-20"), 5);
  assert.strictEqual(U.weekdaysBetween("2026-12-19", "2026-12-20"), 0);
  assert.deepStrictEqual(U.validateLeave({ type: "SICK", day_from: "2026-12-14", day_to: "2026-12-15" }, "2026-12-14"), {});
  assert.ok(U.validateLeave({ type: "ANNUAL", day_from: "2026-12-16", day_to: "2026-12-15" }).day_to);
  assert.ok(U.validateLeave({ type: "ANNUAL", day_from: "2026-12-19", day_to: "2026-12-20" }).day_to);
  assert.ok(U.validateLeave({ type: "ANNUAL", day_from: "2026-12-01", day_to: "2026-12-02" }, "2026-12-10").day_from);
  assert.ok(U.validateLeave({ type: "X" }).type);
});

test("nhãn tiếng Việt", () => {
  assert.strictEqual(U.leaveTypeLabel("ANNUAL"), "Phép năm");
  assert.strictEqual(U.leaveStatusClass("PENDING"), "warn");
  assert.strictEqual(U.contractLabel("PROBATION"), "Thử việc");
  assert.strictEqual(U.roleLabel("MANAGER"), "Trưởng phòng");
  assert.strictEqual(U.accessLabel("NEED_FACE"), "Chờ khuôn mặt");
  assert.strictEqual(U.accessClass("FORCED"), "err");
  assert.strictEqual(U.minToHHMM(485), "08:05");
});
