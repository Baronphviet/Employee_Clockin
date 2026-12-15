// Unit test att_codec bản JS: so với vector sinh từ thư viện mã máy (server/app/attcodec.py)
const test = require("node:test");
const assert = require("node:assert");
const A = require("../js/attcodec.js");

test("CRC-16/CCITT-FALSE check value", () => {
  assert.strictEqual(A.crc16(new TextEncoder().encode("123456789")), 0x29b1);
});

test("packHeader khớp từng byte với mã máy (3 vector)", () => {
  assert.strictEqual(A.toHex(A.packHeader(7, 1765500000, 12345, 3)), "46410103070060643b6939300000a549");
  assert.strictEqual(A.toHex(A.packHeader(1, 0, 0, 0)), "464101000100000000000000000031fa");
  assert.strictEqual(A.toHex(A.packHeader(65535, 4294967295, 4294967295, 255)), "464101ffffffffffffffffffffffa76b");
});

test("unpackHeader: round-trip và mã lỗi", () => {
  const h = A.packHeader(9, 123, 456, 1);
  assert.deepStrictEqual(A.unpackHeader(h), { code: 0, flags: 1, deviceId: 9, ts: 123, payloadLen: 456 });
  const bad = h.slice(); bad[7] ^= 1;
  assert.strictEqual(A.unpackHeader(bad).code, -4);
  assert.strictEqual(A.unpackHeader(h.slice(0, 10)).code, -5);
  const m = h.slice(); m[0] = 0; assert.strictEqual(A.unpackHeader(m).code, -2);
  assert.strictEqual(A.unpackHeader(null).code, -1);
});

test("hex <-> bytes, describe", () => {
  const h = A.packHeader(2, 5, 6, 0);
  assert.deepStrictEqual(A.fromHex(A.toHex(h)), h);
  const d = A.describe(h);
  assert.strictEqual(d.length, 7);
  assert.strictEqual(d[5].value, "6 B");
});
