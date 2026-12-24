# 第 10 天：SHACL，数据校验

- 第 10 天 / 共 14 天
- 预计用时：核心约 60 分钟（主题 20 分钟，阅读 8 分钟，练习 27 分钟，自测 5 分钟）；选做另加 15 分钟
- 今天补上 OWL 做不了的那一半：数据不合规就报错

## 主题

### SHACL 是什么

**SHACL**（Shapes Constraint Language，形状约束语言）用来描述"合规的数据长什么样"，并据此检查数据。它也是用三元组写的，文件还是 Turtle。

一条规则叫一个**形状**（shape）。最常用的结构是：一个节点形状（`sh:NodeShape`）指定检查谁，里面的若干属性形状（`sh:property`）指定检查什么。

```turtle
@prefix shop: <https://example.org/shop#> .
@prefix sh:   <http://www.w3.org/ns/shacl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

shop:OrderShape a sh:NodeShape ;
    sh:targetClass shop:Order ;                # 检查谁：所有订单
    rdfs:comment "订单必须有且只有一位下单客户；状态只能取五个值；总金额不能为负。"@zh ;
    sh:property [
        sh:path shop:placedBy ;                # 检查哪个属性
        sh:minCount 1 ;                        # 至少 1 个值
        sh:maxCount 1 ;                        # 至多 1 个值
        sh:class shop:Customer ;               # 值必须是客户
        sh:message "订单必须有且只有一位下单客户" ;
    ] ;
    sh:property [
        sh:path shop:status ;
        sh:minCount 1 ;
        sh:maxCount 1 ;
        sh:in ( "pending" "paid" "shipped" "delivered" "cancelled" ) ;   # 只能取这几个值
        sh:message "订单状态只能是 pending、paid、shipped、delivered、cancelled 之一" ;
    ] ;
    sh:property [
        sh:path shop:total ;
        sh:datatype xsd:decimal ;              # 必须是小数
        sh:minInclusive 0 ;                    # 不小于 0
        sh:message "订单总金额必须是不小于 0 的小数" ;
    ] .
```

常用的约束：

| 约束 | 意思 |
|---|---|
| `sh:minCount`、`sh:maxCount` | 值的个数下限、上限 |
| `sh:datatype` | 字面量的数据类型 |
| `sh:class` | 值必须是某个类的成员 |
| `sh:in ( ... )` | 值必须在列表里 |
| `sh:minInclusive`、`sh:maxInclusive`、`sh:minExclusive`、`sh:maxExclusive` | 数值范围 |
| `sh:pattern` | 字符串要匹配的正则表达式 |
| `sh:minLength`、`sh:maxLength` | 字符串长度 |
| `sh:message` | 违规时显示的说明 |

### 校验一下

参考规则文件 [examples/day10/shop-shapes.ttl](examples/day10/shop-shapes.ttl) 里有三个形状：上面的 `OrderShape`，以及下面两个。

```turtle
shop:ReturnRequestShape a sh:NodeShape ;
    sh:targetClass shop:ReturnRequest ;
    rdfs:comment "只有实体商品可以退货，每个退货申请只退一件商品。"@zh ;
    sh:property [
        sh:path shop:returnedProduct ;
        sh:minCount 1 ;
        sh:maxCount 1 ;
        sh:class shop:PhysicalProduct ;
        sh:message "只有实体商品可以退货" ;
    ] .

shop:HighValueOrderShape a sh:NodeShape ;
    sh:targetClass shop:HighValueOrder ;
    rdfs:comment "大额订单的总金额不低于 1000 元。"@zh ;
    sh:property [
        sh:path shop:total ;
        sh:minInclusive 1000 ;
        sh:message "大额订单的总金额不能低于 1000 元" ;
    ] .
```

第二个形状就是第 8 天说"OWL 写起来很绕"的那条规则：大额订单的金额门槛，SHACL 一行 `sh:minInclusive 1000` 就写完了。

故意写一份坏数据 [examples/day10/bad-data.ttl](examples/day10/bad-data.ttl)：

```turtle
@prefix shop: <https://example.org/shop#> .

# 没有下单客户，状态不在允许的取值里，总金额是负数
shop:o9900 a shop:Order ;
    shop:orderId "O9900" ;
    shop:status "unknown" ;
    shop:total -5.00 .

# 想退一本电子书
shop:r9900 a shop:ReturnRequest ;
    shop:returnId "R-9900" ;
    shop:returnsOrder shop:o9001 ;
    shop:returnedProduct shop:p200 ;
    shop:reason "不想要了" .
```

校验的结果：

```
数据合规: False
- shop:o9900  shop:placedBy  订单必须有且只有一位下单客户
- shop:o9900  shop:status  订单状态只能是 pending、paid、shipped、delivered、cancelled 之一
- shop:o9900  shop:total  订单总金额必须是不小于 0 的小数
- shop:r9900  shop:returnedProduct  只有实体商品可以退货
（共 4 条违规）
```

每条违规都说明了是哪个节点、哪个属性、违反了什么。去掉坏数据只校验正常数据，结果是"数据合规: True"，0 条违规。

