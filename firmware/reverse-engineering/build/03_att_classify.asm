0000000000001360 <att_classify>:
    1360:	f3 0f 1e fa          	endbr64
    1364:	89 f8                	mov    eax,edi
    1366:	85 f6                	test   esi,esi
    1368:	74 26                	je     1390 <att_classify+0x30>
    136a:	41 01 d0             	add    r8d,edx
    136d:	44 39 c7             	cmp    edi,r8d
    1370:	7e 36                	jle    13a8 <att_classify+0x48>
    1372:	29 d0                	sub    eax,edx
    1374:	ba 01 00 00 00       	mov    edx,0x1
    1379:	89 c6                	mov    esi,eax
    137b:	4d 85 c9             	test   r9,r9
    137e:	74 03                	je     1383 <att_classify+0x23>
    1380:	41 89 31             	mov    DWORD PTR [r9],esi
    1383:	89 d0                	mov    eax,edx
    1385:	c3                   	ret
    1386:	66 2e 0f 1f 84 00 00 	cs nop WORD PTR [rax+rax*1+0x0]
    138d:	00 00 00 
    1390:	ba 03 00 00 00       	mov    edx,0x3
    1395:	39 cf                	cmp    edi,ecx
    1397:	7d e2                	jge    137b <att_classify+0x1b>
    1399:	29 f9                	sub    ecx,edi
    139b:	ba 02 00 00 00       	mov    edx,0x2
    13a0:	89 ce                	mov    esi,ecx
    13a2:	eb d7                	jmp    137b <att_classify+0x1b>
    13a4:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
    13a8:	31 d2                	xor    edx,edx
    13aa:	31 f6                	xor    esi,esi
    13ac:	eb cd                	jmp    137b <att_classify+0x1b>
