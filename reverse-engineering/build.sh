#!/usr/bin/env bash
# Bước 1-3 của quy trình kỹ nghệ ngược:
#   1) Biên dịch module C ra MÃ MÁY (thư viện chia sẻ, đã strip symbol debug)
#   2) Dịch ngược mã máy -> hợp ngữ (objdump), trích bảng symbol, chuỗi, hằng số
#   3) Lưu kết quả vào build/ để phân tích (xem analysis/)
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build

# 1. Biên dịch (Linux .so và Windows .dll nếu có mingw)
gcc -O2 -fPIC -shared -fvisibility=hidden -o build/libattcodec.so src/att_codec.c
strip --strip-unneeded build/libattcodec.so
if command -v x86_64-w64-mingw32-gcc >/dev/null; then
  x86_64-w64-mingw32-gcc -O2 -shared -static-libgcc -o build/attcodec.dll src/att_codec.c
  x86_64-w64-mingw32-strip --strip-unneeded build/attcodec.dll
fi

# Unit test C
gcc -O2 -Wall -o build/test_att_codec tests/test_att_codec.c src/att_codec.c
./build/test_att_codec > build/test_att_codec.log
tail -1 build/test_att_codec.log

# 2. Dịch ngược: CHỈ dùng file nhị phân đã strip (giả định không có mã nguồn)
objdump -T build/libattcodec.so | grep -E ' att_' > build/01_exported_symbols.txt
objdump -d -M intel --no-show-raw-insn build/libattcodec.so > build/02_disassembly_full.asm
# Cắt từng hàm theo địa chỉ + kích thước lấy từ bảng symbol động
while read -r addr _ _ _ size name; do
  start=$((16#$addr)); stop=$((start + 16#$size))
  objdump -d -M intel --start-address=$start --stop-address=$stop build/libattcodec.so \
    | sed -n '/^[0-9a-f]* <'$name'>:/,$p' > build/03_$name.asm
done < <(awk '{print $1, $2, $3, $4, $5, $6}' build/01_exported_symbols.txt)
strings -a -n 4 build/libattcodec.so > build/04_strings.txt
od -A x -t x1z -N 640 build/libattcodec.so > build/05_hexdump_head.txt
readelf -h build/libattcodec.so > build/06_elf_header.txt
if [ -f build/attcodec.dll ]; then x86_64-w64-mingw32-objdump -d -M intel build/attcodec.dll > build/07_dll_disassembly_windows.asm; fi
sha256sum build/libattcodec.so build/attcodec.dll 2>/dev/null > build/SHA256SUMS
# 4. Quay lại phân tích: kiểm thử vi sai mã máy <-> mã C tái tạo
gcc -O0 -o build/test_recon_c tests/test_recon_c.c reconstructed/att_codec_recon.c -Lbuild -lattcodec -Wl,-rpath,'$ORIGIN'
./build/test_recon_c | tee build/08_differential_c.log
echo "Build + disassembly xong -> reverse-engineering/build/"
