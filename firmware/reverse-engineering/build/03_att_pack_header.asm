00000000000011a0 <att_pack_header>:
    11a0:	f3 0f 1e fa          	endbr64
    11a4:	53                   	push   rbx
    11a5:	48 89 fb             	mov    rbx,rdi
    11a8:	48 85 ff             	test   rdi,rdi
    11ab:	0f 84 9f 00 00 00    	je     1250 <att_pack_header+0xb0>
    11b1:	89 d7                	mov    edi,edx
    11b3:	89 c8                	mov    eax,ecx
    11b5:	44 89 c2             	mov    edx,r8d
    11b8:	b9 46 41 00 00       	mov    ecx,0x4146
    11bd:	41 89 f9             	mov    r9d,edi
    11c0:	44 0f b6 c0          	movzx  r8d,al
    11c4:	66 89 0b             	mov    WORD PTR [rbx],cx
    11c7:	89 f9                	mov    ecx,edi
    11c9:	41 c1 e9 18          	shr    r9d,0x18
    11cd:	49 c1 e0 08          	shl    r8,0x8
    11d1:	0f b6 d2             	movzx  edx,dl
    11d4:	88 63 0b             	mov    BYTE PTR [rbx+0xb],ah
    11d7:	45 0f b6 c9          	movzx  r9d,r9b
    11db:	c1 e9 10             	shr    ecx,0x10
    11de:	c6 43 02 01          	mov    BYTE PTR [rbx+0x2],0x1
    11e2:	4d 09 c8             	or     r8,r9
    11e5:	0f b6 c9             	movzx  ecx,cl
    11e8:	49 c1 e0 08          	shl    r8,0x8
    11ec:	49 09 c8             	or     r8,rcx
    11ef:	89 f9                	mov    ecx,edi
    11f1:	40 0f b6 ff          	movzx  edi,dil
    11f5:	0f b6 cd             	movzx  ecx,ch
    11f8:	49 c1 e0 08          	shl    r8,0x8
    11fc:	49 09 c8             	or     r8,rcx
    11ff:	89 f1                	mov    ecx,esi
    1201:	40 0f b6 f6          	movzx  esi,sil
    1205:	49 c1 e0 08          	shl    r8,0x8
    1209:	0f b6 cd             	movzx  ecx,ch
    120c:	49 09 f8             	or     r8,rdi
    120f:	48 89 df             	mov    rdi,rbx
    1212:	49 c1 e0 08          	shl    r8,0x8
    1216:	49 09 c8             	or     r8,rcx
    1219:	49 c1 e0 08          	shl    r8,0x8
    121d:	49 09 f0             	or     r8,rsi
    1220:	be 0e 00 00 00       	mov    esi,0xe
    1225:	49 c1 e0 08          	shl    r8,0x8
    1229:	49 09 d0             	or     r8,rdx
    122c:	89 c2                	mov    edx,eax
    122e:	c1 e8 18             	shr    eax,0x18
    1231:	c1 ea 10             	shr    edx,0x10
    1234:	4c 89 43 03          	mov    QWORD PTR [rbx+0x3],r8
    1238:	88 53 0c             	mov    BYTE PTR [rbx+0xc],dl
    123b:	88 43 0d             	mov    BYTE PTR [rbx+0xd],al
    123e:	e8 2d fe ff ff       	call   1070 <att_crc16@plt>
    1243:	66 89 43 0e          	mov    WORD PTR [rbx+0xe],ax
    1247:	b8 10 00 00 00       	mov    eax,0x10
    124c:	5b                   	pop    rbx
    124d:	c3                   	ret
    124e:	66 90                	xchg   ax,ax
    1250:	b8 ff ff ff ff       	mov    eax,0xffffffff
    1255:	5b                   	pop    rbx
    1256:	c3                   	ret
