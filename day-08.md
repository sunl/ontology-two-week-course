# 第 8 天：OWL 基础

- 第 8 天 / 共 14 天
- 预计用时：核心约 60 分钟（主题 22 分钟，阅读 8 分钟，练习 25 分钟，自测 5 分钟）；选做另加 15 分钟
- 今天把本体从 RDFS 升级到 OWL：能说"等价""互斥""有且只有一个"，还能用条件定义一个类

## 主题

### OWL 比 RDFS 多了什么

**OWL**（Web Ontology Language）建在 RDFS 之上，写出来还是三元组，还是 Turtle。RDFS 只能说"这是个类""A 是 B 的一种""属性属于谁"。OWL 多出一批词，能表达更细的含义：

| 想说的话 | RDFS | OWL |
|---|---|---|
| 买家和客户是同一个概念 | 说不了 | `owl:equivalentClass` |
| 一件商品不可能既是实体商品又是数字商品 | 说不了 | `owl:disjointWith` |
| 一个订单最多只有一位下单客户 | 说不了 | `owl:FunctionalProperty` |
| 每个订单都有一位下单客户，那个人是客户 | 说不了 | `owl:Restriction` 加 `owl:someValuesFrom` |
| 待处理订单就是状态为 pending 的订单 | 说不了 | `owl:equivalentClass` 加 `owl:intersectionOf` 和 `owl:hasValue` |

