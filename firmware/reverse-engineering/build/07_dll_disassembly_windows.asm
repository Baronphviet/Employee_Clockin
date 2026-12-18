
build/attcodec.dll:     file format pei-x86-64


Disassembly of section .text:

0000000337c91000 <.text>:
   337c91000:	48 8d 0d f9 5f 00 00 	lea    rcx,[rip+0x5ff9]        # 337c97000 <_head_lib64_libkernel32_a-0x2000>
   337c91007:	e9 a4 14 00 00       	jmp    337c924b0 <.text+0x14b0>
   337c9100c:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
   337c91010:	55                   	push   rbp
   337c91011:	41 56                	push   r14
   337c91013:	41 55                	push   r13
   337c91015:	41 54                	push   r12
   337c91017:	57                   	push   rdi
   337c91018:	56                   	push   rsi
   337c91019:	53                   	push   rbx
   337c9101a:	48 83 ec 20          	sub    rsp,0x20
   337c9101e:	48 8d 6c 24 20       	lea    rbp,[rsp+0x20]
   337c91023:	48 89 cf             	mov    rdi,rcx
   337c91026:	4d 89 c4             	mov    r12,r8
   337c91029:	85 d2                	test   edx,edx
   337c9102b:	0f 85 7f 00 00 00    	jne    337c910b0 <.text+0xb0>
   337c91031:	8b 05 e1 5f 00 00    	mov    eax,DWORD PTR [rip+0x5fe1]        # 337c97018 <_head_lib64_libkernel32_a-0x1fe8>
   337c91037:	85 c0                	test   eax,eax
   337c91039:	7e 5e                	jle    337c91099 <.text+0x99>
   337c9103b:	83 e8 01             	sub    eax,0x1
   337c9103e:	48 8b 1d fb 31 00 00 	mov    rbx,QWORD PTR [rip+0x31fb]        # 337c94240 <_head_lib64_libkernel32_a-0x4dc0>
   337c91045:	45 31 e4             	xor    r12d,r12d
   337c91048:	bf 01 00 00 00       	mov    edi,0x1
   337c9104d:	89 05 c5 5f 00 00    	mov    DWORD PTR [rip+0x5fc5],eax        # 337c97018 <_head_lib64_libkernel32_a-0x1fe8>
   337c91053:	4c 8b 2d ce 80 00 00 	mov    r13,QWORD PTR [rip+0x80ce]        # 337c99128 <__imp_Sleep>
   337c9105a:	eb 0c                	jmp    337c91068 <.text+0x68>
   337c9105c:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
   337c91060:	b9 e8 03 00 00       	mov    ecx,0x3e8
   337c91065:	41 ff d5             	call   r13
   337c91068:	4c 89 e0             	mov    rax,r12
   337c9106b:	f0 48 0f b1 3b       	lock cmpxchg QWORD PTR [rbx],rdi
   337c91070:	48 89 c6             	mov    rsi,rax
   337c91073:	48 85 c0             	test   rax,rax
   337c91076:	75 e8                	jne    337c91060 <.text+0x60>
   337c91078:	48 8b 3d d1 31 00 00 	mov    rdi,QWORD PTR [rip+0x31d1]        # 337c94250 <_head_lib64_libkernel32_a-0x4db0>
   337c9107f:	8b 07                	mov    eax,DWORD PTR [rdi]
   337c91081:	83 f8 02             	cmp    eax,0x2
   337c91084:	0f 84 c6 00 00 00    	je     337c91150 <.text+0x150>
   337c9108a:	b9 1f 00 00 00       	mov    ecx,0x1f
   337c9108f:	e8 94 15 00 00       	call   337c92628 <.text+0x1628>
   337c91094:	ba 01 00 00 00       	mov    edx,0x1
   337c91099:	89 d0                	mov    eax,edx
   337c9109b:	48 83 c4 20          	add    rsp,0x20
   337c9109f:	5b                   	pop    rbx
   337c910a0:	5e                   	pop    rsi
   337c910a1:	5f                   	pop    rdi
   337c910a2:	41 5c                	pop    r12
   337c910a4:	41 5d                	pop    r13
   337c910a6:	41 5e                	pop    r14
   337c910a8:	5d                   	pop    rbp
   337c910a9:	c3                   	ret
   337c910aa:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c910b0:	83 fa 01             	cmp    edx,0x1
   337c910b3:	75 df                	jne    337c91094 <.text+0x94>
   337c910b5:	65 48 8b 04 25 30 00 	mov    rax,QWORD PTR gs:0x30
   337c910bc:	00 00 
   337c910be:	48 8b 1d 7b 31 00 00 	mov    rbx,QWORD PTR [rip+0x317b]        # 337c94240 <_head_lib64_libkernel32_a-0x4dc0>
   337c910c5:	48 8b 70 08          	mov    rsi,QWORD PTR [rax+0x8]
   337c910c9:	45 31 ed             	xor    r13d,r13d
   337c910cc:	4c 8b 35 55 80 00 00 	mov    r14,QWORD PTR [rip+0x8055]        # 337c99128 <__imp_Sleep>
   337c910d3:	eb 14                	jmp    337c910e9 <.text+0xe9>
   337c910d5:	0f 1f 00             	nop    DWORD PTR [rax]
   337c910d8:	48 39 c6             	cmp    rsi,rax
   337c910db:	0f 84 8f 00 00 00    	je     337c91170 <.text+0x170>
   337c910e1:	b9 e8 03 00 00       	mov    ecx,0x3e8
   337c910e6:	41 ff d6             	call   r14
   337c910e9:	4c 89 e8             	mov    rax,r13
   337c910ec:	f0 48 0f b1 33       	lock cmpxchg QWORD PTR [rbx],rsi
   337c910f1:	48 85 c0             	test   rax,rax
   337c910f4:	75 e2                	jne    337c910d8 <.text+0xd8>
   337c910f6:	45 31 ed             	xor    r13d,r13d
   337c910f9:	48 8b 35 50 31 00 00 	mov    rsi,QWORD PTR [rip+0x3150]        # 337c94250 <_head_lib64_libkernel32_a-0x4db0>
   337c91100:	8b 06                	mov    eax,DWORD PTR [rsi]
   337c91102:	83 f8 01             	cmp    eax,0x1
   337c91105:	0f 84 c5 00 00 00    	je     337c911d0 <.text+0x1d0>
   337c9110b:	8b 06                	mov    eax,DWORD PTR [rsi]
   337c9110d:	85 c0                	test   eax,eax
   337c9110f:	74 7f                	je     337c91190 <.text+0x190>
   337c91111:	8b 06                	mov    eax,DWORD PTR [rsi]
   337c91113:	83 f8 01             	cmp    eax,0x1
   337c91116:	0f 84 94 00 00 00    	je     337c911b0 <.text+0x1b0>
   337c9111c:	45 85 ed             	test   r13d,r13d
   337c9111f:	74 5f                	je     337c91180 <.text+0x180>
   337c91121:	48 8b 05 d8 30 00 00 	mov    rax,QWORD PTR [rip+0x30d8]        # 337c94200 <_head_lib64_libkernel32_a-0x4e00>
   337c91128:	48 8b 00             	mov    rax,QWORD PTR [rax]
   337c9112b:	48 85 c0             	test   rax,rax
   337c9112e:	74 0d                	je     337c9113d <.text+0x13d>
   337c91130:	4d 89 e0             	mov    r8,r12
   337c91133:	ba 02 00 00 00       	mov    edx,0x2
   337c91138:	48 89 f9             	mov    rcx,rdi
   337c9113b:	ff d0                	call   rax
   337c9113d:	83 05 d4 5e 00 00 01 	add    DWORD PTR [rip+0x5ed4],0x1        # 337c97018 <_head_lib64_libkernel32_a-0x1fe8>
   337c91144:	ba 01 00 00 00       	mov    edx,0x1
   337c91149:	e9 4b ff ff ff       	jmp    337c91099 <.text+0x99>
   337c9114e:	66 90                	xchg   ax,ax
   337c91150:	48 8d 0d a9 5e 00 00 	lea    rcx,[rip+0x5ea9]        # 337c97000 <_head_lib64_libkernel32_a-0x2000>
   337c91157:	e8 54 14 00 00       	call   337c925b0 <.text+0x15b0>
   337c9115c:	c7 07 00 00 00 00    	mov    DWORD PTR [rdi],0x0
   337c91162:	48 87 33             	xchg   QWORD PTR [rbx],rsi
   337c91165:	e9 2a ff ff ff       	jmp    337c91094 <.text+0x94>
   337c9116a:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c91170:	41 bd 01 00 00 00    	mov    r13d,0x1
   337c91176:	eb 81                	jmp    337c910f9 <.text+0xf9>
   337c91178:	0f 1f 84 00 00 00 00 	nop    DWORD PTR [rax+rax*1+0x0]
   337c9117f:	00 
   337c91180:	31 c0                	xor    eax,eax
   337c91182:	48 87 03             	xchg   QWORD PTR [rbx],rax
   337c91185:	eb 9a                	jmp    337c91121 <.text+0x121>
   337c91187:	66 0f 1f 84 00 00 00 	nop    WORD PTR [rax+rax*1+0x0]
   337c9118e:	00 00 
   337c91190:	48 8b 15 f9 30 00 00 	mov    rdx,QWORD PTR [rip+0x30f9]        # 337c94290 <_head_lib64_libkernel32_a-0x4d70>
   337c91197:	48 8b 0d e2 30 00 00 	mov    rcx,QWORD PTR [rip+0x30e2]        # 337c94280 <_head_lib64_libkernel32_a-0x4d80>
   337c9119e:	c7 06 01 00 00 00    	mov    DWORD PTR [rsi],0x1
   337c911a4:	e8 87 14 00 00       	call   337c92630 <.text+0x1630>
   337c911a9:	e9 63 ff ff ff       	jmp    337c91111 <.text+0x111>
   337c911ae:	66 90                	xchg   ax,ax
   337c911b0:	48 8b 15 b9 30 00 00 	mov    rdx,QWORD PTR [rip+0x30b9]        # 337c94270 <_head_lib64_libkernel32_a-0x4d90>
   337c911b7:	48 8b 0d a2 30 00 00 	mov    rcx,QWORD PTR [rip+0x30a2]        # 337c94260 <_head_lib64_libkernel32_a-0x4da0>
   337c911be:	e8 6d 14 00 00       	call   337c92630 <.text+0x1630>
   337c911c3:	c7 06 02 00 00 00    	mov    DWORD PTR [rsi],0x2
   337c911c9:	e9 4e ff ff ff       	jmp    337c9111c <.text+0x11c>
   337c911ce:	66 90                	xchg   ax,ax
   337c911d0:	b9 1f 00 00 00       	mov    ecx,0x1f
   337c911d5:	e8 4e 14 00 00       	call   337c92628 <.text+0x1628>
   337c911da:	e9 32 ff ff ff       	jmp    337c91111 <.text+0x111>
   337c911df:	90                   	nop
   337c911e0:	55                   	push   rbp
   337c911e1:	41 55                	push   r13
   337c911e3:	41 54                	push   r12
   337c911e5:	57                   	push   rdi
   337c911e6:	56                   	push   rsi
   337c911e7:	53                   	push   rbx
   337c911e8:	48 83 ec 28          	sub    rsp,0x28
   337c911ec:	48 8d 6c 24 20       	lea    rbp,[rsp+0x20]
   337c911f1:	4c 8b 25 38 30 00 00 	mov    r12,QWORD PTR [rip+0x3038]        # 337c94230 <_head_lib64_libkernel32_a-0x4dd0>
   337c911f8:	48 89 ce             	mov    rsi,rcx
   337c911fb:	41 89 14 24          	mov    DWORD PTR [r12],edx
   337c911ff:	89 d3                	mov    ebx,edx
   337c91201:	4c 89 c7             	mov    rdi,r8
   337c91204:	85 d2                	test   edx,edx
   337c91206:	75 60                	jne    337c91268 <.text+0x268>
   337c91208:	8b 05 0a 5e 00 00    	mov    eax,DWORD PTR [rip+0x5e0a]        # 337c97018 <_head_lib64_libkernel32_a-0x1fe8>
   337c9120e:	85 c0                	test   eax,eax
   337c91210:	74 36                	je     337c91248 <.text+0x248>
   337c91212:	e8 f9 07 00 00       	call   337c91a10 <.text+0xa10>
   337c91217:	49 89 f8             	mov    r8,rdi
   337c9121a:	31 d2                	xor    edx,edx
   337c9121c:	48 89 f1             	mov    rcx,rsi
   337c9121f:	e8 4c 12 00 00       	call   337c92470 <.text+0x1470>
   337c91224:	49 89 f8             	mov    r8,rdi
   337c91227:	89 da                	mov    edx,ebx
   337c91229:	48 89 f1             	mov    rcx,rsi
   337c9122c:	e8 2f 12 00 00       	call   337c92460 <.text+0x1460>
   337c91231:	49 89 f8             	mov    r8,rdi
   337c91234:	89 da                	mov    edx,ebx
   337c91236:	48 89 f1             	mov    rcx,rsi
   337c91239:	41 89 c5             	mov    r13d,eax
   337c9123c:	e8 cf fd ff ff       	call   337c91010 <.text+0x10>
   337c91241:	85 c0                	test   eax,eax
   337c91243:	75 06                	jne    337c9124b <.text+0x24b>
   337c91245:	0f 1f 00             	nop    DWORD PTR [rax]
   337c91248:	45 31 ed             	xor    r13d,r13d
   337c9124b:	44 89 e8             	mov    eax,r13d
   337c9124e:	41 c7 04 24 ff ff ff 	mov    DWORD PTR [r12],0xffffffff
   337c91255:	ff 
   337c91256:	48 83 c4 28          	add    rsp,0x28
   337c9125a:	5b                   	pop    rbx
   337c9125b:	5e                   	pop    rsi
   337c9125c:	5f                   	pop    rdi
   337c9125d:	41 5c                	pop    r12
   337c9125f:	41 5d                	pop    r13
   337c91261:	5d                   	pop    rbp
   337c91262:	c3                   	ret
   337c91263:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
   337c91268:	e8 a3 07 00 00       	call   337c91a10 <.text+0xa10>
   337c9126d:	8d 43 ff             	lea    eax,[rbx-0x1]
   337c91270:	49 89 f8             	mov    r8,rdi
   337c91273:	89 da                	mov    edx,ebx
   337c91275:	48 89 f1             	mov    rcx,rsi
   337c91278:	83 f8 01             	cmp    eax,0x1
   337c9127b:	77 3b                	ja     337c912b8 <.text+0x2b8>
   337c9127d:	e8 8e fd ff ff       	call   337c91010 <.text+0x10>
   337c91282:	85 c0                	test   eax,eax
   337c91284:	74 c2                	je     337c91248 <.text+0x248>
   337c91286:	49 89 f8             	mov    r8,rdi
   337c91289:	89 da                	mov    edx,ebx
   337c9128b:	48 89 f1             	mov    rcx,rsi
   337c9128e:	e8 cd 11 00 00       	call   337c92460 <.text+0x1460>
   337c91293:	85 c0                	test   eax,eax
   337c91295:	74 39                	je     337c912d0 <.text+0x2d0>
   337c91297:	83 fb 01             	cmp    ebx,0x1
   337c9129a:	74 54                	je     337c912f0 <.text+0x2f0>
   337c9129c:	49 89 f8             	mov    r8,rdi
   337c9129f:	ba 02 00 00 00       	mov    edx,0x2
   337c912a4:	48 89 f1             	mov    rcx,rsi
   337c912a7:	e8 c4 11 00 00       	call   337c92470 <.text+0x1470>
   337c912ac:	41 89 c5             	mov    r13d,eax
   337c912af:	eb 9a                	jmp    337c9124b <.text+0x24b>
   337c912b1:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
   337c912b8:	e8 b3 11 00 00       	call   337c92470 <.text+0x1470>
   337c912bd:	41 89 c5             	mov    r13d,eax
   337c912c0:	83 fb 03             	cmp    ebx,0x3
   337c912c3:	75 86                	jne    337c9124b <.text+0x24b>
   337c912c5:	e9 5a ff ff ff       	jmp    337c91224 <.text+0x224>
   337c912ca:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c912d0:	83 fb 01             	cmp    ebx,0x1
   337c912d3:	0f 85 6f ff ff ff    	jne    337c91248 <.text+0x248>
   337c912d9:	49 89 f8             	mov    r8,rdi
   337c912dc:	31 d2                	xor    edx,edx
   337c912de:	48 89 f1             	mov    rcx,rsi
   337c912e1:	e8 2a fd ff ff       	call   337c91010 <.text+0x10>
   337c912e6:	e9 5d ff ff ff       	jmp    337c91248 <.text+0x248>
   337c912eb:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
   337c912f0:	e8 4b 04 00 00       	call   337c91740 <.text+0x740>
   337c912f5:	49 89 f8             	mov    r8,rdi
   337c912f8:	ba 01 00 00 00       	mov    edx,0x1
   337c912fd:	48 89 f1             	mov    rcx,rsi
   337c91300:	e8 6b 11 00 00       	call   337c92470 <.text+0x1470>
   337c91305:	41 89 c5             	mov    r13d,eax
   337c91308:	85 c0                	test   eax,eax
   337c9130a:	0f 85 3b ff ff ff    	jne    337c9124b <.text+0x24b>
   337c91310:	49 89 f8             	mov    r8,rdi
   337c91313:	31 d2                	xor    edx,edx
   337c91315:	48 89 f1             	mov    rcx,rsi
   337c91318:	e8 53 11 00 00       	call   337c92470 <.text+0x1470>
   337c9131d:	49 89 f8             	mov    r8,rdi
   337c91320:	31 d2                	xor    edx,edx
   337c91322:	48 89 f1             	mov    rcx,rsi
   337c91325:	e8 36 11 00 00       	call   337c92460 <.text+0x1460>
   337c9132a:	49 89 f8             	mov    r8,rdi
   337c9132d:	31 d2                	xor    edx,edx
   337c9132f:	48 89 f1             	mov    rcx,rsi
   337c91332:	e8 d9 fc ff ff       	call   337c91010 <.text+0x10>
   337c91337:	e9 0f ff ff ff       	jmp    337c9124b <.text+0x24b>
   337c9133c:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
   337c91340:	48 8b 05 d9 2e 00 00 	mov    rax,QWORD PTR [rip+0x2ed9]        # 337c94220 <_head_lib64_libkernel32_a-0x4de0>
   337c91347:	c7 00 00 00 00 00    	mov    DWORD PTR [rax],0x0
   337c9134d:	e9 8e fe ff ff       	jmp    337c911e0 <.text+0x1e0>
   337c91352:	66 66 2e 0f 1f 84 00 	data16 cs nop WORD PTR [rax+rax*1+0x0]
   337c91359:	00 00 00 00 
   337c9135d:	0f 1f 00             	nop    DWORD PTR [rax]
   337c91360:	48 89 ca             	mov    rdx,rcx
   337c91363:	48 8d 0d 96 5c 00 00 	lea    rcx,[rip+0x5c96]        # 337c97000 <_head_lib64_libkernel32_a-0x2000>
   337c9136a:	e9 61 11 00 00       	jmp    337c924d0 <.text+0x14d0>
   337c9136f:	90                   	nop
   337c91370:	48 8d 0d 09 00 00 00 	lea    rcx,[rip+0x9]        # 337c91380 <.text+0x380>
   337c91377:	e9 e4 ff ff ff       	jmp    337c91360 <.text+0x360>
   337c9137c:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
   337c91380:	c3                   	ret
   337c91381:	90                   	nop
   337c91382:	90                   	nop
   337c91383:	90                   	nop
   337c91384:	90                   	nop
   337c91385:	90                   	nop
   337c91386:	90                   	nop
   337c91387:	90                   	nop
   337c91388:	90                   	nop
   337c91389:	90                   	nop
   337c9138a:	90                   	nop
   337c9138b:	90                   	nop
   337c9138c:	90                   	nop
   337c9138d:	90                   	nop
   337c9138e:	90                   	nop
   337c9138f:	90                   	nop
   337c91390:	48 85 c9             	test   rcx,rcx
   337c91393:	74 49                	je     337c913de <.text+0x3de>
   337c91395:	48 85 d2             	test   rdx,rdx
   337c91398:	74 44                	je     337c913de <.text+0x3de>
   337c9139a:	4c 8d 14 11          	lea    r10,[rcx+rdx*1]
   337c9139e:	b8 ff ff ff ff       	mov    eax,0xffffffff
   337c913a3:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
   337c913a8:	0f b6 11             	movzx  edx,BYTE PTR [rcx]
   337c913ab:	c1 e2 08             	shl    edx,0x8
   337c913ae:	31 d0                	xor    eax,edx
   337c913b0:	ba 08 00 00 00       	mov    edx,0x8
   337c913b5:	0f 1f 00             	nop    DWORD PTR [rax]
   337c913b8:	44 8d 04 00          	lea    r8d,[rax+rax*1]
   337c913bc:	45 89 c1             	mov    r9d,r8d
   337c913bf:	66 41 81 f1 21 10    	xor    r9w,0x1021
   337c913c5:	66 85 c0             	test   ax,ax
   337c913c8:	44 89 c0             	mov    eax,r8d
   337c913cb:	41 0f 48 c1          	cmovs  eax,r9d
   337c913cf:	83 ea 01             	sub    edx,0x1
   337c913d2:	75 e4                	jne    337c913b8 <.text+0x3b8>
   337c913d4:	48 83 c1 01          	add    rcx,0x1
   337c913d8:	49 39 ca             	cmp    r10,rcx
   337c913db:	75 cb                	jne    337c913a8 <.text+0x3a8>
   337c913dd:	c3                   	ret
   337c913de:	b8 ff ff ff ff       	mov    eax,0xffffffff
   337c913e3:	c3                   	ret
   337c913e4:	66 66 2e 0f 1f 84 00 	data16 cs nop WORD PTR [rax+rax*1+0x0]
   337c913eb:	00 00 00 00 
   337c913ef:	90                   	nop
   337c913f0:	56                   	push   rsi
   337c913f1:	53                   	push   rbx
   337c913f2:	49 89 ca             	mov    r10,rcx
   337c913f5:	44 89 c3             	mov    ebx,r8d
   337c913f8:	89 d1                	mov    ecx,edx
   337c913fa:	44 89 ca             	mov    edx,r9d
   337c913fd:	44 8b 4c 24 38       	mov    r9d,DWORD PTR [rsp+0x38]
   337c91402:	4d 85 d2             	test   r10,r10
   337c91405:	0f 84 d5 00 00 00    	je     337c914e0 <.text+0x4e0>
   337c9140b:	b8 46 41 00 00       	mov    eax,0x4146
   337c91410:	41 89 db             	mov    r11d,ebx
   337c91413:	41 c1 e8 10          	shr    r8d,0x10
   337c91417:	0f b6 f7             	movzx  esi,bh
   337c9141a:	66 41 89 02          	mov    WORD PTR [r10],ax
   337c9141e:	41 c1 eb 18          	shr    r11d,0x18
   337c91422:	0f b6 c2             	movzx  eax,dl
   337c91425:	45 0f b6 c0          	movzx  r8d,r8b
   337c91429:	45 0f b6 db          	movzx  r11d,r11b
   337c9142d:	48 c1 e0 08          	shl    rax,0x8
   337c91431:	0f b6 db             	movzx  ebx,bl
   337c91434:	45 0f b6 c9          	movzx  r9d,r9b
   337c91438:	4c 09 d8             	or     rax,r11
   337c9143b:	41 c6 42 02 01       	mov    BYTE PTR [r10+0x2],0x1
   337c91440:	4d 8d 5a 0e          	lea    r11,[r10+0xe]
   337c91444:	48 c1 e0 08          	shl    rax,0x8
   337c91448:	4c 09 c0             	or     rax,r8
   337c9144b:	48 c1 e0 08          	shl    rax,0x8
   337c9144f:	48 09 f0             	or     rax,rsi
   337c91452:	0f b6 f5             	movzx  esi,ch
   337c91455:	0f b6 c9             	movzx  ecx,cl
   337c91458:	48 c1 e0 08          	shl    rax,0x8
   337c9145c:	48 09 d8             	or     rax,rbx
   337c9145f:	48 c1 e0 08          	shl    rax,0x8
   337c91463:	48 09 f0             	or     rax,rsi
   337c91466:	48 c1 e0 08          	shl    rax,0x8
   337c9146a:	48 09 c8             	or     rax,rcx
   337c9146d:	48 c1 e0 08          	shl    rax,0x8
   337c91471:	4c 09 c8             	or     rax,r9
   337c91474:	4d 89 d1             	mov    r9,r10
   337c91477:	49 89 42 03          	mov    QWORD PTR [r10+0x3],rax
   337c9147b:	0f b6 c6             	movzx  eax,dh
   337c9147e:	41 88 42 0b          	mov    BYTE PTR [r10+0xb],al
   337c91482:	89 d0                	mov    eax,edx
   337c91484:	c1 ea 18             	shr    edx,0x18
   337c91487:	41 88 52 0d          	mov    BYTE PTR [r10+0xd],dl
   337c9148b:	c1 e8 10             	shr    eax,0x10
   337c9148e:	41 88 42 0c          	mov    BYTE PTR [r10+0xc],al
   337c91492:	b8 ff ff ff ff       	mov    eax,0xffffffff
   337c91497:	66 0f 1f 84 00 00 00 	nop    WORD PTR [rax+rax*1+0x0]
   337c9149e:	00 00 
   337c914a0:	41 0f b6 11          	movzx  edx,BYTE PTR [r9]
   337c914a4:	c1 e2 08             	shl    edx,0x8
   337c914a7:	31 d0                	xor    eax,edx
   337c914a9:	ba 08 00 00 00       	mov    edx,0x8
   337c914ae:	66 90                	xchg   ax,ax
   337c914b0:	8d 0c 00             	lea    ecx,[rax+rax*1]
   337c914b3:	41 89 c8             	mov    r8d,ecx
   337c914b6:	66 41 81 f0 21 10    	xor    r8w,0x1021
   337c914bc:	66 85 c0             	test   ax,ax
   337c914bf:	89 c8                	mov    eax,ecx
   337c914c1:	41 0f 48 c0          	cmovs  eax,r8d
   337c914c5:	83 ea 01             	sub    edx,0x1
   337c914c8:	75 e6                	jne    337c914b0 <.text+0x4b0>
   337c914ca:	49 83 c1 01          	add    r9,0x1
   337c914ce:	4d 39 d9             	cmp    r9,r11
   337c914d1:	75 cd                	jne    337c914a0 <.text+0x4a0>
   337c914d3:	66 41 89 42 0e       	mov    WORD PTR [r10+0xe],ax
   337c914d8:	b8 10 00 00 00       	mov    eax,0x10
   337c914dd:	5b                   	pop    rbx
   337c914de:	5e                   	pop    rsi
   337c914df:	c3                   	ret
   337c914e0:	b8 ff ff ff ff       	mov    eax,0xffffffff
   337c914e5:	eb f6                	jmp    337c914dd <.text+0x4dd>
   337c914e7:	66 0f 1f 84 00 00 00 	nop    WORD PTR [rax+rax*1+0x0]
   337c914ee:	00 00 
   337c914f0:	41 54                	push   r12
   337c914f2:	55                   	push   rbp
   337c914f3:	57                   	push   rdi
   337c914f4:	56                   	push   rsi
   337c914f5:	53                   	push   rbx
   337c914f6:	48 8b 74 24 50       	mov    rsi,QWORD PTR [rsp+0x50]
   337c914fb:	48 89 cb             	mov    rbx,rcx
   337c914fe:	48 89 d7             	mov    rdi,rdx
   337c91501:	4c 89 c5             	mov    rbp,r8
   337c91504:	48 85 c9             	test   rcx,rcx
   337c91507:	0f 84 b7 00 00 00    	je     337c915c4 <.text+0x5c4>
   337c9150d:	66 81 39 46 41       	cmp    WORD PTR [rcx],0x4146
   337c91512:	0f 85 a5 00 00 00    	jne    337c915bd <.text+0x5bd>
   337c91518:	80 79 02 01          	cmp    BYTE PTR [rcx+0x2],0x1
   337c9151c:	0f 85 94 00 00 00    	jne    337c915b6 <.text+0x5b6>
   337c91522:	44 0f b7 61 0e       	movzx  r12d,WORD PTR [rcx+0xe]
   337c91527:	49 89 cb             	mov    r11,rcx
   337c9152a:	4c 8d 41 0e          	lea    r8,[rcx+0xe]
   337c9152e:	b8 ff ff ff ff       	mov    eax,0xffffffff
   337c91533:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
   337c91538:	41 0f b6 13          	movzx  edx,BYTE PTR [r11]
   337c9153c:	c1 e2 08             	shl    edx,0x8
   337c9153f:	31 d0                	xor    eax,edx
   337c91541:	ba 08 00 00 00       	mov    edx,0x8
   337c91546:	66 2e 0f 1f 84 00 00 	cs nop WORD PTR [rax+rax*1+0x0]
   337c9154d:	00 00 00 
   337c91550:	8d 0c 00             	lea    ecx,[rax+rax*1]
   337c91553:	41 89 ca             	mov    r10d,ecx
   337c91556:	66 41 81 f2 21 10    	xor    r10w,0x1021
   337c9155c:	66 85 c0             	test   ax,ax
   337c9155f:	89 c8                	mov    eax,ecx
   337c91561:	41 0f 48 c2          	cmovs  eax,r10d
   337c91565:	83 ea 01             	sub    edx,0x1
   337c91568:	75 e6                	jne    337c91550 <.text+0x550>
   337c9156a:	49 83 c3 01          	add    r11,0x1
   337c9156e:	4d 39 c3             	cmp    r11,r8
   337c91571:	75 c5                	jne    337c91538 <.text+0x538>
   337c91573:	66 41 39 c4          	cmp    r12w,ax
   337c91577:	75 36                	jne    337c915af <.text+0x5af>
   337c91579:	48 85 f6             	test   rsi,rsi
   337c9157c:	74 06                	je     337c91584 <.text+0x584>
   337c9157e:	0f b6 43 03          	movzx  eax,BYTE PTR [rbx+0x3]
   337c91582:	88 06                	mov    BYTE PTR [rsi],al
   337c91584:	48 85 ff             	test   rdi,rdi
   337c91587:	74 07                	je     337c91590 <.text+0x590>
   337c91589:	0f b7 43 04          	movzx  eax,WORD PTR [rbx+0x4]
   337c9158d:	66 89 07             	mov    WORD PTR [rdi],ax
   337c91590:	48 85 ed             	test   rbp,rbp
   337c91593:	74 06                	je     337c9159b <.text+0x59b>
   337c91595:	8b 43 06             	mov    eax,DWORD PTR [rbx+0x6]
   337c91598:	89 45 00             	mov    DWORD PTR [rbp+0x0],eax
   337c9159b:	4d 85 c9             	test   r9,r9
   337c9159e:	74 06                	je     337c915a6 <.text+0x5a6>
   337c915a0:	8b 43 0a             	mov    eax,DWORD PTR [rbx+0xa]
   337c915a3:	41 89 01             	mov    DWORD PTR [r9],eax
   337c915a6:	31 c0                	xor    eax,eax
   337c915a8:	5b                   	pop    rbx
   337c915a9:	5e                   	pop    rsi
   337c915aa:	5f                   	pop    rdi
   337c915ab:	5d                   	pop    rbp
   337c915ac:	41 5c                	pop    r12
   337c915ae:	c3                   	ret
   337c915af:	b8 fc ff ff ff       	mov    eax,0xfffffffc
   337c915b4:	eb f2                	jmp    337c915a8 <.text+0x5a8>
   337c915b6:	b8 fd ff ff ff       	mov    eax,0xfffffffd
   337c915bb:	eb eb                	jmp    337c915a8 <.text+0x5a8>
   337c915bd:	b8 fe ff ff ff       	mov    eax,0xfffffffe
   337c915c2:	eb e4                	jmp    337c915a8 <.text+0x5a8>
   337c915c4:	b8 ff ff ff ff       	mov    eax,0xffffffff
   337c915c9:	eb dd                	jmp    337c915a8 <.text+0x5a8>
   337c915cb:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
   337c915d0:	4c 8b 54 24 30       	mov    r10,QWORD PTR [rsp+0x30]
   337c915d5:	4c 89 c0             	mov    rax,r8
   337c915d8:	4d 89 c8             	mov    r8,r9
   337c915db:	4c 8b 4c 24 28       	mov    r9,QWORD PTR [rsp+0x28]
   337c915e0:	48 85 c9             	test   rcx,rcx
   337c915e3:	74 21                	je     337c91606 <.text+0x606>
   337c915e5:	48 83 fa 0f          	cmp    rdx,0xf
   337c915e9:	76 15                	jbe    337c91600 <.text+0x600>
   337c915eb:	48 89 c2             	mov    rdx,rax
   337c915ee:	4c 89 54 24 28       	mov    QWORD PTR [rsp+0x28],r10
   337c915f3:	e9 f8 fe ff ff       	jmp    337c914f0 <.text+0x4f0>
   337c915f8:	0f 1f 84 00 00 00 00 	nop    DWORD PTR [rax+rax*1+0x0]
   337c915ff:	00 
   337c91600:	b8 fb ff ff ff       	mov    eax,0xfffffffb
   337c91605:	c3                   	ret
   337c91606:	b8 ff ff ff ff       	mov    eax,0xffffffff
   337c9160b:	c3                   	ret
   337c9160c:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
   337c91610:	48 8b 44 24 30       	mov    rax,QWORD PTR [rsp+0x30]
   337c91615:	85 d2                	test   edx,edx
   337c91617:	74 27                	je     337c91640 <.text+0x640>
   337c91619:	8b 54 24 28          	mov    edx,DWORD PTR [rsp+0x28]
   337c9161d:	44 01 c2             	add    edx,r8d
   337c91620:	39 d1                	cmp    ecx,edx
   337c91622:	7e 3c                	jle    337c91660 <.text+0x660>
   337c91624:	44 29 c1             	sub    ecx,r8d
   337c91627:	41 b8 01 00 00 00    	mov    r8d,0x1
   337c9162d:	89 ca                	mov    edx,ecx
   337c9162f:	48 85 c0             	test   rax,rax
   337c91632:	74 02                	je     337c91636 <.text+0x636>
   337c91634:	89 10                	mov    DWORD PTR [rax],edx
   337c91636:	44 89 c0             	mov    eax,r8d
   337c91639:	c3                   	ret
   337c9163a:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c91640:	41 b8 03 00 00 00    	mov    r8d,0x3
   337c91646:	44 39 c9             	cmp    ecx,r9d
   337c91649:	7d e4                	jge    337c9162f <.text+0x62f>
   337c9164b:	44 89 ca             	mov    edx,r9d
   337c9164e:	41 b8 02 00 00 00    	mov    r8d,0x2
   337c91654:	29 ca                	sub    edx,ecx
   337c91656:	eb d7                	jmp    337c9162f <.text+0x62f>
   337c91658:	0f 1f 84 00 00 00 00 	nop    DWORD PTR [rax+rax*1+0x0]
   337c9165f:	00 
   337c91660:	45 31 c0             	xor    r8d,r8d
   337c91663:	31 d2                	xor    edx,edx
   337c91665:	eb c8                	jmp    337c9162f <.text+0x62f>
   337c91667:	90                   	nop
   337c91668:	90                   	nop
   337c91669:	90                   	nop
   337c9166a:	90                   	nop
   337c9166b:	90                   	nop
   337c9166c:	90                   	nop
   337c9166d:	90                   	nop
   337c9166e:	90                   	nop
   337c9166f:	90                   	nop
   337c91670:	55                   	push   rbp
   337c91671:	48 89 e5             	mov    rbp,rsp
   337c91674:	48 83 ec 20          	sub    rsp,0x20
   337c91678:	48 8b 05 91 19 00 00 	mov    rax,QWORD PTR [rip+0x1991]        # 337c93010 <_head_lib64_libkernel32_a-0x5ff0>
   337c9167f:	48 8b 00             	mov    rax,QWORD PTR [rax]
   337c91682:	48 85 c0             	test   rax,rax
   337c91685:	74 26                	je     337c916ad <.text+0x6ad>
   337c91687:	66 0f 1f 84 00 00 00 	nop    WORD PTR [rax+rax*1+0x0]
   337c9168e:	00 00 
   337c91690:	ff d0                	call   rax
   337c91692:	48 8b 05 77 19 00 00 	mov    rax,QWORD PTR [rip+0x1977]        # 337c93010 <_head_lib64_libkernel32_a-0x5ff0>
   337c91699:	48 8d 50 08          	lea    rdx,[rax+0x8]
   337c9169d:	48 8b 40 08          	mov    rax,QWORD PTR [rax+0x8]
   337c916a1:	48 89 15 68 19 00 00 	mov    QWORD PTR [rip+0x1968],rdx        # 337c93010 <_head_lib64_libkernel32_a-0x5ff0>
   337c916a8:	48 85 c0             	test   rax,rax
   337c916ab:	75 e3                	jne    337c91690 <.text+0x690>
   337c916ad:	48 83 c4 20          	add    rsp,0x20
   337c916b1:	5d                   	pop    rbp
   337c916b2:	c3                   	ret
   337c916b3:	66 66 2e 0f 1f 84 00 	data16 cs nop WORD PTR [rax+rax*1+0x0]
   337c916ba:	00 00 00 00 
   337c916be:	66 90                	xchg   ax,ax
   337c916c0:	55                   	push   rbp
   337c916c1:	56                   	push   rsi
   337c916c2:	53                   	push   rbx
   337c916c3:	48 83 ec 20          	sub    rsp,0x20
   337c916c7:	48 8d 6c 24 20       	lea    rbp,[rsp+0x20]
   337c916cc:	48 8b 15 fd 2a 00 00 	mov    rdx,QWORD PTR [rip+0x2afd]        # 337c941d0 <_head_lib64_libkernel32_a-0x4e30>
   337c916d3:	48 8b 02             	mov    rax,QWORD PTR [rdx]
   337c916d6:	89 c1                	mov    ecx,eax
   337c916d8:	83 f8 ff             	cmp    eax,0xffffffff
   337c916db:	74 43                	je     337c91720 <.text+0x720>
   337c916dd:	85 c9                	test   ecx,ecx
   337c916df:	74 22                	je     337c91703 <.text+0x703>
   337c916e1:	89 c8                	mov    eax,ecx
   337c916e3:	83 e9 01             	sub    ecx,0x1
   337c916e6:	48 8d 1c c2          	lea    rbx,[rdx+rax*8]
   337c916ea:	48 29 c8             	sub    rax,rcx
   337c916ed:	48 8d 74 c2 f8       	lea    rsi,[rdx+rax*8-0x8]
   337c916f2:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c916f8:	ff 13                	call   QWORD PTR [rbx]
   337c916fa:	48 83 eb 08          	sub    rbx,0x8
   337c916fe:	48 39 f3             	cmp    rbx,rsi
   337c91701:	75 f5                	jne    337c916f8 <.text+0x6f8>
   337c91703:	48 8d 0d 66 ff ff ff 	lea    rcx,[rip+0xffffffffffffff66]        # 337c91670 <.text+0x670>
   337c9170a:	48 83 c4 20          	add    rsp,0x20
   337c9170e:	5b                   	pop    rbx
   337c9170f:	5e                   	pop    rsi
   337c91710:	5d                   	pop    rbp
   337c91711:	e9 4a fc ff ff       	jmp    337c91360 <.text+0x360>
   337c91716:	66 2e 0f 1f 84 00 00 	cs nop WORD PTR [rax+rax*1+0x0]
   337c9171d:	00 00 00 
   337c91720:	31 c0                	xor    eax,eax
   337c91722:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c91728:	44 8d 40 01          	lea    r8d,[rax+0x1]
   337c9172c:	89 c1                	mov    ecx,eax
   337c9172e:	4a 83 3c c2 00       	cmp    QWORD PTR [rdx+r8*8],0x0
   337c91733:	4c 89 c0             	mov    rax,r8
   337c91736:	75 f0                	jne    337c91728 <.text+0x728>
   337c91738:	eb a3                	jmp    337c916dd <.text+0x6dd>
   337c9173a:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c91740:	8b 05 da 58 00 00    	mov    eax,DWORD PTR [rip+0x58da]        # 337c97020 <_head_lib64_libkernel32_a-0x1fe0>
   337c91746:	85 c0                	test   eax,eax
   337c91748:	74 06                	je     337c91750 <.text+0x750>
   337c9174a:	c3                   	ret
   337c9174b:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
   337c91750:	c7 05 c6 58 00 00 01 	mov    DWORD PTR [rip+0x58c6],0x1        # 337c97020 <_head_lib64_libkernel32_a-0x1fe0>
   337c91757:	00 00 00 
   337c9175a:	e9 61 ff ff ff       	jmp    337c916c0 <.text+0x6c0>
   337c9175f:	90                   	nop
   337c91760:	55                   	push   rbp
   337c91761:	48 89 e5             	mov    rbp,rsp
   337c91764:	48 83 ec 20          	sub    rsp,0x20
   337c91768:	83 fa 03             	cmp    edx,0x3
   337c9176b:	74 13                	je     337c91780 <.text+0x780>
   337c9176d:	85 d2                	test   edx,edx
   337c9176f:	74 0f                	je     337c91780 <.text+0x780>
   337c91771:	b8 01 00 00 00       	mov    eax,0x1
   337c91776:	48 83 c4 20          	add    rsp,0x20
   337c9177a:	5d                   	pop    rbp
   337c9177b:	c3                   	ret
   337c9177c:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
   337c91780:	e8 8b 07 00 00       	call   337c91f10 <.text+0xf10>
   337c91785:	b8 01 00 00 00       	mov    eax,0x1
   337c9178a:	48 83 c4 20          	add    rsp,0x20
   337c9178e:	5d                   	pop    rbp
   337c9178f:	c3                   	ret
   337c91790:	55                   	push   rbp
   337c91791:	56                   	push   rsi
   337c91792:	53                   	push   rbx
   337c91793:	48 83 ec 20          	sub    rsp,0x20
   337c91797:	48 8d 6c 24 20       	lea    rbp,[rsp+0x20]
   337c9179c:	48 8b 05 1d 2a 00 00 	mov    rax,QWORD PTR [rip+0x2a1d]        # 337c941c0 <_head_lib64_libkernel32_a-0x4e40>
   337c917a3:	83 38 02             	cmp    DWORD PTR [rax],0x2
   337c917a6:	74 06                	je     337c917ae <.text+0x7ae>
   337c917a8:	c7 00 02 00 00 00    	mov    DWORD PTR [rax],0x2
   337c917ae:	83 fa 02             	cmp    edx,0x2
   337c917b1:	74 15                	je     337c917c8 <.text+0x7c8>
   337c917b3:	83 fa 01             	cmp    edx,0x1
   337c917b6:	74 48                	je     337c91800 <.text+0x800>
   337c917b8:	b8 01 00 00 00       	mov    eax,0x1
   337c917bd:	48 83 c4 20          	add    rsp,0x20
   337c917c1:	5b                   	pop    rbx
   337c917c2:	5e                   	pop    rsi
   337c917c3:	5d                   	pop    rbp
   337c917c4:	c3                   	ret
   337c917c5:	0f 1f 00             	nop    DWORD PTR [rax]
   337c917c8:	48 8d 1d 81 88 00 00 	lea    rbx,[rip+0x8881]        # 337c9a050 <__lib64_libmsvcrt_def_a_iname+0xcf4>
   337c917cf:	48 8d 35 7a 88 00 00 	lea    rsi,[rip+0x887a]        # 337c9a050 <__lib64_libmsvcrt_def_a_iname+0xcf4>
   337c917d6:	48 39 f3             	cmp    rbx,rsi
   337c917d9:	74 dd                	je     337c917b8 <.text+0x7b8>
   337c917db:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
   337c917e0:	48 8b 03             	mov    rax,QWORD PTR [rbx]
   337c917e3:	48 85 c0             	test   rax,rax
   337c917e6:	74 02                	je     337c917ea <.text+0x7ea>
   337c917e8:	ff d0                	call   rax
   337c917ea:	48 83 c3 08          	add    rbx,0x8
   337c917ee:	48 39 f3             	cmp    rbx,rsi
   337c917f1:	75 ed                	jne    337c917e0 <.text+0x7e0>
   337c917f3:	b8 01 00 00 00       	mov    eax,0x1
   337c917f8:	48 83 c4 20          	add    rsp,0x20
   337c917fc:	5b                   	pop    rbx
   337c917fd:	5e                   	pop    rsi
   337c917fe:	5d                   	pop    rbp
   337c917ff:	c3                   	ret
   337c91800:	e8 0b 07 00 00       	call   337c91f10 <.text+0xf10>
   337c91805:	b8 01 00 00 00       	mov    eax,0x1
   337c9180a:	48 83 c4 20          	add    rsp,0x20
   337c9180e:	5b                   	pop    rbx
   337c9180f:	5e                   	pop    rsi
   337c91810:	5d                   	pop    rbp
   337c91811:	c3                   	ret
   337c91812:	66 66 2e 0f 1f 84 00 	data16 cs nop WORD PTR [rax+rax*1+0x0]
   337c91819:	00 00 00 00 
   337c9181d:	0f 1f 00             	nop    DWORD PTR [rax]
   337c91820:	31 c0                	xor    eax,eax
   337c91822:	c3                   	ret
   337c91823:	90                   	nop
   337c91824:	90                   	nop
   337c91825:	90                   	nop
   337c91826:	90                   	nop
   337c91827:	90                   	nop
   337c91828:	90                   	nop
   337c91829:	90                   	nop
   337c9182a:	90                   	nop
   337c9182b:	90                   	nop
   337c9182c:	90                   	nop
   337c9182d:	90                   	nop
   337c9182e:	90                   	nop
   337c9182f:	90                   	nop
   337c91830:	55                   	push   rbp
   337c91831:	56                   	push   rsi
   337c91832:	53                   	push   rbx
   337c91833:	48 83 ec 30          	sub    rsp,0x30
   337c91837:	48 8d 6c 24 30       	lea    rbp,[rsp+0x30]
   337c9183c:	48 89 cb             	mov    rbx,rcx
   337c9183f:	48 8d 45 28          	lea    rax,[rbp+0x28]
   337c91843:	b9 02 00 00 00       	mov    ecx,0x2
   337c91848:	48 89 55 28          	mov    QWORD PTR [rbp+0x28],rdx
   337c9184c:	4c 89 45 30          	mov    QWORD PTR [rbp+0x30],r8
   337c91850:	4c 89 4d 38          	mov    QWORD PTR [rbp+0x38],r9
   337c91854:	48 89 45 f8          	mov    QWORD PTR [rbp-0x8],rax
   337c91858:	e8 23 0c 00 00       	call   337c92480 <.text+0x1480>
   337c9185d:	41 b8 1b 00 00 00    	mov    r8d,0x1b
   337c91863:	ba 01 00 00 00       	mov    edx,0x1
   337c91868:	48 8d 0d f1 27 00 00 	lea    rcx,[rip+0x27f1]        # 337c94060 <_head_lib64_libkernel32_a-0x4fa0>
   337c9186f:	49 89 c1             	mov    r9,rax
   337c91872:	e8 e9 0d 00 00       	call   337c92660 <.text+0x1660>
   337c91877:	48 8b 75 f8          	mov    rsi,QWORD PTR [rbp-0x8]
   337c9187b:	b9 02 00 00 00       	mov    ecx,0x2
   337c91880:	e8 fb 0b 00 00       	call   337c92480 <.text+0x1480>
   337c91885:	48 89 da             	mov    rdx,rbx
   337c91888:	48 89 c1             	mov    rcx,rax
   337c9188b:	49 89 f0             	mov    r8,rsi
   337c9188e:	e8 ed 0d 00 00       	call   337c92680 <.text+0x1680>
   337c91893:	e8 b0 0d 00 00       	call   337c92648 <.text+0x1648>
   337c91898:	90                   	nop
   337c91899:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
   337c918a0:	55                   	push   rbp
   337c918a1:	57                   	push   rdi
   337c918a2:	56                   	push   rsi
   337c918a3:	53                   	push   rbx
   337c918a4:	48 83 ec 58          	sub    rsp,0x58
   337c918a8:	48 8d 6c 24 50       	lea    rbp,[rsp+0x50]
   337c918ad:	48 63 35 b0 57 00 00 	movsxd rsi,DWORD PTR [rip+0x57b0]        # 337c97064 <_head_lib64_libkernel32_a-0x1f9c>
   337c918b4:	48 89 cb             	mov    rbx,rcx
   337c918b7:	85 f6                	test   esi,esi
   337c918b9:	0f 8e 11 01 00 00    	jle    337c919d0 <.text+0x9d0>
   337c918bf:	48 8b 05 a2 57 00 00 	mov    rax,QWORD PTR [rip+0x57a2]        # 337c97068 <_head_lib64_libkernel32_a-0x1f98>
   337c918c6:	45 31 c9             	xor    r9d,r9d
   337c918c9:	48 83 c0 18          	add    rax,0x18
   337c918cd:	0f 1f 00             	nop    DWORD PTR [rax]
   337c918d0:	4c 8b 00             	mov    r8,QWORD PTR [rax]
   337c918d3:	4c 39 c3             	cmp    rbx,r8
   337c918d6:	72 13                	jb     337c918eb <.text+0x8eb>
   337c918d8:	48 8b 50 08          	mov    rdx,QWORD PTR [rax+0x8]
   337c918dc:	8b 52 08             	mov    edx,DWORD PTR [rdx+0x8]
   337c918df:	49 01 d0             	add    r8,rdx
   337c918e2:	4c 39 c3             	cmp    rbx,r8
   337c918e5:	0f 82 88 00 00 00    	jb     337c91973 <.text+0x973>
   337c918eb:	41 83 c1 01          	add    r9d,0x1
   337c918ef:	48 83 c0 28          	add    rax,0x28
   337c918f3:	41 39 f1             	cmp    r9d,esi
   337c918f6:	75 d8                	jne    337c918d0 <.text+0x8d0>
   337c918f8:	48 89 d9             	mov    rcx,rbx
   337c918fb:	e8 40 08 00 00       	call   337c92140 <.text+0x1140>
   337c91900:	48 89 c7             	mov    rdi,rax
   337c91903:	48 85 c0             	test   rax,rax
   337c91906:	0f 84 e6 00 00 00    	je     337c919f2 <.text+0x9f2>
   337c9190c:	48 8b 05 55 57 00 00 	mov    rax,QWORD PTR [rip+0x5755]        # 337c97068 <_head_lib64_libkernel32_a-0x1f98>
   337c91913:	48 8d 1c b6          	lea    rbx,[rsi+rsi*4]
   337c91917:	48 c1 e3 03          	shl    rbx,0x3
   337c9191b:	48 01 d8             	add    rax,rbx
   337c9191e:	48 89 78 20          	mov    QWORD PTR [rax+0x20],rdi
   337c91922:	c7 00 00 00 00 00    	mov    DWORD PTR [rax],0x0
   337c91928:	e8 53 09 00 00       	call   337c92280 <.text+0x1280>
   337c9192d:	8b 57 0c             	mov    edx,DWORD PTR [rdi+0xc]
   337c91930:	41 b8 30 00 00 00    	mov    r8d,0x30
   337c91936:	48 8d 0c 10          	lea    rcx,[rax+rdx*1]
   337c9193a:	48 8b 05 27 57 00 00 	mov    rax,QWORD PTR [rip+0x5727]        # 337c97068 <_head_lib64_libkernel32_a-0x1f98>
   337c91941:	48 8d 55 d0          	lea    rdx,[rbp-0x30]
   337c91945:	48 89 4c 18 18       	mov    QWORD PTR [rax+rbx*1+0x18],rcx
   337c9194a:	ff 15 f0 77 00 00    	call   QWORD PTR [rip+0x77f0]        # 337c99140 <__imp_VirtualQuery>
   337c91950:	48 85 c0             	test   rax,rax
   337c91953:	0f 84 7e 00 00 00    	je     337c919d7 <.text+0x9d7>
   337c91959:	8b 45 f4             	mov    eax,DWORD PTR [rbp-0xc]
   337c9195c:	8d 50 fc             	lea    edx,[rax-0x4]
   337c9195f:	83 e2 fb             	and    edx,0xfffffffb
   337c91962:	74 08                	je     337c9196c <.text+0x96c>
   337c91964:	8d 50 c0             	lea    edx,[rax-0x40]
   337c91967:	83 e2 bf             	and    edx,0xffffffbf
   337c9196a:	75 14                	jne    337c91980 <.text+0x980>
   337c9196c:	83 05 f1 56 00 00 01 	add    DWORD PTR [rip+0x56f1],0x1        # 337c97064 <_head_lib64_libkernel32_a-0x1f9c>
   337c91973:	48 83 c4 58          	add    rsp,0x58
   337c91977:	5b                   	pop    rbx
   337c91978:	5e                   	pop    rsi
   337c91979:	5f                   	pop    rdi
   337c9197a:	5d                   	pop    rbp
   337c9197b:	c3                   	ret
   337c9197c:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
   337c91980:	83 f8 02             	cmp    eax,0x2
   337c91983:	48 8b 4d d0          	mov    rcx,QWORD PTR [rbp-0x30]
   337c91987:	48 8b 55 e8          	mov    rdx,QWORD PTR [rbp-0x18]
   337c9198b:	41 b8 40 00 00 00    	mov    r8d,0x40
   337c91991:	b8 04 00 00 00       	mov    eax,0x4
   337c91996:	44 0f 44 c0          	cmove  r8d,eax
   337c9199a:	48 03 1d c7 56 00 00 	add    rbx,QWORD PTR [rip+0x56c7]        # 337c97068 <_head_lib64_libkernel32_a-0x1f98>
   337c919a1:	48 89 4b 08          	mov    QWORD PTR [rbx+0x8],rcx
   337c919a5:	49 89 d9             	mov    r9,rbx
   337c919a8:	48 89 53 10          	mov    QWORD PTR [rbx+0x10],rdx
   337c919ac:	ff 15 86 77 00 00    	call   QWORD PTR [rip+0x7786]        # 337c99138 <__imp_VirtualProtect>
   337c919b2:	85 c0                	test   eax,eax
   337c919b4:	75 b6                	jne    337c9196c <.text+0x96c>
   337c919b6:	ff 15 54 77 00 00    	call   QWORD PTR [rip+0x7754]        # 337c99110 <__imp_GetLastError>
   337c919bc:	48 8d 0d 15 27 00 00 	lea    rcx,[rip+0x2715]        # 337c940d8 <_head_lib64_libkernel32_a-0x4f28>
   337c919c3:	89 c2                	mov    edx,eax
   337c919c5:	e8 66 fe ff ff       	call   337c91830 <.text+0x830>
   337c919ca:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c919d0:	31 f6                	xor    esi,esi
   337c919d2:	e9 21 ff ff ff       	jmp    337c918f8 <.text+0x8f8>
   337c919d7:	48 8b 05 8a 56 00 00 	mov    rax,QWORD PTR [rip+0x568a]        # 337c97068 <_head_lib64_libkernel32_a-0x1f98>
   337c919de:	8b 57 08             	mov    edx,DWORD PTR [rdi+0x8]
   337c919e1:	48 8d 0d b8 26 00 00 	lea    rcx,[rip+0x26b8]        # 337c940a0 <_head_lib64_libkernel32_a-0x4f60>
   337c919e8:	4c 8b 44 18 18       	mov    r8,QWORD PTR [rax+rbx*1+0x18]
   337c919ed:	e8 3e fe ff ff       	call   337c91830 <.text+0x830>
   337c919f2:	48 89 da             	mov    rdx,rbx
   337c919f5:	48 8d 0d 84 26 00 00 	lea    rcx,[rip+0x2684]        # 337c94080 <_head_lib64_libkernel32_a-0x4f80>
   337c919fc:	e8 2f fe ff ff       	call   337c91830 <.text+0x830>
   337c91a01:	90                   	nop
   337c91a02:	66 66 2e 0f 1f 84 00 	data16 cs nop WORD PTR [rax+rax*1+0x0]
   337c91a09:	00 00 00 00 
   337c91a0d:	0f 1f 00             	nop    DWORD PTR [rax]
   337c91a10:	55                   	push   rbp
   337c91a11:	41 57                	push   r15
   337c91a13:	41 56                	push   r14
   337c91a15:	41 55                	push   r13
   337c91a17:	41 54                	push   r12
   337c91a19:	57                   	push   rdi
   337c91a1a:	56                   	push   rsi
   337c91a1b:	53                   	push   rbx
   337c91a1c:	48 83 ec 48          	sub    rsp,0x48
   337c91a20:	48 8d 6c 24 40       	lea    rbp,[rsp+0x40]
   337c91a25:	44 8b 25 34 56 00 00 	mov    r12d,DWORD PTR [rip+0x5634]        # 337c97060 <_head_lib64_libkernel32_a-0x1fa0>
   337c91a2c:	45 85 e4             	test   r12d,r12d
   337c91a2f:	74 17                	je     337c91a48 <.text+0xa48>
   337c91a31:	48 8d 65 08          	lea    rsp,[rbp+0x8]
   337c91a35:	5b                   	pop    rbx
   337c91a36:	5e                   	pop    rsi
   337c91a37:	5f                   	pop    rdi
   337c91a38:	41 5c                	pop    r12
   337c91a3a:	41 5d                	pop    r13
   337c91a3c:	41 5e                	pop    r14
   337c91a3e:	41 5f                	pop    r15
   337c91a40:	5d                   	pop    rbp
   337c91a41:	c3                   	ret
   337c91a42:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c91a48:	c7 05 0e 56 00 00 01 	mov    DWORD PTR [rip+0x560e],0x1        # 337c97060 <_head_lib64_libkernel32_a-0x1fa0>
   337c91a4f:	00 00 00 
   337c91a52:	e8 69 07 00 00       	call   337c921c0 <.text+0x11c0>
   337c91a57:	48 98                	cdqe
   337c91a59:	48 8d 04 80          	lea    rax,[rax+rax*4]
   337c91a5d:	48 8d 04 c5 0f 00 00 	lea    rax,[rax*8+0xf]
   337c91a64:	00 
   337c91a65:	48 83 e0 f0          	and    rax,0xfffffffffffffff0
   337c91a69:	e8 b2 09 00 00       	call   337c92420 <.text+0x1420>
   337c91a6e:	4c 8b 2d 6b 27 00 00 	mov    r13,QWORD PTR [rip+0x276b]        # 337c941e0 <_head_lib64_libkernel32_a-0x4e20>
   337c91a75:	48 8b 1d 74 27 00 00 	mov    rbx,QWORD PTR [rip+0x2774]        # 337c941f0 <_head_lib64_libkernel32_a-0x4e10>
   337c91a7c:	c7 05 de 55 00 00 00 	mov    DWORD PTR [rip+0x55de],0x0        # 337c97064 <_head_lib64_libkernel32_a-0x1f9c>
   337c91a83:	00 00 00 
   337c91a86:	48 29 c4             	sub    rsp,rax
   337c91a89:	48 8d 44 24 30       	lea    rax,[rsp+0x30]
   337c91a8e:	48 89 05 d3 55 00 00 	mov    QWORD PTR [rip+0x55d3],rax        # 337c97068 <_head_lib64_libkernel32_a-0x1f98>
   337c91a95:	4c 89 e8             	mov    rax,r13
   337c91a98:	48 29 d8             	sub    rax,rbx
   337c91a9b:	48 83 f8 07          	cmp    rax,0x7
   337c91a9f:	7e 90                	jle    337c91a31 <.text+0xa31>
   337c91aa1:	8b 13                	mov    edx,DWORD PTR [rbx]
   337c91aa3:	48 83 f8 0b          	cmp    rax,0xb
   337c91aa7:	0f 8f 03 01 00 00    	jg     337c91bb0 <.text+0xbb0>
   337c91aad:	8b 03                	mov    eax,DWORD PTR [rbx]
   337c91aaf:	85 c0                	test   eax,eax
   337c91ab1:	0f 85 69 02 00 00    	jne    337c91d20 <.text+0xd20>
   337c91ab7:	8b 43 04             	mov    eax,DWORD PTR [rbx+0x4]
   337c91aba:	85 c0                	test   eax,eax
   337c91abc:	0f 85 5e 02 00 00    	jne    337c91d20 <.text+0xd20>
   337c91ac2:	8b 53 08             	mov    edx,DWORD PTR [rbx+0x8]
   337c91ac5:	83 fa 01             	cmp    edx,0x1
   337c91ac8:	0f 85 92 02 00 00    	jne    337c91d60 <.text+0xd60>
   337c91ace:	48 83 c3 0c          	add    rbx,0xc
   337c91ad2:	4c 39 eb             	cmp    rbx,r13
   337c91ad5:	0f 83 56 ff ff ff    	jae    337c91a31 <.text+0xa31>
   337c91adb:	4c 8b 35 2e 27 00 00 	mov    r14,QWORD PTR [rip+0x272e]        # 337c94210 <_head_lib64_libkernel32_a-0x4df0>
   337c91ae2:	41 bf ff ff ff ff    	mov    r15d,0xffffffff
   337c91ae8:	eb 65                	jmp    337c91b4f <.text+0xb4f>
   337c91aea:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c91af0:	83 f9 08             	cmp    ecx,0x8
   337c91af3:	0f 84 d7 00 00 00    	je     337c91bd0 <.text+0xbd0>
   337c91af9:	83 f9 10             	cmp    ecx,0x10
   337c91afc:	0f 85 50 02 00 00    	jne    337c91d52 <.text+0xd52>
   337c91b02:	0f b7 37             	movzx  esi,WORD PTR [rdi]
   337c91b05:	81 e2 c0 00 00 00    	and    edx,0xc0
   337c91b0b:	66 85 f6             	test   si,si
   337c91b0e:	0f 89 cc 01 00 00    	jns    337c91ce0 <.text+0xce0>
   337c91b14:	48 81 ce 00 00 ff ff 	or     rsi,0xffffffffffff0000
   337c91b1b:	48 29 c6             	sub    rsi,rax
   337c91b1e:	4c 01 ce             	add    rsi,r9
   337c91b21:	85 d2                	test   edx,edx
   337c91b23:	75 12                	jne    337c91b37 <.text+0xb37>
   337c91b25:	48 81 fe 00 80 ff ff 	cmp    rsi,0xffffffffffff8000
   337c91b2c:	7c 65                	jl     337c91b93 <.text+0xb93>
   337c91b2e:	48 81 fe ff ff 00 00 	cmp    rsi,0xffff
   337c91b35:	7f 5c                	jg     337c91b93 <.text+0xb93>
   337c91b37:	48 89 f9             	mov    rcx,rdi
   337c91b3a:	e8 61 fd ff ff       	call   337c918a0 <.text+0x8a0>
   337c91b3f:	66 89 37             	mov    WORD PTR [rdi],si
   337c91b42:	48 83 c3 0c          	add    rbx,0xc
   337c91b46:	4c 39 eb             	cmp    rbx,r13
   337c91b49:	0f 83 d1 00 00 00    	jae    337c91c20 <.text+0xc20>
   337c91b4f:	8b 03                	mov    eax,DWORD PTR [rbx]
   337c91b51:	8b 53 08             	mov    edx,DWORD PTR [rbx+0x8]
   337c91b54:	8b 7b 04             	mov    edi,DWORD PTR [rbx+0x4]
   337c91b57:	4c 01 f0             	add    rax,r14
   337c91b5a:	0f b6 ca             	movzx  ecx,dl
   337c91b5d:	4c 8b 08             	mov    r9,QWORD PTR [rax]
   337c91b60:	4c 01 f7             	add    rdi,r14
   337c91b63:	83 f9 20             	cmp    ecx,0x20
   337c91b66:	0f 84 0c 01 00 00    	je     337c91c78 <.text+0xc78>
   337c91b6c:	76 82                	jbe    337c91af0 <.text+0xaf0>
   337c91b6e:	83 f9 40             	cmp    ecx,0x40
   337c91b71:	0f 85 db 01 00 00    	jne    337c91d52 <.text+0xd52>
   337c91b77:	48 8b 37             	mov    rsi,QWORD PTR [rdi]
   337c91b7a:	89 d1                	mov    ecx,edx
   337c91b7c:	48 29 c6             	sub    rsi,rax
   337c91b7f:	4c 01 ce             	add    rsi,r9
   337c91b82:	81 e1 c0 00 00 00    	and    ecx,0xc0
   337c91b88:	0f 85 42 01 00 00    	jne    337c91cd0 <.text+0xcd0>
   337c91b8e:	48 85 f6             	test   rsi,rsi
   337c91b91:	78 af                	js     337c91b42 <.text+0xb42>
   337c91b93:	48 89 74 24 20       	mov    QWORD PTR [rsp+0x20],rsi
   337c91b98:	89 ca                	mov    edx,ecx
   337c91b9a:	49 89 f8             	mov    r8,rdi
   337c91b9d:	48 8d 0d c4 25 00 00 	lea    rcx,[rip+0x25c4]        # 337c94168 <_head_lib64_libkernel32_a-0x4e98>
   337c91ba4:	e8 87 fc ff ff       	call   337c91830 <.text+0x830>
   337c91ba9:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
   337c91bb0:	85 d2                	test   edx,edx
   337c91bb2:	0f 85 68 01 00 00    	jne    337c91d20 <.text+0xd20>
   337c91bb8:	8b 43 04             	mov    eax,DWORD PTR [rbx+0x4]
   337c91bbb:	89 c2                	mov    edx,eax
   337c91bbd:	0b 53 08             	or     edx,DWORD PTR [rbx+0x8]
   337c91bc0:	0f 85 f4 fe ff ff    	jne    337c91aba <.text+0xaba>
   337c91bc6:	48 83 c3 0c          	add    rbx,0xc
   337c91bca:	e9 de fe ff ff       	jmp    337c91aad <.text+0xaad>
   337c91bcf:	90                   	nop
   337c91bd0:	0f b6 37             	movzx  esi,BYTE PTR [rdi]
   337c91bd3:	81 e2 c0 00 00 00    	and    edx,0xc0
   337c91bd9:	40 84 f6             	test   sil,sil
   337c91bdc:	0f 89 26 01 00 00    	jns    337c91d08 <.text+0xd08>
   337c91be2:	48 81 ce 00 ff ff ff 	or     rsi,0xffffffffffffff00
   337c91be9:	48 29 c6             	sub    rsi,rax
   337c91bec:	4c 01 ce             	add    rsi,r9
   337c91bef:	85 d2                	test   edx,edx
   337c91bf1:	75 0f                	jne    337c91c02 <.text+0xc02>
   337c91bf3:	48 81 fe ff 00 00 00 	cmp    rsi,0xff
   337c91bfa:	7f 97                	jg     337c91b93 <.text+0xb93>
   337c91bfc:	48 83 fe 80          	cmp    rsi,0xffffffffffffff80
   337c91c00:	7c 91                	jl     337c91b93 <.text+0xb93>
   337c91c02:	48 89 f9             	mov    rcx,rdi
   337c91c05:	48 83 c3 0c          	add    rbx,0xc
   337c91c09:	e8 92 fc ff ff       	call   337c918a0 <.text+0x8a0>
   337c91c0e:	40 88 37             	mov    BYTE PTR [rdi],sil
   337c91c11:	4c 39 eb             	cmp    rbx,r13
   337c91c14:	0f 82 35 ff ff ff    	jb     337c91b4f <.text+0xb4f>
   337c91c1a:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c91c20:	8b 15 3e 54 00 00    	mov    edx,DWORD PTR [rip+0x543e]        # 337c97064 <_head_lib64_libkernel32_a-0x1f9c>
   337c91c26:	85 d2                	test   edx,edx
   337c91c28:	0f 8e 03 fe ff ff    	jle    337c91a31 <.text+0xa31>
   337c91c2e:	48 8b 35 03 75 00 00 	mov    rsi,QWORD PTR [rip+0x7503]        # 337c99138 <__imp_VirtualProtect>
   337c91c35:	31 db                	xor    ebx,ebx
   337c91c37:	48 8d 7d fc          	lea    rdi,[rbp-0x4]
   337c91c3b:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
   337c91c40:	48 8b 05 21 54 00 00 	mov    rax,QWORD PTR [rip+0x5421]        # 337c97068 <_head_lib64_libkernel32_a-0x1f98>
   337c91c47:	48 01 d8             	add    rax,rbx
   337c91c4a:	44 8b 00             	mov    r8d,DWORD PTR [rax]
   337c91c4d:	45 85 c0             	test   r8d,r8d
   337c91c50:	74 0d                	je     337c91c5f <.text+0xc5f>
   337c91c52:	48 8b 50 10          	mov    rdx,QWORD PTR [rax+0x10]
   337c91c56:	48 8b 48 08          	mov    rcx,QWORD PTR [rax+0x8]
   337c91c5a:	49 89 f9             	mov    r9,rdi
   337c91c5d:	ff d6                	call   rsi
   337c91c5f:	41 83 c4 01          	add    r12d,0x1
   337c91c63:	48 83 c3 28          	add    rbx,0x28
   337c91c67:	44 3b 25 f6 53 00 00 	cmp    r12d,DWORD PTR [rip+0x53f6]        # 337c97064 <_head_lib64_libkernel32_a-0x1f9c>
   337c91c6e:	7c d0                	jl     337c91c40 <.text+0xc40>
   337c91c70:	e9 bc fd ff ff       	jmp    337c91a31 <.text+0xa31>
   337c91c75:	0f 1f 00             	nop    DWORD PTR [rax]
   337c91c78:	8b 37                	mov    esi,DWORD PTR [rdi]
   337c91c7a:	81 e2 c0 00 00 00    	and    edx,0xc0
   337c91c80:	85 f6                	test   esi,esi
   337c91c82:	79 74                	jns    337c91cf8 <.text+0xcf8>
   337c91c84:	49 bb 00 00 00 00 ff 	movabs r11,0xffffffff00000000
   337c91c8b:	ff ff ff 
   337c91c8e:	4c 09 de             	or     rsi,r11
   337c91c91:	48 29 c6             	sub    rsi,rax
   337c91c94:	4c 01 ce             	add    rsi,r9
   337c91c97:	85 d2                	test   edx,edx
   337c91c99:	75 1c                	jne    337c91cb7 <.text+0xcb7>
   337c91c9b:	4c 39 fe             	cmp    rsi,r15
   337c91c9e:	0f 8f ef fe ff ff    	jg     337c91b93 <.text+0xb93>
   337c91ca4:	48 b8 ff ff ff 7f ff 	movabs rax,0xffffffff7fffffff
   337c91cab:	ff ff ff 
   337c91cae:	48 39 c6             	cmp    rsi,rax
   337c91cb1:	0f 8e dc fe ff ff    	jle    337c91b93 <.text+0xb93>
   337c91cb7:	48 89 f9             	mov    rcx,rdi
   337c91cba:	e8 e1 fb ff ff       	call   337c918a0 <.text+0x8a0>
   337c91cbf:	89 37                	mov    DWORD PTR [rdi],esi
   337c91cc1:	e9 7c fe ff ff       	jmp    337c91b42 <.text+0xb42>
   337c91cc6:	66 2e 0f 1f 84 00 00 	cs nop WORD PTR [rax+rax*1+0x0]
   337c91ccd:	00 00 00 
   337c91cd0:	48 89 f9             	mov    rcx,rdi
   337c91cd3:	e8 c8 fb ff ff       	call   337c918a0 <.text+0x8a0>
   337c91cd8:	48 89 37             	mov    QWORD PTR [rdi],rsi
   337c91cdb:	e9 62 fe ff ff       	jmp    337c91b42 <.text+0xb42>
   337c91ce0:	48 29 c6             	sub    rsi,rax
   337c91ce3:	4c 01 ce             	add    rsi,r9
   337c91ce6:	85 d2                	test   edx,edx
   337c91ce8:	0f 84 37 fe ff ff    	je     337c91b25 <.text+0xb25>
   337c91cee:	e9 44 fe ff ff       	jmp    337c91b37 <.text+0xb37>
   337c91cf3:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
   337c91cf8:	48 29 c6             	sub    rsi,rax
   337c91cfb:	4c 01 ce             	add    rsi,r9
   337c91cfe:	85 d2                	test   edx,edx
   337c91d00:	74 99                	je     337c91c9b <.text+0xc9b>
   337c91d02:	eb b3                	jmp    337c91cb7 <.text+0xcb7>
   337c91d04:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
   337c91d08:	48 29 c6             	sub    rsi,rax
   337c91d0b:	4c 01 ce             	add    rsi,r9
   337c91d0e:	85 d2                	test   edx,edx
   337c91d10:	0f 84 dd fe ff ff    	je     337c91bf3 <.text+0xbf3>
   337c91d16:	e9 e7 fe ff ff       	jmp    337c91c02 <.text+0xc02>
   337c91d1b:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
   337c91d20:	4c 39 eb             	cmp    rbx,r13
   337c91d23:	0f 83 08 fd ff ff    	jae    337c91a31 <.text+0xa31>
   337c91d29:	4c 8b 35 e0 24 00 00 	mov    r14,QWORD PTR [rip+0x24e0]        # 337c94210 <_head_lib64_libkernel32_a-0x4df0>
   337c91d30:	8b 73 04             	mov    esi,DWORD PTR [rbx+0x4]
   337c91d33:	8b 3b                	mov    edi,DWORD PTR [rbx]
   337c91d35:	48 83 c3 08          	add    rbx,0x8
   337c91d39:	4c 01 f6             	add    rsi,r14
   337c91d3c:	03 3e                	add    edi,DWORD PTR [rsi]
   337c91d3e:	48 89 f1             	mov    rcx,rsi
   337c91d41:	e8 5a fb ff ff       	call   337c918a0 <.text+0x8a0>
   337c91d46:	89 3e                	mov    DWORD PTR [rsi],edi
   337c91d48:	4c 39 eb             	cmp    rbx,r13
   337c91d4b:	72 e3                	jb     337c91d30 <.text+0xd30>
   337c91d4d:	e9 ce fe ff ff       	jmp    337c91c20 <.text+0xc20>
   337c91d52:	89 ca                	mov    edx,ecx
   337c91d54:	48 8d 0d dd 23 00 00 	lea    rcx,[rip+0x23dd]        # 337c94138 <_head_lib64_libkernel32_a-0x4ec8>
   337c91d5b:	e8 d0 fa ff ff       	call   337c91830 <.text+0x830>
   337c91d60:	48 8d 0d 99 23 00 00 	lea    rcx,[rip+0x2399]        # 337c94100 <_head_lib64_libkernel32_a-0x4f00>
   337c91d67:	e8 c4 fa ff ff       	call   337c91830 <.text+0x830>
   337c91d6c:	90                   	nop
   337c91d6d:	90                   	nop
   337c91d6e:	90                   	nop
   337c91d6f:	90                   	nop
   337c91d70:	55                   	push   rbp
   337c91d71:	41 55                	push   r13
   337c91d73:	41 54                	push   r12
   337c91d75:	57                   	push   rdi
   337c91d76:	56                   	push   rsi
   337c91d77:	53                   	push   rbx
   337c91d78:	48 83 ec 28          	sub    rsp,0x28
   337c91d7c:	48 8d 6c 24 20       	lea    rbp,[rsp+0x20]
   337c91d81:	4c 8d 2d 18 53 00 00 	lea    r13,[rip+0x5318]        # 337c970a0 <_head_lib64_libkernel32_a-0x1f60>
   337c91d88:	4c 89 e9             	mov    rcx,r13
   337c91d8b:	ff 15 77 73 00 00    	call   QWORD PTR [rip+0x7377]        # 337c99108 <__imp_EnterCriticalSection>
   337c91d91:	48 8b 1d e8 52 00 00 	mov    rbx,QWORD PTR [rip+0x52e8]        # 337c97080 <_head_lib64_libkernel32_a-0x1f80>
   337c91d98:	48 85 db             	test   rbx,rbx
   337c91d9b:	74 38                	je     337c91dd5 <.text+0xdd5>
   337c91d9d:	4c 8b 25 8c 73 00 00 	mov    r12,QWORD PTR [rip+0x738c]        # 337c99130 <__imp_TlsGetValue>
   337c91da4:	48 8b 3d 65 73 00 00 	mov    rdi,QWORD PTR [rip+0x7365]        # 337c99110 <__imp_GetLastError>
   337c91dab:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
   337c91db0:	8b 0b                	mov    ecx,DWORD PTR [rbx]
   337c91db2:	41 ff d4             	call   r12
   337c91db5:	48 89 c6             	mov    rsi,rax
   337c91db8:	ff d7                	call   rdi
   337c91dba:	48 85 f6             	test   rsi,rsi
   337c91dbd:	74 0d                	je     337c91dcc <.text+0xdcc>
   337c91dbf:	85 c0                	test   eax,eax
   337c91dc1:	75 09                	jne    337c91dcc <.text+0xdcc>
   337c91dc3:	48 8b 43 08          	mov    rax,QWORD PTR [rbx+0x8]
   337c91dc7:	48 89 f1             	mov    rcx,rsi
   337c91dca:	ff d0                	call   rax
   337c91dcc:	48 8b 5b 10          	mov    rbx,QWORD PTR [rbx+0x10]
   337c91dd0:	48 85 db             	test   rbx,rbx
   337c91dd3:	75 db                	jne    337c91db0 <.text+0xdb0>
   337c91dd5:	4c 89 e9             	mov    rcx,r13
   337c91dd8:	48 83 c4 28          	add    rsp,0x28
   337c91ddc:	5b                   	pop    rbx
   337c91ddd:	5e                   	pop    rsi
   337c91dde:	5f                   	pop    rdi
   337c91ddf:	41 5c                	pop    r12
   337c91de1:	41 5d                	pop    r13
   337c91de3:	5d                   	pop    rbp
   337c91de4:	48 ff 25 35 73 00 00 	rex.W jmp QWORD PTR [rip+0x7335]        # 337c99120 <__imp_LeaveCriticalSection>
   337c91deb:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
   337c91df0:	55                   	push   rbp
   337c91df1:	57                   	push   rdi
   337c91df2:	56                   	push   rsi
   337c91df3:	53                   	push   rbx
   337c91df4:	48 83 ec 28          	sub    rsp,0x28
   337c91df8:	48 8d 6c 24 20       	lea    rbp,[rsp+0x20]
   337c91dfd:	8b 05 85 52 00 00    	mov    eax,DWORD PTR [rip+0x5285]        # 337c97088 <_head_lib64_libkernel32_a-0x1f78>
   337c91e03:	89 cf                	mov    edi,ecx
   337c91e05:	48 89 d6             	mov    rsi,rdx
   337c91e08:	85 c0                	test   eax,eax
   337c91e0a:	75 14                	jne    337c91e20 <.text+0xe20>
   337c91e0c:	31 c0                	xor    eax,eax
   337c91e0e:	48 83 c4 28          	add    rsp,0x28
   337c91e12:	5b                   	pop    rbx
   337c91e13:	5e                   	pop    rsi
   337c91e14:	5f                   	pop    rdi
   337c91e15:	5d                   	pop    rbp
   337c91e16:	c3                   	ret
   337c91e17:	66 0f 1f 84 00 00 00 	nop    WORD PTR [rax+rax*1+0x0]
   337c91e1e:	00 00 
   337c91e20:	ba 18 00 00 00       	mov    edx,0x18
   337c91e25:	b9 01 00 00 00       	mov    ecx,0x1
   337c91e2a:	e8 21 08 00 00       	call   337c92650 <.text+0x1650>
   337c91e2f:	48 89 c3             	mov    rbx,rax
   337c91e32:	48 85 c0             	test   rax,rax
   337c91e35:	74 33                	je     337c91e6a <.text+0xe6a>
   337c91e37:	48 89 70 08          	mov    QWORD PTR [rax+0x8],rsi
   337c91e3b:	48 8d 35 5e 52 00 00 	lea    rsi,[rip+0x525e]        # 337c970a0 <_head_lib64_libkernel32_a-0x1f60>
   337c91e42:	89 38                	mov    DWORD PTR [rax],edi
   337c91e44:	48 89 f1             	mov    rcx,rsi
   337c91e47:	ff 15 bb 72 00 00    	call   QWORD PTR [rip+0x72bb]        # 337c99108 <__imp_EnterCriticalSection>
   337c91e4d:	48 8b 05 2c 52 00 00 	mov    rax,QWORD PTR [rip+0x522c]        # 337c97080 <_head_lib64_libkernel32_a-0x1f80>
   337c91e54:	48 89 f1             	mov    rcx,rsi
   337c91e57:	48 89 1d 22 52 00 00 	mov    QWORD PTR [rip+0x5222],rbx        # 337c97080 <_head_lib64_libkernel32_a-0x1f80>
   337c91e5e:	48 89 43 10          	mov    QWORD PTR [rbx+0x10],rax
   337c91e62:	ff 15 b8 72 00 00    	call   QWORD PTR [rip+0x72b8]        # 337c99120 <__imp_LeaveCriticalSection>
   337c91e68:	eb a2                	jmp    337c91e0c <.text+0xe0c>
   337c91e6a:	83 c8 ff             	or     eax,0xffffffff
   337c91e6d:	eb 9f                	jmp    337c91e0e <.text+0xe0e>
   337c91e6f:	90                   	nop
   337c91e70:	55                   	push   rbp
   337c91e71:	56                   	push   rsi
   337c91e72:	53                   	push   rbx
   337c91e73:	48 83 ec 20          	sub    rsp,0x20
   337c91e77:	48 8d 6c 24 20       	lea    rbp,[rsp+0x20]
   337c91e7c:	8b 05 06 52 00 00    	mov    eax,DWORD PTR [rip+0x5206]        # 337c97088 <_head_lib64_libkernel32_a-0x1f78>
   337c91e82:	89 cb                	mov    ebx,ecx
   337c91e84:	85 c0                	test   eax,eax
   337c91e86:	75 10                	jne    337c91e98 <.text+0xe98>
   337c91e88:	31 c0                	xor    eax,eax
   337c91e8a:	48 83 c4 20          	add    rsp,0x20
   337c91e8e:	5b                   	pop    rbx
   337c91e8f:	5e                   	pop    rsi
   337c91e90:	5d                   	pop    rbp
   337c91e91:	c3                   	ret
   337c91e92:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c91e98:	48 8d 35 01 52 00 00 	lea    rsi,[rip+0x5201]        # 337c970a0 <_head_lib64_libkernel32_a-0x1f60>
   337c91e9f:	48 89 f1             	mov    rcx,rsi
   337c91ea2:	ff 15 60 72 00 00    	call   QWORD PTR [rip+0x7260]        # 337c99108 <__imp_EnterCriticalSection>
   337c91ea8:	48 8b 0d d1 51 00 00 	mov    rcx,QWORD PTR [rip+0x51d1]        # 337c97080 <_head_lib64_libkernel32_a-0x1f80>
   337c91eaf:	48 85 c9             	test   rcx,rcx
   337c91eb2:	74 2f                	je     337c91ee3 <.text+0xee3>
   337c91eb4:	31 d2                	xor    edx,edx
   337c91eb6:	eb 13                	jmp    337c91ecb <.text+0xecb>
   337c91eb8:	0f 1f 84 00 00 00 00 	nop    DWORD PTR [rax+rax*1+0x0]
   337c91ebf:	00 
   337c91ec0:	48 89 ca             	mov    rdx,rcx
   337c91ec3:	48 85 c0             	test   rax,rax
   337c91ec6:	74 1b                	je     337c91ee3 <.text+0xee3>
   337c91ec8:	48 89 c1             	mov    rcx,rax
   337c91ecb:	8b 01                	mov    eax,DWORD PTR [rcx]
   337c91ecd:	39 d8                	cmp    eax,ebx
   337c91ecf:	48 8b 41 10          	mov    rax,QWORD PTR [rcx+0x10]
   337c91ed3:	75 eb                	jne    337c91ec0 <.text+0xec0>
   337c91ed5:	48 85 d2             	test   rdx,rdx
   337c91ed8:	74 26                	je     337c91f00 <.text+0xf00>
   337c91eda:	48 89 42 10          	mov    QWORD PTR [rdx+0x10],rax
   337c91ede:	e8 75 07 00 00       	call   337c92658 <.text+0x1658>
   337c91ee3:	48 89 f1             	mov    rcx,rsi
   337c91ee6:	ff 15 34 72 00 00    	call   QWORD PTR [rip+0x7234]        # 337c99120 <__imp_LeaveCriticalSection>
   337c91eec:	31 c0                	xor    eax,eax
   337c91eee:	48 83 c4 20          	add    rsp,0x20
   337c91ef2:	5b                   	pop    rbx
   337c91ef3:	5e                   	pop    rsi
   337c91ef4:	5d                   	pop    rbp
   337c91ef5:	c3                   	ret
   337c91ef6:	66 2e 0f 1f 84 00 00 	cs nop WORD PTR [rax+rax*1+0x0]
   337c91efd:	00 00 00 
   337c91f00:	48 89 05 79 51 00 00 	mov    QWORD PTR [rip+0x5179],rax        # 337c97080 <_head_lib64_libkernel32_a-0x1f80>
   337c91f07:	eb d5                	jmp    337c91ede <.text+0xede>
   337c91f09:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
   337c91f10:	55                   	push   rbp
   337c91f11:	53                   	push   rbx
   337c91f12:	48 83 ec 28          	sub    rsp,0x28
   337c91f16:	48 8d 6c 24 20       	lea    rbp,[rsp+0x20]
   337c91f1b:	83 fa 02             	cmp    edx,0x2
   337c91f1e:	0f 84 ac 00 00 00    	je     337c91fd0 <.text+0xfd0>
   337c91f24:	77 2a                	ja     337c91f50 <.text+0xf50>
   337c91f26:	85 d2                	test   edx,edx
   337c91f28:	74 46                	je     337c91f70 <.text+0xf70>
   337c91f2a:	8b 05 58 51 00 00    	mov    eax,DWORD PTR [rip+0x5158]        # 337c97088 <_head_lib64_libkernel32_a-0x1f78>
   337c91f30:	85 c0                	test   eax,eax
   337c91f32:	0f 84 b8 00 00 00    	je     337c91ff0 <.text+0xff0>
   337c91f38:	c7 05 46 51 00 00 01 	mov    DWORD PTR [rip+0x5146],0x1        # 337c97088 <_head_lib64_libkernel32_a-0x1f78>
   337c91f3f:	00 00 00 
   337c91f42:	b8 01 00 00 00       	mov    eax,0x1
   337c91f47:	48 83 c4 28          	add    rsp,0x28
   337c91f4b:	5b                   	pop    rbx
   337c91f4c:	5d                   	pop    rbp
   337c91f4d:	c3                   	ret
   337c91f4e:	66 90                	xchg   ax,ax
   337c91f50:	83 fa 03             	cmp    edx,0x3
   337c91f53:	75 ed                	jne    337c91f42 <.text+0xf42>
   337c91f55:	8b 05 2d 51 00 00    	mov    eax,DWORD PTR [rip+0x512d]        # 337c97088 <_head_lib64_libkernel32_a-0x1f78>
   337c91f5b:	85 c0                	test   eax,eax
   337c91f5d:	74 e3                	je     337c91f42 <.text+0xf42>
   337c91f5f:	e8 0c fe ff ff       	call   337c91d70 <.text+0xd70>
   337c91f64:	eb dc                	jmp    337c91f42 <.text+0xf42>
   337c91f66:	66 2e 0f 1f 84 00 00 	cs nop WORD PTR [rax+rax*1+0x0]
   337c91f6d:	00 00 00 
   337c91f70:	8b 05 12 51 00 00    	mov    eax,DWORD PTR [rip+0x5112]        # 337c97088 <_head_lib64_libkernel32_a-0x1f78>
   337c91f76:	85 c0                	test   eax,eax
   337c91f78:	75 6e                	jne    337c91fe8 <.text+0xfe8>
   337c91f7a:	8b 05 08 51 00 00    	mov    eax,DWORD PTR [rip+0x5108]        # 337c97088 <_head_lib64_libkernel32_a-0x1f78>
   337c91f80:	83 f8 01             	cmp    eax,0x1
   337c91f83:	75 bd                	jne    337c91f42 <.text+0xf42>
   337c91f85:	48 8b 1d f4 50 00 00 	mov    rbx,QWORD PTR [rip+0x50f4]        # 337c97080 <_head_lib64_libkernel32_a-0x1f80>
   337c91f8c:	48 85 db             	test   rbx,rbx
   337c91f8f:	74 18                	je     337c91fa9 <.text+0xfa9>
   337c91f91:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
   337c91f98:	48 89 d9             	mov    rcx,rbx
   337c91f9b:	48 8b 5b 10          	mov    rbx,QWORD PTR [rbx+0x10]
   337c91f9f:	e8 b4 06 00 00       	call   337c92658 <.text+0x1658>
   337c91fa4:	48 85 db             	test   rbx,rbx
   337c91fa7:	75 ef                	jne    337c91f98 <.text+0xf98>
   337c91fa9:	48 8d 0d f0 50 00 00 	lea    rcx,[rip+0x50f0]        # 337c970a0 <_head_lib64_libkernel32_a-0x1f60>
   337c91fb0:	48 c7 05 c5 50 00 00 	mov    QWORD PTR [rip+0x50c5],0x0        # 337c97080 <_head_lib64_libkernel32_a-0x1f80>
   337c91fb7:	00 00 00 00 
   337c91fbb:	c7 05 c3 50 00 00 00 	mov    DWORD PTR [rip+0x50c3],0x0        # 337c97088 <_head_lib64_libkernel32_a-0x1f78>
   337c91fc2:	00 00 00 
   337c91fc5:	ff 15 35 71 00 00    	call   QWORD PTR [rip+0x7135]        # 337c99100 <__IAT_start__>
   337c91fcb:	e9 72 ff ff ff       	jmp    337c91f42 <.text+0xf42>
   337c91fd0:	e8 3b 04 00 00       	call   337c92410 <.text+0x1410>
   337c91fd5:	b8 01 00 00 00       	mov    eax,0x1
   337c91fda:	48 83 c4 28          	add    rsp,0x28
   337c91fde:	5b                   	pop    rbx
   337c91fdf:	5d                   	pop    rbp
   337c91fe0:	c3                   	ret
   337c91fe1:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
   337c91fe8:	e8 83 fd ff ff       	call   337c91d70 <.text+0xd70>
   337c91fed:	eb 8b                	jmp    337c91f7a <.text+0xf7a>
   337c91fef:	90                   	nop
   337c91ff0:	48 8d 0d a9 50 00 00 	lea    rcx,[rip+0x50a9]        # 337c970a0 <_head_lib64_libkernel32_a-0x1f60>
   337c91ff7:	ff 15 1b 71 00 00    	call   QWORD PTR [rip+0x711b]        # 337c99118 <__imp_InitializeCriticalSection>
   337c91ffd:	e9 36 ff ff ff       	jmp    337c91f38 <.text+0xf38>
   337c92002:	90                   	nop
   337c92003:	90                   	nop
   337c92004:	90                   	nop
   337c92005:	90                   	nop
   337c92006:	90                   	nop
   337c92007:	90                   	nop
   337c92008:	90                   	nop
   337c92009:	90                   	nop
   337c9200a:	90                   	nop
   337c9200b:	90                   	nop
   337c9200c:	90                   	nop
   337c9200d:	90                   	nop
   337c9200e:	90                   	nop
   337c9200f:	90                   	nop
   337c92010:	31 c0                	xor    eax,eax
   337c92012:	66 81 39 4d 5a       	cmp    WORD PTR [rcx],0x5a4d
   337c92017:	75 0f                	jne    337c92028 <.text+0x1028>
   337c92019:	48 63 51 3c          	movsxd rdx,DWORD PTR [rcx+0x3c]
   337c9201d:	48 01 d1             	add    rcx,rdx
   337c92020:	81 39 50 45 00 00    	cmp    DWORD PTR [rcx],0x4550
   337c92026:	74 08                	je     337c92030 <.text+0x1030>
   337c92028:	c3                   	ret
   337c92029:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
   337c92030:	31 c0                	xor    eax,eax
   337c92032:	66 81 79 18 0b 02    	cmp    WORD PTR [rcx+0x18],0x20b
   337c92038:	0f 94 c0             	sete   al
   337c9203b:	c3                   	ret
   337c9203c:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
   337c92040:	48 63 41 3c          	movsxd rax,DWORD PTR [rcx+0x3c]
   337c92044:	48 01 c1             	add    rcx,rax
   337c92047:	0f b7 41 14          	movzx  eax,WORD PTR [rcx+0x14]
   337c9204b:	44 0f b7 41 06       	movzx  r8d,WORD PTR [rcx+0x6]
   337c92050:	48 8d 44 01 18       	lea    rax,[rcx+rax*1+0x18]
   337c92055:	66 45 85 c0          	test   r8w,r8w
   337c92059:	74 32                	je     337c9208d <.text+0x108d>
   337c9205b:	41 8d 48 ff          	lea    ecx,[r8-0x1]
   337c9205f:	48 8d 0c 89          	lea    rcx,[rcx+rcx*4]
   337c92063:	4c 8d 4c c8 28       	lea    r9,[rax+rcx*8+0x28]
   337c92068:	0f 1f 84 00 00 00 00 	nop    DWORD PTR [rax+rax*1+0x0]
   337c9206f:	00 
   337c92070:	44 8b 40 0c          	mov    r8d,DWORD PTR [rax+0xc]
   337c92074:	4c 89 c1             	mov    rcx,r8
   337c92077:	4c 39 c2             	cmp    rdx,r8
   337c9207a:	72 08                	jb     337c92084 <.text+0x1084>
   337c9207c:	03 48 08             	add    ecx,DWORD PTR [rax+0x8]
   337c9207f:	48 39 ca             	cmp    rdx,rcx
   337c92082:	72 0b                	jb     337c9208f <.text+0x108f>
   337c92084:	48 83 c0 28          	add    rax,0x28
   337c92088:	4c 39 c8             	cmp    rax,r9
   337c9208b:	75 e3                	jne    337c92070 <.text+0x1070>
   337c9208d:	31 c0                	xor    eax,eax
   337c9208f:	c3                   	ret
   337c92090:	55                   	push   rbp
   337c92091:	57                   	push   rdi
   337c92092:	56                   	push   rsi
   337c92093:	53                   	push   rbx
   337c92094:	48 83 ec 28          	sub    rsp,0x28
   337c92098:	48 8d 6c 24 20       	lea    rbp,[rsp+0x20]
   337c9209d:	48 89 ce             	mov    rsi,rcx
   337c920a0:	e8 cb 05 00 00       	call   337c92670 <.text+0x1670>
   337c920a5:	48 83 f8 08          	cmp    rax,0x8
   337c920a9:	77 7d                	ja     337c92128 <.text+0x1128>
   337c920ab:	48 8b 15 5e 21 00 00 	mov    rdx,QWORD PTR [rip+0x215e]        # 337c94210 <_head_lib64_libkernel32_a-0x4df0>
   337c920b2:	31 db                	xor    ebx,ebx
   337c920b4:	66 81 3a 4d 5a       	cmp    WORD PTR [rdx],0x5a4d
   337c920b9:	75 5b                	jne    337c92116 <.text+0x1116>
   337c920bb:	48 63 42 3c          	movsxd rax,DWORD PTR [rdx+0x3c]
   337c920bf:	48 01 d0             	add    rax,rdx
   337c920c2:	81 38 50 45 00 00    	cmp    DWORD PTR [rax],0x4550
   337c920c8:	75 4c                	jne    337c92116 <.text+0x1116>
   337c920ca:	66 81 78 18 0b 02    	cmp    WORD PTR [rax+0x18],0x20b
   337c920d0:	75 44                	jne    337c92116 <.text+0x1116>
   337c920d2:	0f b7 50 14          	movzx  edx,WORD PTR [rax+0x14]
   337c920d6:	48 8d 5c 10 18       	lea    rbx,[rax+rdx*1+0x18]
   337c920db:	0f b7 50 06          	movzx  edx,WORD PTR [rax+0x6]
   337c920df:	66 85 d2             	test   dx,dx
   337c920e2:	74 44                	je     337c92128 <.text+0x1128>
   337c920e4:	8d 42 ff             	lea    eax,[rdx-0x1]
   337c920e7:	48 8d 04 80          	lea    rax,[rax+rax*4]
   337c920eb:	48 8d 7c c3 28       	lea    rdi,[rbx+rax*8+0x28]
   337c920f0:	eb 0f                	jmp    337c92101 <.text+0x1101>
   337c920f2:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c920f8:	48 83 c3 28          	add    rbx,0x28
   337c920fc:	48 39 fb             	cmp    rbx,rdi
   337c920ff:	74 27                	je     337c92128 <.text+0x1128>
   337c92101:	41 b8 08 00 00 00    	mov    r8d,0x8
   337c92107:	48 89 f2             	mov    rdx,rsi
   337c9210a:	48 89 d9             	mov    rcx,rbx
   337c9210d:	e8 66 05 00 00       	call   337c92678 <.text+0x1678>
   337c92112:	85 c0                	test   eax,eax
   337c92114:	75 e2                	jne    337c920f8 <.text+0x10f8>
   337c92116:	48 89 d8             	mov    rax,rbx
   337c92119:	48 83 c4 28          	add    rsp,0x28
   337c9211d:	5b                   	pop    rbx
   337c9211e:	5e                   	pop    rsi
   337c9211f:	5f                   	pop    rdi
   337c92120:	5d                   	pop    rbp
   337c92121:	c3                   	ret
   337c92122:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c92128:	31 db                	xor    ebx,ebx
   337c9212a:	48 89 d8             	mov    rax,rbx
   337c9212d:	48 83 c4 28          	add    rsp,0x28
   337c92131:	5b                   	pop    rbx
   337c92132:	5e                   	pop    rsi
   337c92133:	5f                   	pop    rdi
   337c92134:	5d                   	pop    rbp
   337c92135:	c3                   	ret
   337c92136:	66 2e 0f 1f 84 00 00 	cs nop WORD PTR [rax+rax*1+0x0]
   337c9213d:	00 00 00 
   337c92140:	48 8b 15 c9 20 00 00 	mov    rdx,QWORD PTR [rip+0x20c9]        # 337c94210 <_head_lib64_libkernel32_a-0x4df0>
   337c92147:	31 c0                	xor    eax,eax
   337c92149:	66 81 3a 4d 5a       	cmp    WORD PTR [rdx],0x5a4d
   337c9214e:	75 10                	jne    337c92160 <.text+0x1160>
   337c92150:	4c 63 42 3c          	movsxd r8,DWORD PTR [rdx+0x3c]
   337c92154:	49 01 d0             	add    r8,rdx
   337c92157:	41 81 38 50 45 00 00 	cmp    DWORD PTR [r8],0x4550
   337c9215e:	74 08                	je     337c92168 <.text+0x1168>
   337c92160:	c3                   	ret
   337c92161:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
   337c92168:	66 41 81 78 18 0b 02 	cmp    WORD PTR [r8+0x18],0x20b
   337c9216f:	75 ef                	jne    337c92160 <.text+0x1160>
   337c92171:	41 0f b7 40 14       	movzx  eax,WORD PTR [r8+0x14]
   337c92176:	48 29 d1             	sub    rcx,rdx
   337c92179:	49 8d 44 00 18       	lea    rax,[r8+rax*1+0x18]
   337c9217e:	45 0f b7 40 06       	movzx  r8d,WORD PTR [r8+0x6]
   337c92183:	66 45 85 c0          	test   r8w,r8w
   337c92187:	74 34                	je     337c921bd <.text+0x11bd>
   337c92189:	41 8d 50 ff          	lea    edx,[r8-0x1]
   337c9218d:	48 8d 14 92          	lea    rdx,[rdx+rdx*4]
   337c92191:	4c 8d 4c d0 28       	lea    r9,[rax+rdx*8+0x28]
   337c92196:	66 2e 0f 1f 84 00 00 	cs nop WORD PTR [rax+rax*1+0x0]
   337c9219d:	00 00 00 
   337c921a0:	44 8b 40 0c          	mov    r8d,DWORD PTR [rax+0xc]
   337c921a4:	4c 89 c2             	mov    rdx,r8
   337c921a7:	4c 39 c1             	cmp    rcx,r8
   337c921aa:	72 08                	jb     337c921b4 <.text+0x11b4>
   337c921ac:	03 50 08             	add    edx,DWORD PTR [rax+0x8]
   337c921af:	48 39 d1             	cmp    rcx,rdx
   337c921b2:	72 ac                	jb     337c92160 <.text+0x1160>
   337c921b4:	48 83 c0 28          	add    rax,0x28
   337c921b8:	4c 39 c8             	cmp    rax,r9
   337c921bb:	75 e3                	jne    337c921a0 <.text+0x11a0>
   337c921bd:	31 c0                	xor    eax,eax
   337c921bf:	c3                   	ret
   337c921c0:	48 8b 05 49 20 00 00 	mov    rax,QWORD PTR [rip+0x2049]        # 337c94210 <_head_lib64_libkernel32_a-0x4df0>
   337c921c7:	31 c9                	xor    ecx,ecx
   337c921c9:	66 81 38 4d 5a       	cmp    WORD PTR [rax],0x5a4d
   337c921ce:	75 0f                	jne    337c921df <.text+0x11df>
   337c921d0:	48 63 50 3c          	movsxd rdx,DWORD PTR [rax+0x3c]
   337c921d4:	48 01 d0             	add    rax,rdx
   337c921d7:	81 38 50 45 00 00    	cmp    DWORD PTR [rax],0x4550
   337c921dd:	74 09                	je     337c921e8 <.text+0x11e8>
   337c921df:	89 c8                	mov    eax,ecx
   337c921e1:	c3                   	ret
   337c921e2:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
   337c921e8:	66 81 78 18 0b 02    	cmp    WORD PTR [rax+0x18],0x20b
   337c921ee:	75 ef                	jne    337c921df <.text+0x11df>
   337c921f0:	0f b7 48 06          	movzx  ecx,WORD PTR [rax+0x6]
   337c921f4:	89 c8                	mov    eax,ecx
   337c921f6:	c3                   	ret
   337c921f7:	66 0f 1f 84 00 00 00 	nop    WORD PTR [rax+rax*1+0x0]
   337c921fe:	00 00 
   337c92200:	4c 8b 05 09 20 00 00 	mov    r8,QWORD PTR [rip+0x2009]        # 337c94210 <_head_lib64_libkernel32_a-0x4df0>
   337c92207:	31 c0                	xor    eax,eax
   337c92209:	66 41 81 38 4d 5a    	cmp    WORD PTR [r8],0x5a4d
   337c9220f:	75 0f                	jne    337c92220 <.text+0x1220>
   337c92211:	49 63 50 3c          	movsxd rdx,DWORD PTR [r8+0x3c]
   337c92215:	4c 01 c2             	add    rdx,r8
   337c92218:	81 3a 50 45 00 00    	cmp    DWORD PTR [rdx],0x4550
   337c9221e:	74 08                	je     337c92228 <.text+0x1228>
   337c92220:	c3                   	ret
   337c92221:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
   337c92228:	66 81 7a 18 0b 02    	cmp    WORD PTR [rdx+0x18],0x20b
   337c9222e:	75 f0                	jne    337c92220 <.text+0x1220>
   337c92230:	0f b7 42 14          	movzx  eax,WORD PTR [rdx+0x14]
   337c92234:	44 0f b7 42 06       	movzx  r8d,WORD PTR [rdx+0x6]
   337c92239:	48 8d 44 02 18       	lea    rax,[rdx+rax*1+0x18]
   337c9223e:	66 45 85 c0          	test   r8w,r8w
   337c92242:	74 2c                	je     337c92270 <.text+0x1270>
   337c92244:	41 8d 50 ff          	lea    edx,[r8-0x1]
   337c92248:	48 8d 14 92          	lea    rdx,[rdx+rdx*4]
   337c9224c:	48 8d 54 d0 28       	lea    rdx,[rax+rdx*8+0x28]
   337c92251:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
   337c92258:	f6 40 27 20          	test   BYTE PTR [rax+0x27],0x20
   337c9225c:	74 09                	je     337c92267 <.text+0x1267>
   337c9225e:	48 85 c9             	test   rcx,rcx
   337c92261:	74 bd                	je     337c92220 <.text+0x1220>
   337c92263:	48 83 e9 01          	sub    rcx,0x1
   337c92267:	48 83 c0 28          	add    rax,0x28
   337c9226b:	48 39 c2             	cmp    rdx,rax
   337c9226e:	75 e8                	jne    337c92258 <.text+0x1258>
   337c92270:	31 c0                	xor    eax,eax
   337c92272:	c3                   	ret
   337c92273:	66 66 2e 0f 1f 84 00 	data16 cs nop WORD PTR [rax+rax*1+0x0]
   337c9227a:	00 00 00 00 
   337c9227e:	66 90                	xchg   ax,ax
   337c92280:	48 8b 05 89 1f 00 00 	mov    rax,QWORD PTR [rip+0x1f89]        # 337c94210 <_head_lib64_libkernel32_a-0x4df0>
   337c92287:	31 d2                	xor    edx,edx
   337c92289:	66 81 38 4d 5a       	cmp    WORD PTR [rax],0x5a4d
   337c9228e:	75 0f                	jne    337c9229f <.text+0x129f>
   337c92290:	48 63 48 3c          	movsxd rcx,DWORD PTR [rax+0x3c]
   337c92294:	48 01 c1             	add    rcx,rax
   337c92297:	81 39 50 45 00 00    	cmp    DWORD PTR [rcx],0x4550
   337c9229d:	74 09                	je     337c922a8 <.text+0x12a8>
   337c9229f:	48 89 d0             	mov    rax,rdx
   337c922a2:	c3                   	ret
   337c922a3:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
   337c922a8:	66 81 79 18 0b 02    	cmp    WORD PTR [rcx+0x18],0x20b
   337c922ae:	48 0f 44 d0          	cmove  rdx,rax
   337c922b2:	48 89 d0             	mov    rax,rdx
   337c922b5:	c3                   	ret
   337c922b6:	66 2e 0f 1f 84 00 00 	cs nop WORD PTR [rax+rax*1+0x0]
   337c922bd:	00 00 00 
   337c922c0:	48 8b 15 49 1f 00 00 	mov    rdx,QWORD PTR [rip+0x1f49]        # 337c94210 <_head_lib64_libkernel32_a-0x4df0>
   337c922c7:	31 c0                	xor    eax,eax
   337c922c9:	66 81 3a 4d 5a       	cmp    WORD PTR [rdx],0x5a4d
   337c922ce:	75 10                	jne    337c922e0 <.text+0x12e0>
   337c922d0:	4c 63 42 3c          	movsxd r8,DWORD PTR [rdx+0x3c]
   337c922d4:	49 01 d0             	add    r8,rdx
   337c922d7:	41 81 38 50 45 00 00 	cmp    DWORD PTR [r8],0x4550
   337c922de:	74 08                	je     337c922e8 <.text+0x12e8>
   337c922e0:	c3                   	ret
   337c922e1:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
   337c922e8:	66 41 81 78 18 0b 02 	cmp    WORD PTR [r8+0x18],0x20b
   337c922ef:	75 ef                	jne    337c922e0 <.text+0x12e0>
   337c922f1:	48 29 d1             	sub    rcx,rdx
   337c922f4:	45 0f b7 48 06       	movzx  r9d,WORD PTR [r8+0x6]
   337c922f9:	41 0f b7 50 14       	movzx  edx,WORD PTR [r8+0x14]
   337c922fe:	49 8d 54 10 18       	lea    rdx,[r8+rdx*1+0x18]
   337c92303:	66 45 85 c9          	test   r9w,r9w
   337c92307:	74 d7                	je     337c922e0 <.text+0x12e0>
   337c92309:	41 8d 41 ff          	lea    eax,[r9-0x1]
   337c9230d:	48 8d 04 80          	lea    rax,[rax+rax*4]
   337c92311:	4c 8d 4c c2 28       	lea    r9,[rdx+rax*8+0x28]
   337c92316:	66 2e 0f 1f 84 00 00 	cs nop WORD PTR [rax+rax*1+0x0]
   337c9231d:	00 00 00 
   337c92320:	44 8b 42 0c          	mov    r8d,DWORD PTR [rdx+0xc]
   337c92324:	4c 89 c0             	mov    rax,r8
   337c92327:	4c 39 c1             	cmp    rcx,r8
   337c9232a:	72 08                	jb     337c92334 <.text+0x1334>
   337c9232c:	03 42 08             	add    eax,DWORD PTR [rdx+0x8]
   337c9232f:	48 39 c1             	cmp    rcx,rax
   337c92332:	72 0c                	jb     337c92340 <.text+0x1340>
   337c92334:	48 83 c2 28          	add    rdx,0x28
   337c92338:	4c 39 ca             	cmp    rdx,r9
   337c9233b:	75 e3                	jne    337c92320 <.text+0x1320>
   337c9233d:	31 c0                	xor    eax,eax
   337c9233f:	c3                   	ret
   337c92340:	8b 42 24             	mov    eax,DWORD PTR [rdx+0x24]
   337c92343:	f7 d0                	not    eax
   337c92345:	c1 e8 1f             	shr    eax,0x1f
   337c92348:	c3                   	ret
   337c92349:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
   337c92350:	4c 8b 1d b9 1e 00 00 	mov    r11,QWORD PTR [rip+0x1eb9]        # 337c94210 <_head_lib64_libkernel32_a-0x4df0>
   337c92357:	45 31 c0             	xor    r8d,r8d
   337c9235a:	66 41 81 3b 4d 5a    	cmp    WORD PTR [r11],0x5a4d
   337c92360:	41 89 ca             	mov    r10d,ecx
   337c92363:	75 0f                	jne    337c92374 <.text+0x1374>
   337c92365:	49 63 4b 3c          	movsxd rcx,DWORD PTR [r11+0x3c]
   337c92369:	4c 01 d9             	add    rcx,r11
   337c9236c:	81 39 50 45 00 00    	cmp    DWORD PTR [rcx],0x4550
   337c92372:	74 0c                	je     337c92380 <.text+0x1380>
   337c92374:	4c 89 c0             	mov    rax,r8
   337c92377:	c3                   	ret
   337c92378:	0f 1f 84 00 00 00 00 	nop    DWORD PTR [rax+rax*1+0x0]
   337c9237f:	00 
   337c92380:	66 81 79 18 0b 02    	cmp    WORD PTR [rcx+0x18],0x20b
   337c92386:	75 ec                	jne    337c92374 <.text+0x1374>
   337c92388:	8b 81 90 00 00 00    	mov    eax,DWORD PTR [rcx+0x90]
   337c9238e:	85 c0                	test   eax,eax
   337c92390:	74 e2                	je     337c92374 <.text+0x1374>
   337c92392:	0f b7 51 14          	movzx  edx,WORD PTR [rcx+0x14]
   337c92396:	44 0f b7 49 06       	movzx  r9d,WORD PTR [rcx+0x6]
   337c9239b:	48 8d 54 11 18       	lea    rdx,[rcx+rdx*1+0x18]
   337c923a0:	66 45 85 c9          	test   r9w,r9w
   337c923a4:	74 ce                	je     337c92374 <.text+0x1374>
   337c923a6:	41 8d 49 ff          	lea    ecx,[r9-0x1]
   337c923aa:	48 8d 0c 89          	lea    rcx,[rcx+rcx*4]
   337c923ae:	4c 8d 4c ca 28       	lea    r9,[rdx+rcx*8+0x28]
   337c923b3:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
   337c923b8:	44 8b 42 0c          	mov    r8d,DWORD PTR [rdx+0xc]
   337c923bc:	4c 89 c1             	mov    rcx,r8
   337c923bf:	4c 39 c0             	cmp    rax,r8
   337c923c2:	72 08                	jb     337c923cc <.text+0x13cc>
   337c923c4:	03 4a 08             	add    ecx,DWORD PTR [rdx+0x8]
   337c923c7:	48 39 c8             	cmp    rax,rcx
   337c923ca:	72 14                	jb     337c923e0 <.text+0x13e0>
   337c923cc:	48 83 c2 28          	add    rdx,0x28
   337c923d0:	49 39 d1             	cmp    r9,rdx
   337c923d3:	75 e3                	jne    337c923b8 <.text+0x13b8>
   337c923d5:	45 31 c0             	xor    r8d,r8d
   337c923d8:	4c 89 c0             	mov    rax,r8
   337c923db:	c3                   	ret
   337c923dc:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
   337c923e0:	4c 01 d8             	add    rax,r11
   337c923e3:	eb 0b                	jmp    337c923f0 <.text+0x13f0>
   337c923e5:	0f 1f 00             	nop    DWORD PTR [rax]
   337c923e8:	41 83 ea 01          	sub    r10d,0x1
   337c923ec:	48 83 c0 14          	add    rax,0x14
   337c923f0:	8b 48 04             	mov    ecx,DWORD PTR [rax+0x4]
   337c923f3:	85 c9                	test   ecx,ecx
   337c923f5:	75 07                	jne    337c923fe <.text+0x13fe>
   337c923f7:	8b 50 0c             	mov    edx,DWORD PTR [rax+0xc]
   337c923fa:	85 d2                	test   edx,edx
   337c923fc:	74 d7                	je     337c923d5 <.text+0x13d5>
   337c923fe:	45 85 d2             	test   r10d,r10d
   337c92401:	7f e5                	jg     337c923e8 <.text+0x13e8>
   337c92403:	44 8b 40 0c          	mov    r8d,DWORD PTR [rax+0xc]
   337c92407:	4d 01 d8             	add    r8,r11
   337c9240a:	4c 89 c0             	mov    rax,r8
   337c9240d:	c3                   	ret
   337c9240e:	90                   	nop
   337c9240f:	90                   	nop
   337c92410:	db e3                	fninit
   337c92412:	c3                   	ret
   337c92413:	90                   	nop
   337c92414:	90                   	nop
   337c92415:	90                   	nop
   337c92416:	90                   	nop
   337c92417:	90                   	nop
   337c92418:	90                   	nop
   337c92419:	90                   	nop
   337c9241a:	90                   	nop
   337c9241b:	90                   	nop
   337c9241c:	90                   	nop
   337c9241d:	90                   	nop
   337c9241e:	90                   	nop
   337c9241f:	90                   	nop
   337c92420:	51                   	push   rcx
   337c92421:	50                   	push   rax
   337c92422:	48 3d 00 10 00 00    	cmp    rax,0x1000
   337c92428:	48 8d 4c 24 18       	lea    rcx,[rsp+0x18]
   337c9242d:	72 19                	jb     337c92448 <.text+0x1448>
   337c9242f:	48 81 e9 00 10 00 00 	sub    rcx,0x1000
   337c92436:	48 83 09 00          	or     QWORD PTR [rcx],0x0
   337c9243a:	48 2d 00 10 00 00    	sub    rax,0x1000
   337c92440:	48 3d 00 10 00 00    	cmp    rax,0x1000
   337c92446:	77 e7                	ja     337c9242f <.text+0x142f>
   337c92448:	48 29 c1             	sub    rcx,rax
   337c9244b:	48 83 09 00          	or     QWORD PTR [rcx],0x0
   337c9244f:	58                   	pop    rax
   337c92450:	59                   	pop    rcx
   337c92451:	c3                   	ret
   337c92452:	90                   	nop
   337c92453:	90                   	nop
   337c92454:	90                   	nop
   337c92455:	90                   	nop
   337c92456:	90                   	nop
   337c92457:	90                   	nop
   337c92458:	90                   	nop
   337c92459:	90                   	nop
   337c9245a:	90                   	nop
   337c9245b:	90                   	nop
   337c9245c:	90                   	nop
   337c9245d:	90                   	nop
   337c9245e:	90                   	nop
   337c9245f:	90                   	nop
   337c92460:	b8 01 00 00 00       	mov    eax,0x1
   337c92465:	c3                   	ret
   337c92466:	90                   	nop
   337c92467:	90                   	nop
   337c92468:	90                   	nop
   337c92469:	90                   	nop
   337c9246a:	90                   	nop
   337c9246b:	90                   	nop
   337c9246c:	90                   	nop
   337c9246d:	90                   	nop
   337c9246e:	90                   	nop
   337c9246f:	90                   	nop
   337c92470:	b8 01 00 00 00       	mov    eax,0x1
   337c92475:	c3                   	ret
   337c92476:	90                   	nop
   337c92477:	90                   	nop
   337c92478:	90                   	nop
   337c92479:	90                   	nop
   337c9247a:	90                   	nop
   337c9247b:	90                   	nop
   337c9247c:	90                   	nop
   337c9247d:	90                   	nop
   337c9247e:	90                   	nop
   337c9247f:	90                   	nop
   337c92480:	55                   	push   rbp
   337c92481:	53                   	push   rbx
   337c92482:	48 83 ec 28          	sub    rsp,0x28
   337c92486:	48 8d 6c 24 20       	lea    rbp,[rsp+0x20]
   337c9248b:	89 cb                	mov    ebx,ecx
   337c9248d:	e8 8e 01 00 00       	call   337c92620 <.text+0x1620>
   337c92492:	89 d9                	mov    ecx,ebx
   337c92494:	48 8d 14 49          	lea    rdx,[rcx+rcx*2]
   337c92498:	48 c1 e2 04          	shl    rdx,0x4
   337c9249c:	48 01 d0             	add    rax,rdx
   337c9249f:	48 83 c4 28          	add    rsp,0x28
   337c924a3:	5b                   	pop    rbx
   337c924a4:	5d                   	pop    rbp
   337c924a5:	c3                   	ret
   337c924a6:	90                   	nop
   337c924a7:	90                   	nop
   337c924a8:	90                   	nop
   337c924a9:	90                   	nop
   337c924aa:	90                   	nop
   337c924ab:	90                   	nop
   337c924ac:	90                   	nop
   337c924ad:	90                   	nop
   337c924ae:	90                   	nop
   337c924af:	90                   	nop
   337c924b0:	48 85 c9             	test   rcx,rcx
   337c924b3:	74 12                	je     337c924c7 <.text+0x14c7>
   337c924b5:	66 0f ef c0          	pxor   xmm0,xmm0
   337c924b9:	31 c0                	xor    eax,eax
   337c924bb:	48 c7 41 10 00 00 00 	mov    QWORD PTR [rcx+0x10],0x0
   337c924c2:	00 
   337c924c3:	0f 11 01             	movups XMMWORD PTR [rcx],xmm0
   337c924c6:	c3                   	ret
   337c924c7:	b8 ff ff ff ff       	mov    eax,0xffffffff
   337c924cc:	c3                   	ret
   337c924cd:	0f 1f 00             	nop    DWORD PTR [rax]
   337c924d0:	55                   	push   rbp
   337c924d1:	41 54                	push   r12
   337c924d3:	57                   	push   rdi
   337c924d4:	56                   	push   rsi
   337c924d5:	53                   	push   rbx
   337c924d6:	48 83 ec 20          	sub    rsp,0x20
   337c924da:	48 8d 6c 24 20       	lea    rbp,[rsp+0x20]
   337c924df:	48 89 cb             	mov    rbx,rcx
   337c924e2:	48 89 d7             	mov    rdi,rdx
   337c924e5:	48 85 c9             	test   rcx,rcx
   337c924e8:	0f 84 b2 00 00 00    	je     337c925a0 <.text+0x15a0>
   337c924ee:	b9 08 00 00 00       	mov    ecx,0x8
   337c924f3:	e8 40 01 00 00       	call   337c92638 <.text+0x1638>
   337c924f8:	48 83 3b 00          	cmp    QWORD PTR [rbx],0x0
   337c924fc:	74 6a                	je     337c92568 <.text+0x1568>
   337c924fe:	48 8b 53 08          	mov    rdx,QWORD PTR [rbx+0x8]
   337c92502:	48 8b 43 10          	mov    rax,QWORD PTR [rbx+0x10]
   337c92506:	48 39 c2             	cmp    rdx,rax
   337c92509:	74 25                	je     337c92530 <.text+0x1530>
   337c9250b:	48 8d 42 08          	lea    rax,[rdx+0x8]
   337c9250f:	b9 08 00 00 00       	mov    ecx,0x8
   337c92514:	48 89 43 08          	mov    QWORD PTR [rbx+0x8],rax
   337c92518:	48 89 3a             	mov    QWORD PTR [rdx],rdi
   337c9251b:	e8 20 01 00 00       	call   337c92640 <.text+0x1640>
   337c92520:	31 c0                	xor    eax,eax
   337c92522:	48 83 c4 20          	add    rsp,0x20
   337c92526:	5b                   	pop    rbx
   337c92527:	5e                   	pop    rsi
   337c92528:	5f                   	pop    rdi
   337c92529:	41 5c                	pop    r12
   337c9252b:	5d                   	pop    rbp
   337c9252c:	c3                   	ret
   337c9252d:	0f 1f 00             	nop    DWORD PTR [rax]
   337c92530:	48 8b 0b             	mov    rcx,QWORD PTR [rbx]
   337c92533:	48 89 d6             	mov    rsi,rdx
   337c92536:	48 29 ce             	sub    rsi,rcx
   337c92539:	49 89 f4             	mov    r12,rsi
   337c9253c:	49 c1 fc 03          	sar    r12,0x3
   337c92540:	49 c1 e4 04          	shl    r12,0x4
   337c92544:	4c 89 e2             	mov    rdx,r12
   337c92547:	e8 1c 01 00 00       	call   337c92668 <.text+0x1668>
   337c9254c:	48 85 c0             	test   rax,rax
   337c9254f:	74 45                	je     337c92596 <.text+0x1596>
   337c92551:	48 89 03             	mov    QWORD PTR [rbx],rax
   337c92554:	48 8d 14 30          	lea    rdx,[rax+rsi*1]
   337c92558:	4c 01 e0             	add    rax,r12
   337c9255b:	48 89 43 10          	mov    QWORD PTR [rbx+0x10],rax
   337c9255f:	eb aa                	jmp    337c9250b <.text+0x150b>
   337c92561:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
   337c92568:	ba 08 00 00 00       	mov    edx,0x8
   337c9256d:	b9 20 00 00 00       	mov    ecx,0x20
   337c92572:	e8 d9 00 00 00       	call   337c92650 <.text+0x1650>
   337c92577:	48 89 03             	mov    QWORD PTR [rbx],rax
   337c9257a:	48 89 c2             	mov    rdx,rax
   337c9257d:	48 85 c0             	test   rax,rax
   337c92580:	74 14                	je     337c92596 <.text+0x1596>
   337c92582:	48 89 43 08          	mov    QWORD PTR [rbx+0x8],rax
   337c92586:	48 8d 80 00 01 00 00 	lea    rax,[rax+0x100]
   337c9258d:	48 89 43 10          	mov    QWORD PTR [rbx+0x10],rax
   337c92591:	e9 70 ff ff ff       	jmp    337c92506 <.text+0x1506>
   337c92596:	b9 08 00 00 00       	mov    ecx,0x8
   337c9259b:	e8 a0 00 00 00       	call   337c92640 <.text+0x1640>
   337c925a0:	83 c8 ff             	or     eax,0xffffffff
   337c925a3:	e9 7a ff ff ff       	jmp    337c92522 <.text+0x1522>
   337c925a8:	0f 1f 84 00 00 00 00 	nop    DWORD PTR [rax+rax*1+0x0]
   337c925af:	00 
   337c925b0:	55                   	push   rbp
   337c925b1:	57                   	push   rdi
   337c925b2:	56                   	push   rsi
   337c925b3:	53                   	push   rbx
   337c925b4:	48 83 ec 28          	sub    rsp,0x28
   337c925b8:	48 8d 6c 24 20       	lea    rbp,[rsp+0x20]
   337c925bd:	48 89 cf             	mov    rdi,rcx
   337c925c0:	b9 08 00 00 00       	mov    ecx,0x8
   337c925c5:	e8 6e 00 00 00       	call   337c92638 <.text+0x1638>
   337c925ca:	48 8b 37             	mov    rsi,QWORD PTR [rdi]
   337c925cd:	66 0f ef c0          	pxor   xmm0,xmm0
   337c925d1:	48 8b 5f 08          	mov    rbx,QWORD PTR [rdi+0x8]
   337c925d5:	48 c7 47 10 00 00 00 	mov    QWORD PTR [rdi+0x10],0x0
   337c925dc:	00 
   337c925dd:	b9 08 00 00 00       	mov    ecx,0x8
   337c925e2:	0f 11 07             	movups XMMWORD PTR [rdi],xmm0
   337c925e5:	e8 56 00 00 00       	call   337c92640 <.text+0x1640>
   337c925ea:	48 85 f6             	test   rsi,rsi
   337c925ed:	74 24                	je     337c92613 <.text+0x1613>
   337c925ef:	48 83 eb 08          	sub    rbx,0x8
   337c925f3:	48 39 f3             	cmp    rbx,rsi
   337c925f6:	72 13                	jb     337c9260b <.text+0x160b>
   337c925f8:	48 8b 03             	mov    rax,QWORD PTR [rbx]
   337c925fb:	48 85 c0             	test   rax,rax
   337c925fe:	74 ef                	je     337c925ef <.text+0x15ef>
   337c92600:	ff d0                	call   rax
   337c92602:	48 83 eb 08          	sub    rbx,0x8
   337c92606:	48 39 f3             	cmp    rbx,rsi
   337c92609:	73 ed                	jae    337c925f8 <.text+0x15f8>
   337c9260b:	48 89 f1             	mov    rcx,rsi
   337c9260e:	e8 45 00 00 00       	call   337c92658 <.text+0x1658>
   337c92613:	31 c0                	xor    eax,eax
   337c92615:	48 83 c4 28          	add    rsp,0x28
   337c92619:	5b                   	pop    rbx
   337c9261a:	5e                   	pop    rsi
   337c9261b:	5f                   	pop    rdi
   337c9261c:	5d                   	pop    rbp
   337c9261d:	c3                   	ret
   337c9261e:	90                   	nop
   337c9261f:	90                   	nop
   337c92620:	ff 25 2a 6b 00 00    	jmp    QWORD PTR [rip+0x6b2a]        # 337c99150 <__imp___iob_func>
   337c92626:	90                   	nop
   337c92627:	90                   	nop
   337c92628:	ff 25 2a 6b 00 00    	jmp    QWORD PTR [rip+0x6b2a]        # 337c99158 <__imp__amsg_exit>
   337c9262e:	90                   	nop
   337c9262f:	90                   	nop
   337c92630:	ff 25 2a 6b 00 00    	jmp    QWORD PTR [rip+0x6b2a]        # 337c99160 <__imp__initterm>
   337c92636:	90                   	nop
   337c92637:	90                   	nop
   337c92638:	ff 25 2a 6b 00 00    	jmp    QWORD PTR [rip+0x6b2a]        # 337c99168 <__imp__lock>
   337c9263e:	90                   	nop
   337c9263f:	90                   	nop
   337c92640:	ff 25 2a 6b 00 00    	jmp    QWORD PTR [rip+0x6b2a]        # 337c99170 <__imp__unlock>
   337c92646:	90                   	nop
   337c92647:	90                   	nop
   337c92648:	ff 25 2a 6b 00 00    	jmp    QWORD PTR [rip+0x6b2a]        # 337c99178 <__imp_abort>
   337c9264e:	90                   	nop
   337c9264f:	90                   	nop
   337c92650:	ff 25 2a 6b 00 00    	jmp    QWORD PTR [rip+0x6b2a]        # 337c99180 <__imp_calloc>
   337c92656:	90                   	nop
   337c92657:	90                   	nop
   337c92658:	ff 25 2a 6b 00 00    	jmp    QWORD PTR [rip+0x6b2a]        # 337c99188 <__imp_free>
   337c9265e:	90                   	nop
   337c9265f:	90                   	nop
   337c92660:	ff 25 2a 6b 00 00    	jmp    QWORD PTR [rip+0x6b2a]        # 337c99190 <__imp_fwrite>
   337c92666:	90                   	nop
   337c92667:	90                   	nop
   337c92668:	ff 25 2a 6b 00 00    	jmp    QWORD PTR [rip+0x6b2a]        # 337c99198 <__imp_realloc>
   337c9266e:	90                   	nop
   337c9266f:	90                   	nop
   337c92670:	ff 25 2a 6b 00 00    	jmp    QWORD PTR [rip+0x6b2a]        # 337c991a0 <__imp_strlen>
   337c92676:	90                   	nop
   337c92677:	90                   	nop
   337c92678:	ff 25 2a 6b 00 00    	jmp    QWORD PTR [rip+0x6b2a]        # 337c991a8 <__imp_strncmp>
   337c9267e:	90                   	nop
   337c9267f:	90                   	nop
   337c92680:	ff 25 2a 6b 00 00    	jmp    QWORD PTR [rip+0x6b2a]        # 337c991b0 <__imp_vfprintf>
   337c92686:	90                   	nop
   337c92687:	90                   	nop
   337c92688:	0f 1f 84 00 00 00 00 	nop    DWORD PTR [rax+rax*1+0x0]
   337c9268f:	00 
   337c92690:	ff 25 aa 6a 00 00    	jmp    QWORD PTR [rip+0x6aaa]        # 337c99140 <__imp_VirtualQuery>
   337c92696:	90                   	nop
   337c92697:	90                   	nop
   337c92698:	ff 25 9a 6a 00 00    	jmp    QWORD PTR [rip+0x6a9a]        # 337c99138 <__imp_VirtualProtect>
   337c9269e:	90                   	nop
   337c9269f:	90                   	nop
   337c926a0:	ff 25 8a 6a 00 00    	jmp    QWORD PTR [rip+0x6a8a]        # 337c99130 <__imp_TlsGetValue>
   337c926a6:	90                   	nop
   337c926a7:	90                   	nop
   337c926a8:	ff 25 7a 6a 00 00    	jmp    QWORD PTR [rip+0x6a7a]        # 337c99128 <__imp_Sleep>
   337c926ae:	90                   	nop
   337c926af:	90                   	nop
   337c926b0:	ff 25 6a 6a 00 00    	jmp    QWORD PTR [rip+0x6a6a]        # 337c99120 <__imp_LeaveCriticalSection>
   337c926b6:	90                   	nop
   337c926b7:	90                   	nop
   337c926b8:	ff 25 5a 6a 00 00    	jmp    QWORD PTR [rip+0x6a5a]        # 337c99118 <__imp_InitializeCriticalSection>
   337c926be:	90                   	nop
   337c926bf:	90                   	nop
   337c926c0:	ff 25 4a 6a 00 00    	jmp    QWORD PTR [rip+0x6a4a]        # 337c99110 <__imp_GetLastError>
   337c926c6:	90                   	nop
   337c926c7:	90                   	nop
   337c926c8:	ff 25 3a 6a 00 00    	jmp    QWORD PTR [rip+0x6a3a]        # 337c99108 <__imp_EnterCriticalSection>
   337c926ce:	90                   	nop
   337c926cf:	90                   	nop
   337c926d0:	ff 25 2a 6a 00 00    	jmp    QWORD PTR [rip+0x6a2a]        # 337c99100 <__IAT_start__>
   337c926d6:	90                   	nop
   337c926d7:	90                   	nop
   337c926d8:	0f 1f 84 00 00 00 00 	nop    DWORD PTR [rax+rax*1+0x0]
   337c926df:	00 
   337c926e0:	e9 8b ec ff ff       	jmp    337c91370 <.text+0x370>
   337c926e5:	90                   	nop
   337c926e6:	90                   	nop
   337c926e7:	90                   	nop
   337c926e8:	90                   	nop
   337c926e9:	90                   	nop
   337c926ea:	90                   	nop
   337c926eb:	90                   	nop
   337c926ec:	90                   	nop
   337c926ed:	90                   	nop
   337c926ee:	90                   	nop
   337c926ef:	90                   	nop
   337c926f0:	ff                   	(bad)
   337c926f1:	ff                   	(bad)
   337c926f2:	ff                   	(bad)
   337c926f3:	ff                   	(bad)
   337c926f4:	ff                   	(bad)
   337c926f5:	ff                   	(bad)
   337c926f6:	ff                   	(bad)
   337c926f7:	ff e0                	jmp    rax
   337c926f9:	26 c9                	es leave
   337c926fb:	37                   	(bad)
   337c926fc:	03 00                	add    eax,DWORD PTR [rax]
	...
   337c92706:	00 00                	add    BYTE PTR [rax],al
   337c92708:	ff                   	(bad)
   337c92709:	ff                   	(bad)
   337c9270a:	ff                   	(bad)
   337c9270b:	ff                   	(bad)
   337c9270c:	ff                   	(bad)
   337c9270d:	ff                   	(bad)
   337c9270e:	ff                   	(bad)
   337c9270f:	ff 00                	inc    DWORD PTR [rax]
   337c92711:	00 00                	add    BYTE PTR [rax],al
   337c92713:	00 00                	add    BYTE PTR [rax],al
   337c92715:	00 00                	add    BYTE PTR [rax],al
	...
