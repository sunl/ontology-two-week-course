# 第 3 天：RDF 三元组和 Turtle 语法

- 第 3 天 / 共 14 天
- 预计用时：核心约 60 分钟（主题 20 分钟，阅读 10 分钟，练习 25 分钟，自测 5 分钟）；选做另加 15 分钟
- 今天开始写代码：手写第一份 RDF 数据，用 Python 解析它

## 主题

### 一切都是三元组

RDF（Resource Description Framework，资源描述框架）只有一种数据结构：**三元组**（triple），由主语、谓语、宾语组成，表达一条事实。

```
主语            谓语           宾语
订单 O9001      由谁下单        客户 C001
订单 O9001      总金额          458.00
客户 C001       姓名            "林小雨"
```

很多三元组放在一起就是一张**图**（graph）：主语和宾语是节点，谓语是带方向的边。同一个节点出现在多条三元组里，图就连起来了。关系数据库里要 join 两张表才能表达的事，在 RDF 里是两条边首尾相接。

### 三种节点

| 种类 | 是什么 | 例子 | 能出现在哪 |
|---|---|---|---|
| IRI | 全局唯一的名字，长得像网址 | `<https://example.org/shop#o9001>` | 主语、谓语、宾语 |
| 字面量（Literal） | 一个值：文字、数字、日期 | `"林小雨"`、`458.00` | 只能做宾语 |
| 空白节点（Blank node） | 没有名字的节点 | `[ ... ]` | 主语、宾语 |

**IRI**（Internationalized Resource Identifier）是 RDF 的关键设计：每样东西、每个属性都用一个全局唯一的名字。两份来自不同系统的数据只要用了同一个 IRI，说的就是同一样东西，可以直接合并。IRI 不需要真的能打开，它只是名字。

**字面量**可以带数据类型或语言标签：

```turtle
"林小雨"                                    # 普通字符串，类型是 xsd:string
"2026-11-03T09:30:00"^^xsd:dateTime         # 带数据类型
"客户"@zh                                   # 带语言标签
458.00                                      # 简写，等于 "458.00"^^xsd:decimal
30                                          # 简写，等于 "30"^^xsd:integer
true                                        # 简写，等于 "true"^^xsd:boolean
```

空白节点今天用不到，第 8 天写 OWL 限制时会遇到。

### Turtle：给人写的 RDF 语法

