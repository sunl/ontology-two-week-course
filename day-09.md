# 第 9 天：Protégé、推理机和开放世界假设

- 第 9 天 / 共 14 天
- 预计用时：核心约 65 分钟（主题 18 分钟，阅读 7 分钟，练习 35 分钟，自测 5 分钟）；选做另加 20 分钟
- 今天需要在你自己的电脑上装 Protégé Desktop。装不了也没关系，练习里有一条只用 Python 的替代路径

## 主题

### Protégé 是什么

**Protégé** 是斯坦福大学出的免费本体编辑器，是这个领域用得最广的图形工具。它能打开和保存 Turtle 文件，能把类的层级画成树，还内置了**推理机**（reasoner）。AWS Context 的文档提到，用 Protégé 这类工具写的本体可以直接上传（见 [Bring your own ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-byo.html)）。

昨天用的 owlrl 也是推理机，只是能力有限。Protégé 自带的 HermiT 实现了完整的 OWL 2 推理，能做两件事：

1. **归类**：算出每个个体属于哪些类，每个类是哪些类的子类。昨天"o9001 是待处理订单"就是归类。
2. **查矛盾**：检查本体加数据有没有逻辑冲突。有冲突叫**不一致**（inconsistent）。

### 开放世界假设

这是从数据库转过来的人最需要重新适应的一点。

数据库用的是**封闭世界假设**（Closed World Assumption）：库里没有的，就是假的。订单表里某一行的客户列是空的，这个订单就是没有客户。

OWL 用的是**开放世界假设**（Open World Assumption，简称 OWA）：没写出来的，只是**不知道**，不等于假。

来看两个实验。实验文件是 [examples/day09/owa-demo.ttl](examples/day09/owa-demo.ttl)：

```turtle
@prefix shop: <https://example.org/shop#> .

# 实验 1：这个订单没写下单客户
shop:o9100 a shop:Order ;
    shop:orderId "O9100" ;
    shop:status "pending" ;
    shop:total 10.00 .

# 实验 2：这个订单写了两位下单客户
shop:o9101 a shop:Order ;
    shop:orderId "O9101" ;
    shop:placedBy shop:c001 , shop:c002 ;
    shop:status "paid" ;
    shop:total 20.00 .
```

昨天的本体里有两条规则：每个订单都有一位下单客户（限制），一个订单最多一位下单客户（函数型属性）。直觉上，这两个订单都"违规"了。把它和昨天的本体、第 4 天的数据一起做推理，结果里多了这几行：

```
shop:c001 owl:sameAs shop:c002
shop:c002 owl:sameAs shop:c001
shop:o9100 rdf:type shop:PendingOrder
```

没有任何报错。

**实验 1（没写客户）**：推理机不抱怨。在开放世界里，"每个订单都有一位下单客户"加上"没写客户"，结论是"它有客户，只是我们不知道是谁"。o9100 还被正常归类成了待处理订单。

**实验 2（两位客户）**：推理机也不抱怨，反而得出 `c001 owl:sameAs c002`：林小雨和周明是同一个人。推理的过程是：`placedBy` 最多一个值，现在有两个，那这两个名字指的一定是同一个东西。

### 没有唯一名假设

实验 2 能得出那个结论，是因为 OWL 还有第二个和数据库不同的地方：**不同的名字不一定是不同的东西**。数据库里两个不同的主键就是两行。OWL 里 `shop:c001` 和 `shop:c002` 只是两个名字，除非你明说它们不同，否则它们可能指同一个个体。

明说的写法是 `owl:differentFrom`（[examples/day09/different.ttl](examples/day09/different.ttl)）：

```turtle
shop:c001 owl:differentFrom shop:c002 .
```

加上这一句再推理，推理机终于报告了矛盾（输出里有几行类似的信息，下面是其中一行）：

```
发现矛盾: 'sameAs' and 'differentFrom' cannot be used on the same subject-object pair: (https://example.org/shop#c001, https://example.org/shop#c002)
```

现在事实之间真的冲突了：函数型属性要求它们相同，你又声明它们不同。

### 这对你意味着什么

| 你想做的事 | OWL 推理机的表现 | 该用什么 |
|---|---|---|
| 检查"订单必须填客户" | 不报错，认为客户存在但未知 | SHACL（明天） |
| 检查"订单只能有一位客户" | 不报错，推出两位客户是同一人 | SHACL（明天） |
| 根据状态自动归类订单 | 能做 | OWL |
| 发现"既是实体商品又是数字商品"这种逻辑冲突 | 能做 | OWL |

一句话：**OWL 用来表达含义和推出新知识，不是用来做数据校验的。** 很多人第一次用 OWL 的失望都来自把它当成校验工具。

