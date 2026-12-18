
build/libattcodec.so:     file format elf64-x86-64


Disassembly of section .init:

0000000000001000 <.init>:
    1000:	endbr64
    1004:	sub    rsp,0x8
    1008:	mov    rax,QWORD PTR [rip+0x2fd1]        # 3fe0 <__gmon_start__>
    100f:	test   rax,rax
    1012:	je     1016 <__cxa_finalize@plt-0x3a>
    1014:	call   rax
    1016:	add    rsp,0x8
    101a:	ret

Disassembly of section .plt:

0000000000001020 <.plt>:
    1020:	push   QWORD PTR [rip+0x2fca]        # 3ff0 <att_classify+0x2c90>
    1026:	jmp    QWORD PTR [rip+0x2fcc]        # 3ff8 <att_classify+0x2c98>
    102c:	nop    DWORD PTR [rax+0x0]
    1030:	endbr64
    1034:	push   0x0
    1039:	jmp    1020 <__cxa_finalize@plt-0x30>
    103e:	xchg   ax,ax
    1040:	endbr64
    1044:	push   0x1
    1049:	jmp    1020 <__cxa_finalize@plt-0x30>
    104e:	xchg   ax,ax

Disassembly of section .plt.got:

0000000000001050 <__cxa_finalize@plt>:
    1050:	endbr64
    1054:	jmp    QWORD PTR [rip+0x2f6e]        # 3fc8 <__cxa_finalize>
    105a:	nop    WORD PTR [rax+rax*1+0x0]

Disassembly of section .plt.sec:

0000000000001060 <att_unpack_header@plt>:
    1060:	endbr64
    1064:	jmp    QWORD PTR [rip+0x2f96]        # 4000 <att_unpack_header+0x2da0>
    106a:	nop    WORD PTR [rax+rax*1+0x0]

0000000000001070 <att_crc16@plt>:
    1070:	endbr64
    1074:	jmp    QWORD PTR [rip+0x2f8e]        # 4008 <att_crc16+0x2ec8>
    107a:	nop    WORD PTR [rax+rax*1+0x0]

Disassembly of section .text:

0000000000001080 <att_crc16-0xc0>:
    1080:	lea    rdi,[rip+0x2f91]        # 4018 <att_classify+0x2cb8>
    1087:	lea    rax,[rip+0x2f8a]        # 4018 <att_classify+0x2cb8>
    108e:	cmp    rax,rdi
    1091:	je     10a8 <att_crc16@plt+0x38>
    1093:	mov    rax,QWORD PTR [rip+0x2f3e]        # 3fd8 <att_classify+0x2c78>
    109a:	test   rax,rax
    109d:	je     10a8 <att_crc16@plt+0x38>
    109f:	jmp    rax
    10a1:	nop    DWORD PTR [rax+0x0]
    10a8:	ret
    10a9:	nop    DWORD PTR [rax+0x0]
    10b0:	lea    rdi,[rip+0x2f61]        # 4018 <att_classify+0x2cb8>
    10b7:	lea    rsi,[rip+0x2f5a]        # 4018 <att_classify+0x2cb8>
    10be:	sub    rsi,rdi
    10c1:	mov    rax,rsi
    10c4:	shr    rsi,0x3f
    10c8:	sar    rax,0x3
    10cc:	add    rsi,rax
    10cf:	sar    rsi,1
    10d2:	je     10e8 <att_crc16@plt+0x78>
    10d4:	mov    rax,QWORD PTR [rip+0x2ef5]        # 3fd0 <att_classify+0x2c70>
    10db:	test   rax,rax
    10de:	je     10e8 <att_crc16@plt+0x78>
    10e0:	jmp    rax
    10e2:	nop    WORD PTR [rax+rax*1+0x0]
    10e8:	ret
    10e9:	nop    DWORD PTR [rax+0x0]
    10f0:	endbr64
    10f4:	cmp    BYTE PTR [rip+0x2f1d],0x0        # 4018 <att_classify+0x2cb8>
    10fb:	jne    1128 <att_crc16@plt+0xb8>
    10fd:	push   rbp
    10fe:	cmp    QWORD PTR [rip+0x2ec2],0x0        # 3fc8 <att_classify+0x2c68>
    1106:	mov    rbp,rsp
    1109:	je     1117 <att_crc16@plt+0xa7>
    110b:	mov    rdi,QWORD PTR [rip+0x2efe]        # 4010 <att_classify+0x2cb0>
    1112:	call   1050 <__cxa_finalize@plt>
    1117:	call   1080 <att_crc16@plt+0x10>
    111c:	mov    BYTE PTR [rip+0x2ef5],0x1        # 4018 <att_classify+0x2cb8>
    1123:	pop    rbp
    1124:	ret
    1125:	nop    DWORD PTR [rax]
    1128:	ret
    1129:	nop    DWORD PTR [rax+0x0]
    1130:	endbr64
    1134:	jmp    10b0 <att_crc16@plt+0x40>
    1139:	nop    DWORD PTR [rax+0x0]

