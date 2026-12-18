/* att_codec bản JavaScript (port từ module C / bản tái tạo Python) cho bo mạch ảo.
   Định dạng header 16 byte little-endian: magic 0x4146 | ver | flags | device_id | ts | len | crc16 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.AttCodec = factory();
})(typeof self !== "undefined" ? self : this, function () {
  const HEADER_SIZE = 16, MAGIC = 0x4146, VERSION = 1;
  const FLAGS = { MOTION: 0x01, LOW_LIGHT: 0x02, RETRY: 0x04, BRIDGE: 0x08 };
  const ERR = { 0: "OK", "-1": "NULL", "-2": "BAD_MAGIC", "-3": "BAD_VERSION", "-4": "BAD_CRC", "-5": "BAD_LENGTH" };

  function crc16(bytes, len) {
    let crc = 0xffff;
    const n = len == null ? bytes.length : len;
    for (let i = 0; i < n; i++) {
      crc ^= bytes[i] << 8;
      for (let b = 0; b < 8; b++) crc = crc & 0x8000 ? ((crc << 1) ^ 0x1021) & 0xffff : (crc << 1) & 0xffff;
    }
    return crc;
  }
  function packHeader(deviceId, ts, payloadLen, flags) {
    const h = new Uint8Array(HEADER_SIZE);
    const dv = new DataView(h.buffer);
    dv.setUint16(0, MAGIC, true);
    h[2] = VERSION;
    h[3] = (flags || 0) & 0xff;
    dv.setUint16(4, deviceId & 0xffff, true);
    dv.setUint32(6, ts >>> 0, true);
    dv.setUint32(10, payloadLen >>> 0, true);
    dv.setUint16(14, crc16(h, 14), true);
    return h;
  }
  function unpackHeader(h) {
    if (!h) return { code: -1 };
    if (h.length < HEADER_SIZE) return { code: -5 };
    const dv = new DataView(h.buffer, h.byteOffset, HEADER_SIZE);
    if (dv.getUint16(0, true) !== MAGIC) return { code: -2 };
    if (h[2] !== VERSION) return { code: -3 };
    if (dv.getUint16(14, true) !== crc16(h, 14)) return { code: -4 };
    return { code: 0, flags: h[3], deviceId: dv.getUint16(4, true), ts: dv.getUint32(6, true), payloadLen: dv.getUint32(10, true) };
  }
  function toHex(bytes) {
    return Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
  }
  function fromHex(s) {
    const out = new Uint8Array(s.length / 2);
    for (let i = 0; i < out.length; i++) out[i] = parseInt(s.substr(i * 2, 2), 16);
    return out;
  }
  /* Mô tả từng trường để vẽ bảng "soi gói tin" trên bo mạch ảo */
  function describe(h) {
    const u = unpackHeader(h);
    return [
      { name: "magic", bytes: [0, 2], value: "0x4146 'FA'" },
      { name: "ver", bytes: [2, 3], value: String(h[2]) },
      { name: "flags", bytes: [3, 4], value: "0b" + h[3].toString(2).padStart(4, "0") },
      { name: "device_id", bytes: [4, 6], value: String(u.deviceId) },
      { name: "timestamp", bytes: [6, 10], value: String(u.ts) },
      { name: "len", bytes: [10, 14], value: u.payloadLen + " B" },
      { name: "crc16", bytes: [14, 16], value: "0x" + toHex([h[15], h[14]]) },
    ];
  }
  return { HEADER_SIZE, FLAGS, ERR, crc16, packHeader, unpackHeader, toHex, fromHex, describe };
});