### 和昨天对比：同一条规则，两种表现

"一个订单只能有一位下单客户"，昨天用 OWL 的函数型属性写过，今天用 SHACL 的 `sh:maxCount 1` 又写了一遍。它们不重复，因为做的事不同：

| | OWL（昨天） | SHACL（今天） |
|---|---|---|
| 订单没写客户 | 不报错。认为客户存在但未知 | 报违规：少于 `minCount 1` |
| 订单写了两位客户 | 不报错。推出两位客户是同一个人 | 报违规：多于 `maxCount 1` |
| 思路 | 开放世界：从事实推出新事实 | 封闭世界：拿手上的数据逐条对照规则 |
| 产出 | 新的三元组 | 一份校验报告 |
| 适合 | 表达含义、自动归类 | 数据质量检查、写业务规则 |

实际项目里两者一起用：OWL 定义概念，SHACL 守住数据。AWS Context 两种都读：文档说业务规则可以写成 SHACL 形状或 OWL 限制，挂在它适用的类上，问题涉及这个类时，检索 agent 会拿到完整的规则（见 [Prepare your ontology file](https://docs.aws.amazon.com/context/latest/userguide/ontology-prepare-file.html)）。所以今天写的形状，到第 13 天会并进本体文件里一起上传。

### 一个细节：校验时为什么要带上本体

`sh:targetClass shop:Order` 要找出所有订单，`sh:class shop:PhysicalProduct` 要判断一个东西是不是实体商品。这些判断需要知道子类关系，所以校验时要把本体也交给校验器。脚本里的 `ont_graph=ontology` 就是做这件事。

## 阅读

| 资料 | 读哪里 | 必读/选读 | 用时 |
|---|---|---|---|
| [SHACL 规范](https://www.w3.org/TR/shacl/) | [1.4 SHACL Example](https://www.w3.org/TR/shacl/#shacl-example)：一个完整的例子，有形状、数据和校验报告。规范整体很硬，只读这一节就够 | 必读 | 8 分钟 |
| 同上 | [4.2 Cardinality Constraint Components](https://www.w3.org/TR/shacl/#core-components-count) 和 [4.1 Value Type Constraint Components](https://www.w3.org/TR/shacl/#core-components-value-type)，各看一个例子 | 选读 | 8 分钟 |
| 同上 | [2.1.3 Targets](https://www.w3.org/TR/shacl/#targets)，讲除了 `sh:targetClass` 还能怎么指定检查对象 | 选读 | 5 分钟 |

## 练习

### 第 1 步：准备校验脚本（约 3 分钟）

在工作目录里新建 `validate.py`（和 [examples/day10/validate.py](examples/day10/validate.py) 相同）：

```python
"""用 SHACL 规则校验数据，打印每条违规。
用法: python validate.py <规则.ttl> <本体.ttl> <数据1.ttl> [数据2.ttl ...]"""
import sys
from rdflib import Graph, Namespace, RDF
from pyshacl import validate

SH = Namespace("http://www.w3.org/ns/shacl#")

if len(sys.argv) < 4:
    sys.exit(__doc__)
shapes = Graph().parse(sys.argv[1], format="turtle")
ontology = Graph().parse(sys.argv[2], format="turtle")
data = Graph()
for path in sys.argv[3:]:
    data.parse(path, format="turtle")

conforms, report, _ = validate(data, shacl_graph=shapes, ont_graph=ontology)
print("数据合规:", conforms)
nm = data.namespace_manager
rows = []
for result in report.subjects(RDF.type, SH.ValidationResult):
    node = report.value(result, SH.focusNode)
    path = report.value(result, SH.resultPath)
    message = report.value(result, SH.resultMessage)
    rows.append((node.n3(nm), path.n3(nm) if path is not None else "", str(message)))
for node, path, message in sorted(rows):
    print(f"- {node}  {path}  {message}")
print(f"（共 {len(rows)} 条违规）")
```

### 第 2 步：写规则文件 `shop-shapes.ttl`（约 10 分钟）

新建 `shop-shapes.ttl`。至少写两个形状：一个针对订单，一个针对你本体里另一个类的规则，用你已有的属性来写（第 2 天选做里写过"限制"的，可以挑其中一条）。属性名按你自己的本体来。每个形状加 `rdfs:comment` 用一句话说明规则，每个属性形状加 `sh:message`。

形状还要满足下面两条，写的时候就照着来（和页末"当天产出"的合格标准是同一套）：

- 至少有 2 个 `sh:NodeShape`，每个都有 `sh:targetClass` 指向你本体里的一个类。
- 两个形状合起来至少用到这三种约束里的两种：个数（`sh:minCount` 或 `sh:maxCount`）、取值范围或列表（`sh:in`、`sh:minInclusive` 等）、值的类型（`sh:class` 或 `sh:datatype`）。

### 第 3 步：校验正常数据（约 3 分钟）

```bash
python validate.py shop-shapes.ttl shop.ttl shop-data.ttl
```

目标是"数据合规: True"。如果报了违规，先判断是数据真的有问题，还是规则写得太严。两种都可能，分别去改数据或改规则。

### 第 4 步：写坏数据，看它被抓住（约 6 分钟）

新建 `bad-data.ttl`，写至少一个违规的个体（参考上面的例子，编号换成你数据里有的）。然后：

```bash
python validate.py shop-shapes.ttl shop.ttl shop-data.ttl bad-data.ttl
```

确认每个你故意埋的错都被报出来了。有没报出来的，说明规则有漏洞，回去补。

### 第 5 步：修好坏数据（约 5 分钟）

复制一份 `cp bad-data.ttl fixed-data.ttl`，在 `fixed-data.ttl` 里把每个违规改正（补上客户、改状态、改金额等）。再校验：

```bash
python validate.py shop-shapes.ttl shop.ttl shop-data.ttl fixed-data.ttl
```

目标是回到"数据合规: True"。

`fixed-data.ttl` 要在 `bad-data.ttl` 的基础上改正，个体还是同样的那些，不能把个体删掉（和页末"当天产出"的合格标准是同一条）。

三次校验的输出要存成 `d10-validate.txt` 一起交。三条命令都跑通以后，按顺序再跑一遍，把输出存进去：

```bash
python validate.py shop-shapes.ttl shop.ttl shop-data.ttl > d10-validate.txt
python validate.py shop-shapes.ttl shop.ttl shop-data.ttl bad-data.ttl >> d10-validate.txt
python validate.py shop-shapes.ttl shop.ttl shop-data.ttl fixed-data.ttl >> d10-validate.txt
```

### 选做：用正则约束编号格式（约 15 分钟）

给订单形状加一个属性形状，要求订单编号匹配 `^O[0-9]{4}$`：

```turtle
    sh:property [
        sh:path shop:orderId ;
        sh:minCount 1 ;
        sh:maxCount 1 ;
        sh:pattern "^O[0-9]{4}$" ;
        sh:message "订单编号必须是字母 O 加 4 位数字" ;
    ] ;
```

在坏数据里加一个编号是 `"9901"` 的订单，确认被抓住。再想一想：同一个订单同时违反三条规则时，报告里是一条还是三条？（答案：三条。每违反一个约束就有一条单独的校验结果，所以一份报告能把一个个体的所有问题一次列全。）

## 当天产出

**交四个文件：`shop-shapes.ttl`、`bad-data.ttl`、`fixed-data.ttl`，以及三次校验的输出（存成 `d10-validate.txt`）。**

合格标准（全部满足才算合格）：

1. `shop-shapes.ttl` 能解析，里面至少有 2 个 `sh:NodeShape`，每个都有 `sh:targetClass` 指向你本体里的一个类，每个都有 `rdfs:comment`。
2. 两个形状合起来至少用到这三种约束里的两种：个数（`sh:minCount` 或 `sh:maxCount`）、取值范围或列表（`sh:in`、`sh:minInclusive` 等）、值的类型（`sh:class` 或 `sh:datatype`）。
3. 我重跑：`shop-data.ttl` 单独校验，结果是合规。
4. 我重跑：加上 `bad-data.ttl`，结果是不合规，至少 1 条违规，违规的节点是 `bad-data.ttl` 里的个体。
5. 我重跑：把 `bad-data.ttl` 换成 `fixed-data.ttl`，结果回到合规。
6. `fixed-data.ttl` 是在 `bad-data.ttl` 的基础上改正的（同样的个体），不是把个体删掉。

## 自测题

**1. `sh:targetClass shop:Order` 是什么意思？**

<details>
<summary>答案</summary>

这个形状要检查所有属于 `shop:Order` 类的个体（包括子类的成员）。它指定"检查谁"。

</details>

**2. 订单 o9900 没有 `placedBy`。OWL 推理机和 SHACL 校验器分别怎么处理？**

<details>
<summary>答案</summary>

OWL 推理机不报错：开放世界下，没写不等于没有，它认为客户存在但未知。SHACL 校验器报一条违规：手上的数据里 `placedBy` 的值少于 `sh:minCount 1`。

</details>

**3. 要表达"退货期限的天数必须是 0 到 365 之间的整数"，用哪几个约束？**

<details>
<summary>答案</summary>

`sh:datatype xsd:integer`、`sh:minInclusive 0`、`sh:maxInclusive 365`，放在 `sh:path shop:returnWindowDays` 的属性形状里。

</details>

**4. 校验时为什么要把本体也交给校验器？**

<details>
<summary>答案</summary>

`sh:targetClass` 和 `sh:class` 的判断要用到子类关系。例如数据里商品写的是 `PhysicalProduct`，要知道它也是 `Product`，就得读本体里的 `rdfs:subClassOf`。

</details>

**5. "大额订单的总金额不低于 1000 元"这条规则，为什么写成 SHACL 比写成 OWL 合适？**

<details>
<summary>答案</summary>

SHACL 的 `sh:minInclusive 1000` 一行就能表达数值范围，而且能直接用来检查数据。OWL 也能写数值范围，但写法复杂，并且在开放世界下只用于推理，不会因为数据不满足而报违规。

</details>
