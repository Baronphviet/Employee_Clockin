0000000000001320 <att_unpack_header_ex>:
    1320:	f3 0f 1e fa          	endbr64
    1324:	48 89 d0             	mov    rax,rdx
    1327:	48 89 ca             	mov    rdx,rcx
    132a:	4c 89 c1             	mov    rcx,r8
    132d:	4d 89 c8             	mov    r8,r9
    1330:	48 85 ff             	test   rdi,rdi
    1333:	74 19                	je     134e <att_unpack_header_ex+0x2e>
    1335:	48 83 fe 0f          	cmp    rsi,0xf
    1339:	76 0d                	jbe    1348 <att_unpack_header_ex+0x28>
    133b:	48 89 c6             	mov    rsi,rax
    133e:	e9 1d fd ff ff       	jmp    1060 <att_unpack_header@plt>
    1343:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
    1348:	b8 fb ff ff ff       	mov    eax,0xfffffffb
    134d:	c3                   	ret
    134e:	b8 ff ff ff ff       	mov    eax,0xffffffff
    1353:	c3                   	ret
