"""Chạy sau `flutter create`: thêm quyền Internet/Camera, cho phép HTTP trong mạng LAN, đặt tên app."""
from pathlib import Path

p = Path("android/app/src/main/AndroidManifest.xml")
s = p.read_text(encoding="utf-8")
perms = ('    <uses-permission android:name="android.permission.INTERNET"/>\n'
         '    <uses-permission android:name="android.permission.CAMERA"/>\n')
if "android.permission.CAMERA" not in s:
    s = s.replace("<application", perms + "    <application", 1)
if "usesCleartextTraffic" not in s:
    s = s.replace("<application", '<application\n        android:usesCleartextTraffic="true"', 1)
s = s.replace('android:label="faceattend_app"', 'android:label="FaceAttend"')
p.write_text(s, encoding="utf-8")
print(s)
