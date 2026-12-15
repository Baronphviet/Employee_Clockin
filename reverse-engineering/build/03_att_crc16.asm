0000000000001140 <att_crc16>:
    1140:	f3 0f 1e fa          	endbr64
    1144:	48 85 ff             	test   rdi,rdi
    1147:	74 48                	je     1191 <att_crc16+0x51>
    1149:	48 85 f6             	test   rsi,rsi
    114c:	74 43                	je     1191 <att_crc16+0x51>
    114e:	4c 8d 04 37          	lea    r8,[rdi+rsi*1]
    1152:	b8 ff ff ff ff       	mov    eax,0xffffffff
    1157:	66 0f 1f 84 00 00 00 	nop    WORD PTR [rax+rax*1+0x0]
    115e:	00 00 
    1160:	0f b6 17             	movzx  edx,BYTE PTR [rdi]
    1163:	c1 e2 08             	shl    edx,0x8
    1166:	31 d0                	xor    eax,edx
    1168:	ba 08 00 00 00       	mov    edx,0x8
    116d:	0f 1f 00             	nop    DWORD PTR [rax]
    1170:	8d 0c 00             	lea    ecx,[rax+rax*1]
    1173:	89 ce                	mov    esi,ecx
    1175:	66 81 f6 21 10       	xor    si,0x1021
    117a:	66 85 c0             	test   ax,ax
    117d:	89 c8                	mov    eax,ecx
    117f:	0f 48 c6             	cmovs  eax,esi
    1182:	83 ea 01             	sub    edx,0x1
    1185:	75 e9                	jne    1170 <att_crc16+0x30>
    1187:	48 83 c7 01          	add    rdi,0x1
    118b:	49 39 f8             	cmp    r8,rdi
    118e:	75 d0                	jne    1160 <att_crc16+0x20>
    1190:	c3                   	ret
    1191:	b8 ff ff ff ff       	mov    eax,0xffffffff
    1196:	c3                   	ret