0000000000001140 <att_crc16>:
    1140:	endbr64
    1144:	test   rdi,rdi
    1147:	je     1191 <att_crc16+0x51>
    1149:	test   rsi,rsi
    114c:	je     1191 <att_crc16+0x51>
    114e:	lea    r8,[rdi+rsi*1]
    1152:	mov    eax,0xffffffff
    1157:	nop    WORD PTR [rax+rax*1+0x0]
    1160:	movzx  edx,BYTE PTR [rdi]
    1163:	shl    edx,0x8
    1166:	xor    eax,edx
    1168:	mov    edx,0x8
    116d:	nop    DWORD PTR [rax]
    1170:	lea    ecx,[rax+rax*1]
    1173:	mov    esi,ecx
    1175:	xor    si,0x1021
    117a:	test   ax,ax
    117d:	mov    eax,ecx
    117f:	cmovs  eax,esi
    1182:	sub    edx,0x1
    1185:	jne    1170 <att_crc16+0x30>
    1187:	add    rdi,0x1
    118b:	cmp    r8,rdi
    118e:	jne    1160 <att_crc16+0x20>
    1190:	ret
    1191:	mov    eax,0xffffffff
    1196:	ret
    1197:	nop    WORD PTR [rax+rax*1+0x0]

00000000000011a0 <att_pack_header>:
    11a0:	endbr64
    11a4:	push   rbx
    11a5:	mov    rbx,rdi
    11a8:	test   rdi,rdi
    11ab:	je     1250 <att_pack_header+0xb0>
    11b1:	mov    edi,edx
    11b3:	mov    eax,ecx
    11b5:	mov    edx,r8d
    11b8:	mov    ecx,0x4146
    11bd:	mov    r9d,edi
    11c0:	movzx  r8d,al
    11c4:	mov    WORD PTR [rbx],cx
    11c7:	mov    ecx,edi
    11c9:	shr    r9d,0x18
    11cd:	shl    r8,0x8
    11d1:	movzx  edx,dl
    11d4:	mov    BYTE PTR [rbx+0xb],ah
    11d7:	movzx  r9d,r9b
    11db:	shr    ecx,0x10
    11de:	mov    BYTE PTR [rbx+0x2],0x1
    11e2:	or     r8,r9
    11e5:	movzx  ecx,cl
    11e8:	shl    r8,0x8
    11ec:	or     r8,rcx
    11ef:	mov    ecx,edi
    11f1:	movzx  edi,dil
    11f5:	movzx  ecx,ch
    11f8:	shl    r8,0x8
    11fc:	or     r8,rcx
    11ff:	mov    ecx,esi
    1201:	movzx  esi,sil
    1205:	shl    r8,0x8
    1209:	movzx  ecx,ch
    120c:	or     r8,rdi
    120f:	mov    rdi,rbx
    1212:	shl    r8,0x8
    1216:	or     r8,rcx
    1219:	shl    r8,0x8
    121d:	or     r8,rsi
    1220:	mov    esi,0xe
    1225:	shl    r8,0x8
    1229:	or     r8,rdx
    122c:	mov    edx,eax
    122e:	shr    eax,0x18
    1231:	shr    edx,0x10
    1234:	mov    QWORD PTR [rbx+0x3],r8
    1238:	mov    BYTE PTR [rbx+0xc],dl
    123b:	mov    BYTE PTR [rbx+0xd],al
    123e:	call   1070 <att_crc16@plt>
    1243:	mov    WORD PTR [rbx+0xe],ax
    1247:	mov    eax,0x10
    124c:	pop    rbx
    124d:	ret
    124e:	xchg   ax,ax
    1250:	mov    eax,0xffffffff
    1255:	pop    rbx
    1256:	ret
    1257:	nop    WORD PTR [rax+rax*1+0x0]

