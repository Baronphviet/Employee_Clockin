0000000000001260 <att_unpack_header>:
    1260:	f3 0f 1e fa          	endbr64
    1264:	48 85 ff             	test   rdi,rdi
    1267:	0f 84 aa 00 00 00    	je     1317 <att_unpack_header+0xb7>
    126d:	41 57                	push   r15
    126f:	41 56                	push   r14
    1271:	41 55                	push   r13
    1273:	41 54                	push   r12
    1275:	55                   	push   rbp
    1276:	53                   	push   rbx
    1277:	48 89 fb             	mov    rbx,rdi
    127a:	48 83 ec 08          	sub    rsp,0x8
    127e:	66 81 3f 46 41       	cmp    WORD PTR [rdi],0x4146
    1283:	75 7b                	jne    1300 <att_unpack_header+0xa0>
    1285:	80 7f 02 01          	cmp    BYTE PTR [rdi+0x2],0x1
    1289:	75 65                	jne    12f0 <att_unpack_header+0x90>
    128b:	44 0f b7 7f 0e       	movzx  r15d,WORD PTR [rdi+0xe]
    1290:	49 89 f6             	mov    r14,rsi
    1293:	be 0e 00 00 00       	mov    esi,0xe
    1298:	49 89 d5             	mov    r13,rdx
    129b:	48 89 cd             	mov    rbp,rcx
    129e:	4d 89 c4             	mov    r12,r8
    12a1:	e8 ca fd ff ff       	call   1070 <att_crc16@plt>
    12a6:	66 44 39 f8          	cmp    ax,r15w
    12aa:	75 64                	jne    1310 <att_unpack_header+0xb0>
    12ac:	4d 85 e4             	test   r12,r12
    12af:	74 08                	je     12b9 <att_unpack_header+0x59>
    12b1:	0f b6 43 03          	movzx  eax,BYTE PTR [rbx+0x3]
    12b5:	41 88 04 24          	mov    BYTE PTR [r12],al
    12b9:	4d 85 f6             	test   r14,r14
    12bc:	74 08                	je     12c6 <att_unpack_header+0x66>
    12be:	0f b7 43 04          	movzx  eax,WORD PTR [rbx+0x4]
    12c2:	66 41 89 06          	mov    WORD PTR [r14],ax
    12c6:	4d 85 ed             	test   r13,r13
    12c9:	74 07                	je     12d2 <att_unpack_header+0x72>
    12cb:	8b 43 06             	mov    eax,DWORD PTR [rbx+0x6]
    12ce:	41 89 45 00          	mov    DWORD PTR [r13+0x0],eax
    12d2:	48 85 ed             	test   rbp,rbp
    12d5:	74 06                	je     12dd <att_unpack_header+0x7d>
    12d7:	8b 43 0a             	mov    eax,DWORD PTR [rbx+0xa]
    12da:	89 45 00             	mov    DWORD PTR [rbp+0x0],eax
    12dd:	31 c0                	xor    eax,eax
    12df:	48 83 c4 08          	add    rsp,0x8
    12e3:	5b                   	pop    rbx
    12e4:	5d                   	pop    rbp
    12e5:	41 5c                	pop    r12
    12e7:	41 5d                	pop    r13
    12e9:	41 5e                	pop    r14
    12eb:	41 5f                	pop    r15
    12ed:	c3                   	ret
    12ee:	66 90                	xchg   ax,ax
    12f0:	b8 fd ff ff ff       	mov    eax,0xfffffffd
    12f5:	eb e8                	jmp    12df <att_unpack_header+0x7f>
    12f7:	66 0f 1f 84 00 00 00 	nop    WORD PTR [rax+rax*1+0x0]
    12fe:	00 00 
    1300:	b8 fe ff ff ff       	mov    eax,0xfffffffe
    1305:	eb d8                	jmp    12df <att_unpack_header+0x7f>
    1307:	66 0f 1f 84 00 00 00 	nop    WORD PTR [rax+rax*1+0x0]
    130e:	00 00 
    1310:	b8 fc ff ff ff       	mov    eax,0xfffffffc
    1315:	eb c8                	jmp    12df <att_unpack_header+0x7f>
    1317:	b8 ff ff ff ff       	mov    eax,0xffffffff
    131c:	c3                   	ret