## 阅读

| 资料 | 读哪里 | 必读/选读 | 用时 |
|---|---|---|---|
| [OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) | 第 3 节 [Modeling Knowledge: Basic Notions](https://www.w3.org/TR/owl2-primer/#Modeling_Knowledge:_Basic_Notions)，讲推理、一致性这些基本概念 | 必读 | 4 分钟 |
| 同上 | [4.7 Equality and Inequality of Individuals](https://www.w3.org/TR/owl2-primer/#Equality_and_Inequality_of_Individuals)，讲 `sameAs` 和 `differentFrom` | 必读 | 3 分钟 |
| [New Protégé Pizza Tutorial](https://www.michaeldebellis.com/post/new-protege-pizza-tutorial)（Michael DeBellis，页面上有教程 PDF 的链接） | 教程里讲安装 Protégé、建类、使用推理机的章节。它用披萨做例子，从零带你点一遍界面 | 选读 | 30 分钟以上 |
| [Protégé 官网](https://protege.stanford.edu/) | 下载页 | 练习要用 | |

## 练习

### 路径 A：用 Protégé（推荐）

#### 第 1 步：安装（约 8 分钟）

从 [Protégé 官网](https://protege.stanford.edu/) 下载 Protégé Desktop，解压后运行。它是 Java 程序；下载页提供的平台专用包是否自带 Java 运行环境，以下载页的说明为准。

#### 第 2 步：把本体和数据合并成一个文件（约 3 分钟）

Protégé 一次打开一个文件。把 [examples/day09/merge.py](examples/day09/merge.py) 复制到工作目录：

```python
"""把多个 Turtle 文件合并成一个文件，方便在 Protégé 里一次打开。
用法: python merge.py <输出.ttl> <输入1.ttl> [输入2.ttl ...]"""
import sys
from rdflib import Graph

if len(sys.argv) < 3:
    sys.exit(__doc__)
g = Graph()
for path in sys.argv[2:]:
    g.parse(path, format="turtle")
g.serialize(destination=sys.argv[1], format="turtle")
print(f"已写入 {sys.argv[1]}，共 {len(g)} 条三元组")
```

再把 [examples/day09/owa-demo.ttl](examples/day09/owa-demo.ttl) 复制过来（如果你的客户编号不是 `c001`、`c002`，把文件里的名字换成你的），然后：

```bash
python merge.py shop-all.ttl shop.ttl shop-data.ttl owa-demo.ttl
```

#### 第 3 步：打开，看结构（约 5 分钟）

在 Protégé 里用 File → Open 打开 `shop-all.ttl`。切到 Entities 标签页：

- Classes 子页：看类的树。`PhysicalProduct` 和 `DigitalProduct` 应当在 `Product` 下面。
- Object properties 和 Data properties 子页：看你昨天分的两类属性。
- Individuals 子页：看个体。点开一个订单，右边能看到它的类型和属性值。

#### 第 4 步：跑推理机（约 6 分钟）

菜单 Reasoner → 选 HermiT → Start reasoner。推理结果会用带底色的条目显示在原有内容旁边。找这三样：

1. 点类 `PendingOrder`，看它的成员（Instances）。应当有状态为 pending 的订单，包括 `o9100`。
2. 点类 `Buyer`，看它的成员。应当是所有客户。
3. 点个体 `c001`，看有没有 "Same Individual As c002"。

#### 第 5 步：制造一个矛盾（约 4 分钟）

在 Individuals 子页选中 `c001`，在右边的 Description 里给 "Different Individuals" 加上 `c002`。再运行 Reasoner → Synchronize reasoner。Protégé 应当提示本体不一致，并可以解释原因。看完后把这条 Different Individuals 删掉。

#### 第 6 步：导出 Turtle（约 4 分钟）

File → Save as，格式选 Turtle Syntax，存成 `shop-protege.ttl`。回到命令行确认它还能被 rdflib 解析：

```bash
python parse.py shop-protege.ttl | head -1
```

这条命令有时会多打印两行 `BrokenPipeError`。这是 `head` 提前关掉管道造成的，不影响结果。

用编辑器打开看一眼：Protégé 会按自己的风格重排文件、加很多注释行，内容是等价的。所以以后要么一直手写，要么一直用 Protégé 改，不要两边来回倒。

说明：以上界面里的菜单名是按 Protégé 5 写的，本课程没有在实机上逐步核对，版本不同时名称可能略有出入。

### 路径 B：只用 Python（装不了 Protégé 时）

约 20 分钟。用昨天的 `infer.py` 重现"主题"里的三次推理：

```bash
# 1. 基线：昨天的结果
python infer.py owl shop.ttl shop-data.ttl

# 2. 加上两个实验订单
python infer.py owl shop.ttl shop-data.ttl owa-demo.ttl

# 3. 再声明两位客户是不同的人
python infer.py owl shop.ttl shop-data.ttl owa-demo.ttl different.ttl
```

`owa-demo.ttl` 和 `different.ttl` 从 [examples/day09/](examples/day09/) 复制，客户编号换成你自己的。把三次输出存成 `owa-run1.txt`、`owa-run2.txt`、`owa-run3.txt`。对照"主题"确认：第 2 次多出了 `sameAs` 和 `o9100` 的归类，没有报错；第 3 次出现"发现矛盾"。

### 最后一步：写 `d9-notes.md`（约 5 分钟，两条路径都要做）

新建 `d9-notes.md`，回答下面三个问题，和上面的文件一起交：

1. 写出一条推理机得出、而你的文件里没有直接写的事实（哪个个体属于哪个类，或哪两个个体相同），并说明它是由哪条公理推出来的。
2. 订单 `o9100` 没写下单客户，推理机为什么不报错？
3. 订单 `o9101` 写了两位下单客户，推理机得出了什么？要让它报告矛盾，需要补什么声明？

第 1 问照下面几条来（和页末"当天产出"的合格标准是同一条）：

- 写出的事实确实不在你的 `shop.ttl` 和 `shop-data.ttl` 里。
- 我重跑推理能得到它。
- 指出的公理是对的（例如"`PendingOrder` 的等价类定义"）。

### 选做：跟着披萨教程做一段（约 20 分钟）

打开 Pizza Tutorial 的 PDF，跟着它建几个类、设一次互斥、跑一次推理机。目的是熟悉 Protégé 的界面，以后看别人的本体时会用得上。

## 当天产出

走路径 A 的交：**`shop-protege.ttl`，加一个 `d9-notes.md`**。走路径 B 的交：**三个输出文件 `owa-run1.txt` 到 `owa-run3.txt`，加一个 `d9-notes.md`**。

`d9-notes.md` 里回答三个问题：

1. 写出一条推理机得出、而你的文件里没有直接写的事实（哪个个体属于哪个类，或哪两个个体相同），并说明它是由哪条公理推出来的。
2. 订单 `o9100` 没写下单客户，推理机为什么不报错？
3. 订单 `o9101` 写了两位下单客户，推理机得出了什么？要让它报告矛盾，需要补什么声明？

合格标准（全部满足才算合格）：

1. 路径 A：`shop-protege.ttl` 能被 rdflib 解析，里面仍然有你的类、属性和个体（类不少于 8 个）。路径 B：三个输出文件齐全，第 2 个里有一行 `owl:sameAs`，第 3 个里有"发现矛盾"。
2. 第 1 问写出的事实确实不在你的 `shop.ttl` 和 `shop-data.ttl` 里，而且我重跑推理能得到它；指出的公理是对的（例如"`PendingOrder` 的等价类定义"）。
3. 第 2 问的回答说到了"开放世界"或同样的意思：没写不等于没有，推理机认为客户存在但未知。
4. 第 3 问的回答说到了两点：推理机得出两位客户是同一个个体（`owl:sameAs`）；要补 `owl:differentFrom`（或声明所有个体互不相同）才会出现矛盾。

## 自测题

**1. 用一句话说出开放世界假设和封闭世界假设的区别。**

<details>
<summary>答案</summary>

封闭世界：没记录的就是假的。开放世界：没记录的只是不知道，不能当成假的。数据库和 SHACL 校验是前一种思路，OWL 推理是后一种。

</details>

**2. 本体里说 `placedBy` 是函数型属性。数据里订单 o9101 有两位下单客户 c001 和 c002。推理机的结论是什么？**

<details>
<summary>答案</summary>

`c001 owl:sameAs c002`，这两个名字指的是同一个个体。推理机不会报错，因为 OWL 没有唯一名假设，不同的名字可以指同一个东西。

</details>

**3. 接上题，怎样才能让推理机报告矛盾？**

<details>
<summary>答案</summary>

明确声明 `shop:c001 owl:differentFrom shop:c002`。这样"必须相同"和"声明不同"冲突，本体不一致。

</details>

**4. 推理机的两个主要用途是什么？**

<details>
<summary>答案</summary>

归类（算出个体属于哪些类、类之间的层级）和查矛盾（检查本体加数据是否逻辑一致）。

</details>

**5. 为什么不建议在手写和 Protégé 之间来回切换着改同一个文件？**

<details>
<summary>答案</summary>

Protégé 保存时会按自己的风格重排整个文件，手写的顺序、分组和注释都会丢。内容等价，但文件面目全非，难以对比和维护。选定一种方式坚持用。

</details>