0000000000001260 <att_unpack_header>:
    1260:	endbr64
    1264:	test   rdi,rdi
    1267:	je     1317 <att_unpack_header+0xb7>
    126d:	push   r15
    126f:	push   r14
    1271:	push   r13
    1273:	push   r12
    1275:	push   rbp
    1276:	push   rbx
    1277:	mov    rbx,rdi
    127a:	sub    rsp,0x8
    127e:	cmp    WORD PTR [rdi],0x4146
    1283:	jne    1300 <att_unpack_header+0xa0>
    1285:	cmp    BYTE PTR [rdi+0x2],0x1
    1289:	jne    12f0 <att_unpack_header+0x90>
    128b:	movzx  r15d,WORD PTR [rdi+0xe]
    1290:	mov    r14,rsi
    1293:	mov    esi,0xe
    1298:	mov    r13,rdx
    129b:	mov    rbp,rcx
    129e:	mov    r12,r8
    12a1:	call   1070 <att_crc16@plt>
    12a6:	cmp    ax,r15w
    12aa:	jne    1310 <att_unpack_header+0xb0>
    12ac:	test   r12,r12
    12af:	je     12b9 <att_unpack_header+0x59>
    12b1:	movzx  eax,BYTE PTR [rbx+0x3]
    12b5:	mov    BYTE PTR [r12],al
    12b9:	test   r14,r14
    12bc:	je     12c6 <att_unpack_header+0x66>
    12be:	movzx  eax,WORD PTR [rbx+0x4]
    12c2:	mov    WORD PTR [r14],ax
    12c6:	test   r13,r13
    12c9:	je     12d2 <att_unpack_header+0x72>
    12cb:	mov    eax,DWORD PTR [rbx+0x6]
    12ce:	mov    DWORD PTR [r13+0x0],eax
    12d2:	test   rbp,rbp
    12d5:	je     12dd <att_unpack_header+0x7d>
    12d7:	mov    eax,DWORD PTR [rbx+0xa]
    12da:	mov    DWORD PTR [rbp+0x0],eax
    12dd:	xor    eax,eax
    12df:	add    rsp,0x8
    12e3:	pop    rbx
    12e4:	pop    rbp
    12e5:	pop    r12
    12e7:	pop    r13
    12e9:	pop    r14
    12eb:	pop    r15
    12ed:	ret
    12ee:	xchg   ax,ax
    12f0:	mov    eax,0xfffffffd
    12f5:	jmp    12df <att_unpack_header+0x7f>
    12f7:	nop    WORD PTR [rax+rax*1+0x0]
    1300:	mov    eax,0xfffffffe
    1305:	jmp    12df <att_unpack_header+0x7f>
    1307:	nop    WORD PTR [rax+rax*1+0x0]
    1310:	mov    eax,0xfffffffc
    1315:	jmp    12df <att_unpack_header+0x7f>
    1317:	mov    eax,0xffffffff
    131c:	ret
    131d:	nop    DWORD PTR [rax]

0000000000001320 <att_unpack_header_ex>:
    1320:	endbr64
    1324:	mov    rax,rdx
    1327:	mov    rdx,rcx
    132a:	mov    rcx,r8
    132d:	mov    r8,r9
    1330:	test   rdi,rdi
    1333:	je     134e <att_unpack_header_ex+0x2e>
    1335:	cmp    rsi,0xf
    1339:	jbe    1348 <att_unpack_header_ex+0x28>
    133b:	mov    rsi,rax
    133e:	jmp    1060 <att_unpack_header@plt>
    1343:	nop    DWORD PTR [rax+rax*1+0x0]
    1348:	mov    eax,0xfffffffb
    134d:	ret
    134e:	mov    eax,0xffffffff
    1353:	ret
    1354:	data16 cs nop WORD PTR [rax+rax*1+0x0]
    135f:	nop

0000000000001360 <att_classify>:
    1360:	endbr64
    1364:	mov    eax,edi
    1366:	test   esi,esi
    1368:	je     1390 <att_classify+0x30>
    136a:	add    r8d,edx
    136d:	cmp    edi,r8d
    1370:	jle    13a8 <att_classify+0x48>
    1372:	sub    eax,edx
    1374:	mov    edx,0x1
    1379:	mov    esi,eax
    137b:	test   r9,r9
    137e:	je     1383 <att_classify+0x23>
    1380:	mov    DWORD PTR [r9],esi
    1383:	mov    eax,edx
    1385:	ret
    1386:	cs nop WORD PTR [rax+rax*1+0x0]
    1390:	mov    edx,0x3
    1395:	cmp    edi,ecx
    1397:	jge    137b <att_classify+0x1b>
    1399:	sub    ecx,edi
    139b:	mov    edx,0x2
    13a0:	mov    esi,ecx
    13a2:	jmp    137b <att_classify+0x1b>
    13a4:	nop    DWORD PTR [rax+0x0]
    13a8:	xor    edx,edx
    13aa:	xor    esi,esi
    13ac:	jmp    137b <att_classify+0x1b>

Disassembly of section .fini:

00000000000013b0 <.fini>:
    13b0:	endbr64
    13b4:	sub    rsp,0x8
    13b8:	add    rsp,0x8
    13bc:	ret