AWS Context 读的就是 OWL 本体（见 [Supported ontology file format](https://docs.aws.amazon.com/context/latest/userguide/ontology-formal-files.html)），所以收尾项目的文件要用今天的写法。

### 第一步：换声明

把 RDFS 的声明换成 OWL 的。属性要分成两种：

| RDFS 写法 | OWL 写法 | 什么时候用 |
|---|---|---|
| `a rdfs:Class` | `a owl:Class` | 所有的类 |
| `a rdf:Property`，值是另一个类的成员 | `a owl:ObjectProperty`（对象属性） | `placedBy`、`contains` 这些关系 |
| `a rdf:Property`，值是字面量 | `a owl:DatatypeProperty`（数据属性） | `total`、`customerName` 这些特征 |

实例在 OWL 里叫**个体**（individual），写法不变。文件开头加一个本体声明：

```turtle
@prefix owl: <http://www.w3.org/2002/07/owl#> .

<https://example.org/shop> a owl:Ontology ;
    rdfs:label "小网店本体"@zh ;
    owl:versionInfo "0.2" .
```

`rdfs:subClassOf`、`rdfs:domain`、`rdfs:range`、`rdfs:label`、`rdfs:comment` 照旧使用。

### 第二步：加公理

OWL 里每一句有逻辑含义的陈述叫一条**公理**（axiom）。下面五条都在参考文件 [examples/day08/shop.ttl](examples/day08/shop.ttl) 的末尾。

**等价类**：两个名字，同一个概念。

```turtle
shop:Buyer a owl:Class ;
    owl:equivalentClass shop:Customer ;
    rdfs:label "买家"@zh ;
    rdfs:comment "客服聊天里对客户的另一种叫法，和 Customer 是同一个概念。"@zh .
```

**互斥类**：没有任何东西能同时属于两者。

```turtle
shop:PhysicalProduct owl:disjointWith shop:DigitalProduct .
```

**函数型属性**（functional property）：每个主语最多有一个值。

```turtle
shop:placedBy a owl:FunctionalProperty .
```

**限制**（restriction）：用"在某个属性上满足某个条件"来描述一个匿名的类。方括号 `[ ... ]` 是第 3 天提到的空白节点，这里就是那个匿名类。

```turtle
shop:Order rdfs:subClassOf [
    a owl:Restriction ;
    owl:onProperty shop:placedBy ;
    owl:someValuesFrom shop:Customer
] .
```

读作：订单是"至少有一个 `placedBy` 的值属于客户的东西"的子类。也就是：每个订单都有一位下单客户。

常用的限制有这几种：

| 写法 | 意思 |
|---|---|
| `owl:someValuesFrom C` | 至少有一个值属于 C |
| `owl:allValuesFrom C` | 如果有值，全都属于 C |
| `owl:hasValue v` | 有一个值正好是 v |
| `owl:cardinality n`、`owl:minCardinality n`、`owl:maxCardinality n` | 值的个数正好是、至少是、至多是 n |

**定义类**：用条件把一个类"定义"出来，成员资格由推理机判断。

```turtle
shop:PendingOrder a owl:Class ;
    rdfs:subClassOf shop:Order ;
    rdfs:label "待处理订单"@zh ;
    rdfs:comment "状态是 pending 的订单：客户已经提交，店铺还没处理完。"@zh ;
    owl:equivalentClass [
        a owl:Class ;
        owl:intersectionOf (
            shop:Order
            [ a owl:Restriction ; owl:onProperty shop:status ; owl:hasValue "pending" ]
        )
    ] .
```

读作：待处理订单 **等价于** "既是订单、`status` 的值又是 `"pending"` 的东西"。圆括号 `( ... )` 是 Turtle 的列表写法。

### subClassOf 和 equivalentClass 的区别

这是 OWL 最要紧的一处区别：

- `A rdfs:subClassOf 条件`：**必要条件**。是 A 就一定满足条件。反过来不成立。上面"订单都有下单客户"是这种，推理机不会因为某个东西有下单客户就说它是订单。
- `A owl:equivalentClass 条件`：**充分必要条件**。满足条件的就是 A。上面的 `PendingOrder` 是这种，所以推理机能自动把状态为 pending 的订单归进来。

### 看推理机做了什么

对 OWL 版的本体加上第 4 天的数据做推理：

```
shop:c001 rdf:type shop:Buyer
shop:c002 rdf:type shop:Buyer
shop:c003 rdf:type shop:Buyer
shop:o9001 rdf:type shop:PendingOrder
shop:o9003 rdf:type shop:PendingOrder
shop:p100 rdf:type shop:Product
shop:p200 rdf:type shop:Product
shop:p300 rdf:type shop:Product
（共 8 条新事实）
```

数据里没有一处提到 `Buyer` 或 `PendingOrder`。三位客户成了买家，靠的是等价类；两个订单成了待处理订单，靠的是定义类；三件商品成了商品，靠的是第 4 天就有的子类。

说明：我们用的 Python 推理库 owlrl 实现的是 OWL 的一个子集（OWL 2 RL，用规则就能算的那部分）。它不会因为"订单都有下单客户"这条限制就凭空造一位客户出来，也不检查 `minCardinality`。明天用的 Protégé 里的推理机更完整。

### 一个细节：为什么日期用 xsd:dateTime

从第 3 天起，下单时间一直写成 `xsd:dateTime`，没有用更短的 `xsd:date`。原因在今天：OWL 2 规定了一张允许使用的数据类型表（见 [OWL 2 规范的 Datatype Maps](https://www.w3.org/TR/owl2-syntax/#Datatype_Maps)），里面有 `xsd:dateTime`，没有 `xsd:date`。用了表外的类型，有的推理机会报错。本课程没有在 Protégé 里实测过这一点，为了稳妥统一用 `xsd:dateTime`。

## 阅读

| 资料 | 读哪里 | 必读/选读 | 用时 |
|---|---|---|---|
| [OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) | 第 4 节里的 [4.1 Classes and Instances](https://www.w3.org/TR/owl2-primer/#Classes_and_Instances)、[4.2 Class Hierarchies](https://www.w3.org/TR/owl2-primer/#Class_Hierarchies)、[4.3 Class Disjointness](https://www.w3.org/TR/owl2-primer/#Class_Disjointness)、[4.4 Object Properties](https://www.w3.org/TR/owl2-primer/#Object_Properties) | 必读 | 8 分钟 |
| 同上 | [5.2 Property Restrictions](https://www.w3.org/TR/owl2-primer/#Property_Restrictions) 和 [5.3 Property Cardinality Restrictions](https://www.w3.org/TR/owl2-primer/#Property_Cardinality_Restrictions) | 选读 | 8 分钟 |
| 同上 | [5.1 Complex Classes](https://www.w3.org/TR/owl2-primer/#Complex_Classes)（交、并、补）和 [6.1 Property Characteristics](https://www.w3.org/TR/owl2-primer/#Property_Characteristics)（函数型、传递、对称、互逆） | 选读 | 10 分钟 |
| [An Introduction to Ontology Engineering](https://people.cs.uct.ac.za/~mkeet/OEbook/)（Maria Keet） | 讲 OWL 2 的那一章，想了解 OWL 背后的逻辑时读 | 选读 | 20 分钟 |

提示：OWL 2 Primer 的例子默认用"函数式语法"显示。页面顶部有按钮可以切换显示 Turtle 语法，切过去读。

## 练习

开始前先备份：`cp shop.ttl shop-v0.1.ttl`。

### 第 1 步：换声明（约 8 分钟）

在 `shop.ttl` 里：

1. 开头加 `@prefix owl: <http://www.w3.org/2002/07/owl#> .` 和上面那段 `owl:Ontology` 声明。第一行注释改成 v0.2。
2. 所有 `a rdfs:Class` 改成 `a owl:Class`（可以用编辑器的全部替换）。
3. 每个 `a rdf:Property` 按它的 `rdfs:range` 改：range 是 `xsd:` 开头的改成 `a owl:DatatypeProperty`，range 是你自己的类的改成 `a owl:ObjectProperty`。这一步要逐个看，不能全部替换。

改完跑 `python parse.py shop.ttl | head -1` 确认还能解析。

这条命令有时会多打印两行 `BrokenPipeError`。这是 `head` 提前关掉管道造成的，不影响结果。

### 第 2 步：加五条公理（约 10 分钟）

先确认 `shop.ttl` 里有订单状态属性，`shop-data.ttl` 里至少一个订单的状态是 `"pending"`。没有就先补上。

在 `shop.ttl` 末尾加上"主题"里的五条：等价类 `Buyer`、互斥、函数型属性、订单的限制、定义类 `PendingOrder`。再加一个留到第 10 天用的类：

```turtle
shop:HighValueOrder a owl:Class ;
    rdfs:subClassOf shop:Order ;
    rdfs:label "大额订单"@zh ;
    rdfs:comment "订单总金额不低于 1000 元的订单，也叫大单。"@zh .
```

如果你的属性名和参考文件不同（例如状态不叫 `status`），按你自己的名字改。

### 第 3 步：跑 OWL 推理（约 5 分钟）

```bash
python infer.py owl shop.ttl shop-data.ttl
```

对照输出回答：哪几条来自等价类？哪几条来自定义类？哪几条来自子类？把一个订单的状态临时改成别的值再跑一次，看 `PendingOrder` 的成员怎么变，然后改回去。

要交的是这条命令的输出，有两条照着来（和页末"当天产出"的合格标准是同一套）：

- 输出里至少有一条"某个个体属于某个定义类"的新事实（例如某个订单是 `PendingOrder`）。
- 交的输出要和我重跑的一致。状态改回去之后再跑一次，交这一次的输出。

把这一次的输出贴进对话，或存成文件一起交（文件名自定）。

### 第 4 步：确认旧的查询没坏（约 2 分钟）

```bash
for q in queries/cq-0*.rq; do echo "== $q"; python run_query.py "$q" shop.ttl shop-data.ttl; done
```

升级本体不应该改变能力问题的答案。

### 选做：再写一个定义类（约 15 分钟）

仿照 `PendingOrder`，定义 `DeliveredOrder`（状态是 delivered 的订单），跑推理确认成员正确。再想一想：`HighValueOrder`"总金额不低于 1000"为什么不能用 `owl:hasValue` 来定义？（答案：`hasValue` 只能说"等于某个值"，表达不了"大于等于"。OWL 可以用数据类型限制来写范围，写法比较绕。第 10 天用 SHACL 的 `sh:minInclusive` 一行就能写。）

## 当天产出

**交升级后的 `shop.ttl`（v0.2），以及 `python infer.py owl shop.ttl shop-data.ttl` 的输出。**

合格标准（全部满足才算合格）：

1. `shop.ttl` 能解析，里面有一个 `owl:Ontology` 声明。
2. 所有类都声明为 `owl:Class`，文件里不再有 `rdfs:Class`。
3. 所有属性都声明为 `owl:ObjectProperty` 或 `owl:DatatypeProperty`，文件里不再有 `rdf:Property`。range 是 `xsd:` 类型的必须是 `DatatypeProperty`，range 是类的必须是 `ObjectProperty`。
4. 至少有一条 `owl:Restriction`。
5. 至少有一处 `owl:equivalentClass`，至少有一处 `owl:disjointWith`。
6. 我重跑 OWL 推理，输出里至少有一条"某个个体属于某个定义类"的新事实（例如某个订单是 `PendingOrder`），并且和你交的输出一致。
7. 第 6 天的 5 个能力问题查询仍然返回预期结果。

## 自测题

**1. 属性 `shop:coveredBy`（range 是 `shop:ReturnPolicy`）和 `shop:returnWindowDays`（range 是 `xsd:integer`），在 OWL 里分别声明成什么？**

<details>
<summary>答案</summary>

`shop:coveredBy` 是 `owl:ObjectProperty`，因为它的值是另一个类的个体。`shop:returnWindowDays` 是 `owl:DatatypeProperty`，因为它的值是字面量。

</details>

**2. `shop:Order rdfs:subClassOf [限制]` 和 `shop:PendingOrder owl:equivalentClass [条件]`，哪一个能让推理机自动把个体归入这个类？为什么？**

<details>
<summary>答案</summary>

`owl:equivalentClass` 那一个。等价表示充分必要条件：满足条件的就是这个类的成员，所以推理机可以归类。`rdfs:subClassOf` 只是必要条件：是订单就满足限制，但满足限制的不一定是订单。

</details>

**3. 声明了 `shop:PhysicalProduct owl:disjointWith shop:DigitalProduct` 之后，如果数据里某件商品同时属于这两个类，会怎样？**

<details>
<summary>答案</summary>

本体加数据就自相矛盾了（不一致）。推理机会报告矛盾。这是 OWL 里少数会"报错"的情况：不是数据不合规，而是事实之间逻辑上冲突。

</details>

**4. `owl:someValuesFrom` 和 `owl:allValuesFrom` 的区别是什么？**

<details>
<summary>答案</summary>

`someValuesFrom C` 要求至少有一个值属于 C。`allValuesFrom C` 要求凡是有的值都属于 C，但没有值也算满足。

</details>

**5. owlrl 推理后，没有因为"订单都有下单客户"这条限制给没写客户的订单补一位客户。这是 bug 吗？**

<details>
<summary>答案</summary>

不是。owlrl 实现的是 OWL 2 RL，这个子集只做"用规则能直接算出来"的推理，不会为了满足"至少有一个"而造出新的匿名个体。更完整的推理机（明天的 Protégé 里的那种）在逻辑上会认为"存在这样一位客户，只是不知道是谁"。

</details>