RDF 是数据模型，可以用多种文本格式写出来。**Turtle**（文件后缀 `.ttl`）是最适合手写的一种，也是 AWS Context 上传本体时要求的文件格式（见 [Supported ontology file format](https://docs.aws.amazon.com/context/latest/userguide/ontology-formal-files.html)）。

最啰嗦的写法，每条三元组一行，以句点结束：

```turtle
<https://example.org/shop#o9001> <https://example.org/shop#placedBy> <https://example.org/shop#c001> .
```

Turtle 提供四个省字的办法：

```turtle
@prefix shop: <https://example.org/shop#> .     # 1. 前缀：之后 shop:o9001 就是完整 IRI 的简写
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

shop:o9001 a shop:Order ;                       # 2. a 是 rdf:type 的简写，读作"是一个"
    shop:orderId "O9001" ;                      # 3. 分号：主语相同，换一个谓语
    shop:placedBy shop:c001 ;
    shop:contains shop:p100 , shop:p200 ;       # 4. 逗号：主语和谓语都相同，换一个宾语
    shop:total 458.00 .                         #    句点：这个主语说完了
```

这一段是 6 条三元组：类型 1 条，`orderId` 1 条，`placedBy` 1 条，`contains` 2 条，`total` 1 条。**数三元组的办法：数宾语的个数。**

**`shop:o9001` 和 `"O9001"` 不是一回事。** `shop:o9001` 是 IRI，是这张订单在图里的名字，别的三元组靠它指向这张订单（比如退货申请指向它）。`"O9001"` 是字面量，是 `shop:orderId` 的值，也就是业务系统里的订单号。两者不要求相同，大小写也不要求一致。这门课的写法习惯：类名首字母大写（`shop:Order`），属性和具体的东西首字母小写（`shop:placedBy`、`shop:o9001`），业务编号照原系统的样子写（`"O9001"`）。引号里用大写没有语法上的原因，只是模仿常见订单号的样子，写成 `"o9001"` 也合法。要注意两点：IRI 区分大小写，`shop:o9001` 和 `shop:O9001` 是两个不同的节点，同一样东西每次都要写得一模一样；字符串的比较也区分大小写，以后查询里写 `"O9001"` 匹配不到数据里的 `"o9001"`。

### 完整的例子

下面是今天的参考文件 [examples/day03/shop.ttl](examples/day03/shop.ttl)，共 30 条三元组：

```turtle
@prefix shop: <https://example.org/shop#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

# ---- 客户 ----
shop:c001 a shop:Customer ;
    shop:customerId "C001" ;
    shop:name "林小雨" ;
    shop:email "lin@example.com" .

shop:c002 a shop:Customer ;
    shop:customerId "C002" ;
    shop:name "周明" .

# ---- 商品 ----
shop:p100 a shop:Product ;
    shop:productId "P100" ;
    shop:name "机械键盘" ;
    shop:price 399.00 .

shop:p200 a shop:Product ;
    shop:productId "P200" ;
    shop:name "电子书《图数据库入门》" ;
    shop:price 59.00 .

# ---- 订单 ----
shop:o9001 a shop:Order ;
    shop:orderId "O9001" ;
    shop:placedBy shop:c001 ;
    shop:contains shop:p100 , shop:p200 ;
    shop:status "pending" ;
    shop:orderDate "2026-11-03T09:30:00"^^xsd:dateTime ;
    shop:total 458.00 .

shop:o9002 a shop:Order ;
    shop:orderId "O9002" ;
    shop:placedBy shop:c002 ;
    shop:contains shop:p100 ;
    shop:status "delivered" ;
    shop:orderDate "2026-11-05T09:30:00"^^xsd:dateTime ;
    shop:total 399.00 .
```

注意三件事：

- 周明没有邮箱，就不写那条三元组。RDF 里没有 NULL，缺的事实就是不存在。
- `shop:Customer`、`shop:placedBy` 这些词我们直接拿来用了，还没有在任何地方定义它们。RDF 允许这样。给这些词补上定义是明天（RDFS）的事。
- 这里客户和商品暂时共用了 `shop:name`。明天会把它拆开，并演示为什么要拆。

### 手写 Turtle 最常见的五个错

| 错误 | 现象 |
|---|---|
| 一个主语说完，最后忘了句点 | 解析器报错，行号指向下一个主语 |
| 该用分号的地方用了句点 | 下一行缺主语，报错 |
| 用了前缀但没有 `@prefix` 声明 | 报 prefix 未定义 |
| 字符串没加引号 | 被当成一个不合法的名字，报错 |
| IRI 里有空格或中文标点 | 报错。本地名用英文字母和数字最稳妥 |

## 阅读

| 资料 | 读哪里 | 必读/选读 | 用时 |
|---|---|---|---|
| [RDF 1.1 Primer](https://www.w3.org/TR/rdf11-primer/) | 第 3 节 RDF Data Model 的 [3.1 Triples](https://www.w3.org/TR/rdf11-primer/#section-triple)、[3.2 IRIs](https://www.w3.org/TR/rdf11-primer/#section-IRI)、[3.3 Literals](https://www.w3.org/TR/rdf11-primer/#section-literal) | 必读 | 7 分钟 |
| 同上 | 第 5.1 节里的 [Turtle](https://www.w3.org/TR/rdf11-primer/#section-turtle) 小节 | 必读 | 3 分钟 |
| 同上 | [3.4 Blank nodes](https://www.w3.org/TR/rdf11-primer/#section-blank-node) | 选读 | 3 分钟 |
| [RDFLib 文档](https://rdflib.readthedocs.io/en/stable/) | [Getting started with RDFLib](https://rdflib.readthedocs.io/en/stable/gettingstarted/) 和 [Loading and saving RDF](https://rdflib.readthedocs.io/en/stable/intro_to_parsing/) | 选读 | 10 分钟 |
| [Turtle 规范](https://www.w3.org/TR/turtle/) | 只在遇到语法疑问时查第 2 节的例子（这份不在调研报告的资料表里，是补充的参考） | 选读 | 按需 |

## 练习

每天开始前先进入工作目录并激活环境：`cd shop-ontology && source .venv/bin/activate`。

### 第 1 步：写解析脚本（约 3 分钟）

在工作目录里新建 `parse.py`（和 [examples/day03/parse.py](examples/day03/parse.py) 相同）：

```python
"""第 3 天：解析 Turtle 文件，数三元组，逐条打印。
用法: python parse.py shop.ttl"""
import sys
from rdflib import Graph

g = Graph()
g.parse(sys.argv[1], format="turtle")
print(f"解析成功，共 {len(g)} 条三元组")
for s, p, o in sorted(g):
    print(s.n3(g.namespace_manager), p.n3(g.namespace_manager), o.n3(g.namespace_manager))
```

### 第 2 步：手写你自己的 `shop.ttl`（约 15 分钟）

新建 `shop.ttl`。照着上面的例子，但用你自己的数据写，不要复制粘贴：至少 2 位客户、2 件商品、2 个订单。词从你昨天的 `terms.md` 里取。写之前先在纸上数一下你打算写多少条三元组。

文件还要满足下面几条，写的时候就照着来（和页末"当天产出"的合格标准是同一套）：

- 三元组不少于 20 条。
- 上面的 2 位客户、2 件商品、2 个订单，每个都用 `a` 声明类型。
- 每个订单都连到一位客户和至少一件商品（也就是有"宾语是 IRI"的三元组，不全是字面量）。
- 至少用一次逗号写法（一个谓语多个宾语）。
- 至少有一个带数据类型的字面量，写成 `"..."^^xsd:dateTime` 这种形式。任何显式写出的 `^^xsd:` 类型都算（`xsd:dateTime`、`xsd:decimal`、`xsd:integer` 等）；不带引号的简写数字（如 `458.00`）不算这一条。
- 你自己的词都在同一个前缀下（例如 `shop:`），并且文件开头声明了这个前缀。

`@prefix shop:` 那一行照抄课文里的，IRI 写 `<https://example.org/shop#>`，不要换成别的。后面的脚本和示例查询都认这个命名空间。

建议：日期时间统一写成 `xsd:dateTime`，例如 `"2026-11-03T09:30:00"^^xsd:dateTime`。后面的课都按这个类型写。

### 第 3 步：解析，核对条数（约 3 分钟）

```bash
python parse.py shop.ttl
```

用参考文件跑，开头几行输出是这样的：

```
解析成功，共 30 条三元组
shop:c001 rdf:type shop:Customer
shop:c001 shop:customerId "C001"
shop:c001 shop:email "lin@example.com"
shop:c001 shop:name "林小雨"
```

你的条数和纸上数的一样吗？不一样的话，找出差在哪里（多半是逗号展开的那几条）。注意输出里 `a` 被还原成了 `rdf:type`，`458.00` 被还原成了 `"458.00"^^xsd:decimal`。

### 第 4 步：故意弄坏，读报错（约 4 分钟）

每次只做一处改动，运行，看报错，再改回去：

1. 删掉某个主语末尾的句点。
2. 把某个分号改成句点。
3. 删掉 `@prefix xsd:` 那一行。

记下每种错误的报错信息里行号指向哪里。以后遇到解析错误，你就知道该往哪看。

### 选做：换一种格式输出（约 15 分钟）

在 Python 交互环境里试试把同一张图输出成别的格式，体会"RDF 是模型，Turtle 只是其中一种写法"：

```python
from rdflib import Graph
g = Graph().parse("shop.ttl", format="turtle")
print(g.serialize(format="nt"))        # N-Triples：每行一条完整的三元组
print(g.serialize(format="json-ld"))   # JSON-LD：JSON 形式的 RDF
```

N-Triples 的行数应当正好等于三元组条数。

## 当天产出

**交一个文件 `shop.ttl`**（今天它只有实例数据）。

合格标准（全部满足才算合格）：

1. 能被 rdflib 解析，没有报错。
2. 三元组不少于 20 条。
3. 至少有 2 位客户、2 件商品、2 个订单，每个都用 `a` 声明了类型。
4. 每个订单都连到了一位客户和至少一件商品（也就是有"宾语是 IRI"的三元组，不全是字面量）。
5. 至少用了一次逗号写法（一个谓语多个宾语）。
6. 至少有一个带数据类型的字面量，写成 `"..."^^xsd:dateTime` 这种形式。任何显式写出的 `^^xsd:` 类型都算（`xsd:dateTime`、`xsd:decimal`、`xsd:integer` 等）；不带引号的简写数字（如 `458.00`）不算这一条。
7. 你自己的词都在同一个前缀下（例如 `shop:`），并且文件开头声明了这个前缀。

## 自测题

**1. 下面这段 Turtle 一共有几条三元组？**

```turtle
shop:o1 a shop:Order ;
    shop:contains shop:p1 , shop:p2 , shop:p3 ;
    shop:total 120.50 .
```

<details>
<summary>答案</summary>

5 条。类型 1 条，`contains` 3 条（逗号展开），`total` 1 条。

</details>

**2. 字面量能做主语吗？IRI 能做宾语吗？**

<details>
<summary>答案</summary>

字面量只能做宾语，不能做主语。IRI 可以出现在主语、谓语、宾语任何位置。

</details>

**3. Turtle 里的 `a` 是什么的简写？**

<details>
<summary>答案</summary>

`rdf:type`，读作"是一个"。`shop:c001 a shop:Customer` 的意思是 c001 是 Customer 这个类的一个成员。

</details>

**4. 周明没有邮箱。在 RDF 里应该怎么表示？**

<details>
<summary>答案</summary>

不写那条三元组。RDF 里没有 NULL，没写出来的事实就是图里没有。不要写成 `shop:email ""`，那表示"邮箱是空字符串"，是另一条事实。

</details>

**5. `399.00` 和 `"399.00"` 在 Turtle 里有什么不同？**

<details>
<summary>答案</summary>

不带引号的 `399.00` 是 `"399.00"^^xsd:decimal` 的简写，是一个小数。带引号的 `"399.00"` 是字符串（`xsd:string`）。两者是不同的字面量，做数值比较和求和时只有前者有效。

</details>
