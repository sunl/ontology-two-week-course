# 第 4 天：RDFS，给数据加上 schema 层

- 第 4 天 / 共 14 天
- 预计用时：核心约 60 分钟（主题 20 分钟，阅读 8 分钟，练习 27 分钟，自测 5 分钟）；选做另加 15 分钟
- 今天把"用到的词"正式定义出来：类、子类、属性属于谁、值是什么

## 主题

### RDFS 是什么

昨天的文件里，`shop:Customer`、`shop:placedBy` 这些词是直接拿来用的，没有任何地方说明它们是什么。**RDFS**（RDF Schema）是一小套词汇，用来描述你自己的词。它本身也是用三元组写的，所以 schema 和数据可以放在同一张图里。

常用的只有七个词：

| 词 | 作用 | 例子 |
|---|---|---|
| `rdfs:Class` | 声明一个类 | `shop:Customer a rdfs:Class` |
| `rdfs:subClassOf` | A 是 B 的一种 | `shop:DigitalProduct rdfs:subClassOf shop:Product` |
| `rdf:Property` | 声明一个属性（数据属性和关系都用它） | `shop:placedBy a rdf:Property` |
| `rdfs:domain` | 属性的主语属于哪个类（定义域） | `shop:placedBy rdfs:domain shop:Order` |
| `rdfs:range` | 属性的宾语属于哪个类或哪种数据类型（值域） | `shop:placedBy rdfs:range shop:Customer` |
| `rdfs:label` | 给人看的名字 | `shop:Customer rdfs:label "客户"@zh` |
| `rdfs:comment` | 给人看的定义 | `shop:Customer rdfs:comment "在小网店注册过账号的人……"@zh` |

### 一个类和一个属性的完整写法

```turtle
@prefix shop: <https://example.org/shop#> .
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

shop:Product a rdfs:Class ;
    rdfs:label "商品"@zh ;
    rdfs:comment "网店上架出售的东西，分实体商品和数字商品。"@zh .

shop:DigitalProduct a rdfs:Class ;
    rdfs:subClassOf shop:Product ;
    rdfs:label "数字商品"@zh ;
    rdfs:comment "下单后在线交付、不需要物流的商品，例如电子书。"@zh .

shop:placedBy a rdf:Property ;
    rdfs:domain shop:Order ; rdfs:range shop:Customer ;
    rdfs:label "下单客户"@zh ;
    rdfs:comment "这个订单是哪位客户下的。"@zh .

shop:total a rdf:Property ;
    rdfs:domain shop:Order ; rdfs:range xsd:decimal ;
    rdfs:label "订单总金额"@zh ;
    rdfs:comment "订单里所有商品的金额合计，单位是元。"@zh .
```

**怎么读这几段。** 语法和昨天一样：一个主语，后面用分号接几组"谓语 宾语"，句点结束。不同的是主语换成了词本身。`shop:placedBy` 这个属性也是一个 IRI，所以可以拿它当主语来描述它。`shop:placedBy` 那一段是 5 条三元组：它是一个属性；用到它的主语是订单（`rdfs:domain`）；它指向的宾语是客户（`rdfs:range`）；给人看的名字；定义。对照一条数据 `shop:o9001 shop:placedBy shop:c001 .`：`domain` 说的是左边的 `o9001`，`range` 说的是右边的 `c001`。`rdfs:domain … ; rdfs:range … ;` 写在同一行只是省地方，换行写也一样。`@zh` 是语言标签，表示这段文字是中文。

**`placedBy` 不是关系吗，怎么写成 `rdf:Property`？** 它还是关系。RDF 把所有能放在谓语位置的词统称 property（属性）。第 2 天分开列的"数据属性"和"关系"，在 RDFS 里都用 `rdf:Property` 声明，区别写在 `rdfs:range` 上：关系的 range 是另一个类（`placedBy` 的 range 是 `shop:Customer`），数据属性的 range 是 `xsd:` 类型（`total` 的 range 是 `xsd:decimal`）。第 8 天学 OWL 时，这两种会重新分开，各有自己的词：`owl:ObjectProperty` 和 `owl:DatatypeProperty`。

`rdfs:comment` 不是可有可无的注释。它是这个词的定义，人靠它理解，agent 也靠它理解。AWS Context 的文档写明：搜索会匹配定义，检索 agent 会读定义（见 [Prepare your ontology file](https://docs.aws.amazon.com/context/latest/userguide/ontology-prepare-file.html)）。从今天起，每个类和属性都写上。

### RDFS 能推出新事实

RDFS 的每个词都带一条推理规则。**推理**（inference）是指：根据已有的三元组和规则，机械地得出新的三元组。

| 已有 | 规则 | 推出 |
|---|---|---|
| `shop:p200 a shop:DigitalProduct`，`shop:DigitalProduct rdfs:subClassOf shop:Product` | 子类的成员也是父类的成员 | `shop:p200 a shop:Product` |
| `shop:o9001 shop:placedBy shop:c001`，`shop:placedBy rdfs:domain shop:Order` | 用了这个属性的主语，属于定义域那个类 | `shop:o9001 a shop:Order` |
| 同上，`shop:placedBy rdfs:range shop:Customer` | 这个属性的宾语，属于值域那个类 | `shop:c001 a shop:Customer` |

### 最重要的一点：domain 和 range 是推理规则，不是校验规则

写惯了数据库的人会把 `rdfs:domain shop:Customer` 读成"只有客户才能有这个属性，否则报错"。**RDFS 不是这个意思。** 它的意思是"谁用了这个属性，谁就是客户"。它不会拒绝任何数据，只会得出结论。

用昨天的文件做个实验。昨天客户和商品共用了 `shop:name`。假如我们给它声明 `rdfs:domain shop:Customer`：

```
推理前，p100 是客户吗？ False
推理后，p100 是客户吗？ True
```

机械键盘 p100 因为有 `shop:name`，被推理成了一位客户。没有任何报错。这就是第 2 天说"不要共用 `name`"的原因，也是今天要把它拆成 `customerName` 和 `productName` 的原因。

想要"数据不合规就报错"，要用第 10 天的 SHACL。记住这个分工：**RDFS 和 OWL 负责推出新事实，SHACL 负责检查数据。**

### schema 和数据分成两个文件

从今天起工作目录里是两个文件：

| 文件 | 内容 | 对应 |
|---|---|---|
| `shop.ttl` | 类和属性的定义（schema 层，也就是本体） | [examples/day04/shop.ttl](examples/day04/shop.ttl)，9 个类、26 个属性 |
| `shop-data.ttl` | 具体的客户、订单、商品（实例数据） | [examples/day04/shop-data.ttl](examples/day04/shop-data.ttl) |

分开的好处：本体可以单独交给别人或上传到 AWS Context（它要的本体只描述概念，不含数据）；数据可以随时换。rdflib 把两个文件读进同一张图就能一起查。

## 阅读

| 资料 | 读哪里 | 必读/选读 | 用时 |
|---|---|---|---|
| [RDF 1.1 Primer](https://www.w3.org/TR/rdf11-primer/) | 第 4 节 [RDF Vocabularies](https://www.w3.org/TR/rdf11-primer/#section-vocabulary)，里面有 RDFS 主要构件的表 | 必读 | 5 分钟 |
| 同上 | 第 6 节 [Semantics of RDF Graphs](https://www.w3.org/TR/rdf11-primer/#section-semantics)，讲推理（entailment）是什么 | 必读 | 3 分钟 |
| [Ontology Development 101](https://protege.stanford.edu/publications/ontology_development/ontology101.pdf) | 第 5 节 "Defining properties—more details" 里讲 domain 和 range 的部分 | 选读 | 8 分钟 |

## 练习

### 第 1 步：把昨天的文件改名（约 1 分钟）

```bash
mv shop.ttl shop-data.ttl
```

### 第 2 步：亲手做一次 domain 陷阱实验（约 5 分钟）

新建 `domain_trap.py`（和 [examples/day04/domain_trap.py](examples/day04/domain_trap.py) 相同）：

```python
"""第 4 天：演示 rdfs:domain 是推理规则，不是校验规则。
用法: python domain_trap.py ../day03/shop.ttl"""
import sys
from rdflib import Graph, Namespace, RDF
import owlrl

SHOP = Namespace("https://example.org/shop#")
g = Graph()
g.parse(sys.argv[1], format="turtle")
# 故意只给 shop:name 声明一个 domain：客户
g.parse(data="""
@prefix shop: <https://example.org/shop#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
shop:name rdfs:domain shop:Customer .
""", format="turtle")

print("推理前，p100 是客户吗？", (SHOP.p100, RDF.type, SHOP.Customer) in g)
owlrl.DeductiveClosure(owlrl.RDFS_Semantics).expand(g)
print("推理后，p100 是客户吗？", (SHOP.p100, RDF.type, SHOP.Customer) in g)
```

这个脚本是为参考文件写的（它查的是 `shop:p100`）。用参考文件跑：`python domain_trap.py examples/day03/shop.ttl`（路径按你存放参考文件的位置调整），应当看到上面"推理前 False、推理后 True"两行。如果想对自己的文件跑，把 `SHOP.p100` 换成你某件商品的名字，前提是你昨天也共用了 `shop:name`。

### 第 3 步：写 schema 文件 `shop.ttl`（约 15 分钟）

新建 `shop.ttl`，按你的 `terms.md` 把每个类和属性写出来：

- 每个类：`a rdfs:Class`、`rdfs:label`、`rdfs:comment`，有上级类的加 `rdfs:subClassOf`。
- 每个属性：`a rdf:Property`、`rdfs:domain`、`rdfs:range`、`rdfs:label`、`rdfs:comment`。数据属性的 range 用 `xsd:string`、`xsd:decimal`、`xsd:integer`、`xsd:dateTime` 之一。
- `rdfs:domain` 和 `rdfs:range` 里写的类，必须是这个文件里声明过的类，并且和 `terms.md` 那一行一致。复制上一段再改时，最容易漏改这两处，每写完一个属性就对照 `terms.md` 核对一次。
- 把共用的 `name` 拆成 `customerName` 和 `productName`。
- 昨天没共用 `name` 的，直接建 `customerName` 和 `productName` 这两个属性。

写不下去时对照参考文件。目标是 8 个以上的类。

还有两条，写的时候就照着来（和页末"当天产出"的合格标准是同一套）：

- 声明为 `rdfs:Class` 的类不少于 8 个。
- 至少有一处 `rdfs:subClassOf`。

`terms.md` 里的类不足 8 个时，先回到 `terms.md` 补齐再写。小网店的 7 个概念（客户、订单、商品、付款、发货、退货、退货政策）各列一个类，再加上实体商品、数字商品两个子类，就够了。

实体商品、数字商品两个子类都要有（`PhysicalProduct` 和 `DigitalProduct`），第 4 步会用到。

后面几课的示例查询和公理还会用到下面五个数据属性。`terms.md` 里没有的，现在建上，英文名照写：

- `status`：订单状态，属于订单。
- `total`：订单总金额，属于订单。
- `customerName`：客户姓名，属于客户。
- `email`：客户邮箱，属于客户。
- `productName`：商品名称，属于商品。

`total` 的 range 用 `xsd:decimal`，其余四个用 `xsd:string`。

### 第 4 步：让数据跟上 schema（约 3 分钟）

打开 `shop-data.ttl`：把 `shop:name` 分别改成 `shop:customerName` 和 `shop:productName`；把商品的类型从 `shop:Product` 改成更具体的 `shop:PhysicalProduct` 或 `shop:DigitalProduct`。

昨天没共用 `shop:name` 的，直接给客户写上 `shop:customerName`，给商品写上 `shop:productName`。

数据还要补齐下面几样，后面几课的示例要用：

- 每个订单都写上状态（`shop:status`）和总金额（`shop:total`），至少一个订单的状态是 `"pending"`。
- 每位客户写上姓名和邮箱，每件商品写上名称。可以留一位客户不写邮箱，第 5 天的 `OPTIONAL` 示例会用到。
- 字面量的类型要和 `shop.ttl` 里声明的 range 一致。例如 range 是 `xsd:dateTime`，数据里就写成 `"..."^^xsd:dateTime`。

改完检查一遍（和页末"当天产出"的合格标准是同一条）：`shop-data.ttl` 里用到的每个 `shop:` 属性，都在 `shop.ttl` 里声明过。

再查一条：`shop-data.ttl` 里用到的每个类（`a` 后面的词），也都在 `shop.ttl` 里声明过。

### 第 5 步：跑推理，看推出了什么（约 3 分钟）

把 [examples/infer.py](examples/infer.py) 复制到工作目录，然后：

```bash
python infer.py rdfs shop.ttl shop-data.ttl
```

`infer.py` 把两个文件读进一张图，做 RDFS 推理，只打印"推理出来的、关于你的实例的新类型事实"。用参考文件跑的结果：

```
shop:p100 rdf:type shop:Product
shop:p200 rdf:type shop:Product
shop:p300 rdf:type shop:Product
（共 3 条新事实）
```

数据里只写了"p100 是实体商品"，"p100 是商品"是靠 `rdfs:subClassOf` 推出来的。

对你自己的两个文件跑，这条命令至少要打印出 1 条新事实，而且每一条都要是对的（和页末"当天产出"的合格标准是同一条）。把输出逐条读一遍：

- "商品 p100 是 `shop:Product`"这种是对的。
- 出现"客户 c001 是 `shop:Order`"这种不对的结论，说明某个属性的 `rdfs:domain` 或 `rdfs:range` 写错了类。看 c001 身上用了哪些属性，回 `shop.ttl` 逐个核对。
- 输出 0 条，多半是第 4 步里商品的类型还没改成子类。

### 选做：补全到参考文件的规模（约 15 分钟）

参考数据文件里还有付款、发货、退货申请和两条退货政策。把这些类的实例也加进你的 `shop-data.ttl`，每类至少一个。后面几天的查询会用到它们。

## 当天产出

**交两个文件：`shop.ttl`（schema）和 `shop-data.ttl`（数据）。**

合格标准（全部满足才算合格）：

1. 两个文件都能被 rdflib 解析，读进同一张图不报错。
2. `shop.ttl` 里声明为 `rdfs:Class` 的类不少于 8 个，每个都有 `rdfs:label` 和 `rdfs:comment`。
3. 至少有一处 `rdfs:subClassOf`。
4. 每个声明为 `rdf:Property` 的属性都有 `rdfs:domain` 和 `rdfs:range`，并且都有 `rdfs:comment`。domain 和 range 里写的 `shop:` 类都在 `shop.ttl` 里声明过。
5. 没有叫 `name` 的属性；客户姓名和商品名称各有一个属性（例如 `customerName` 和 `productName`）。
6. `shop-data.ttl` 里用到的每个 `shop:` 属性，都在 `shop.ttl` 里声明过。
7. `python infer.py rdfs shop.ttl shop-data.ttl` 至少打印出 1 条新事实，并且打印出的每一条都是对的（没有"客户是订单"这类由写错的 `rdfs:domain` 或 `rdfs:range` 推出来的结论）。

## 自测题

**1. `shop:placedBy rdfs:domain shop:Order` 是什么意思？**

<details>
<summary>答案</summary>

凡是用了 `shop:placedBy` 做谓语的三元组，它的主语都属于 `shop:Order` 这个类。这是一条推理规则：推理机会据此给主语加上"是订单"这条事实。它不是校验规则，不会拒绝数据。

</details>

**2. 数据里有 `shop:p200 a shop:DigitalProduct`，schema 里有 `shop:DigitalProduct rdfs:subClassOf shop:Product`。推理后多出哪条三元组？**

<details>
<summary>答案</summary>

`shop:p200 a shop:Product`。子类的成员也是父类的成员。

</details>

**3. 给共用的 `shop:name` 声明 `rdfs:domain shop:Customer` 之后，一件有 `shop:name` 的商品会怎样？会报错吗？**

<details>
<summary>答案</summary>

不会报错。推理机会得出"这件商品是一位客户"。RDFS 只推出结论，不检查数据。

</details>

**4. `rdfs:label` 和 `rdfs:comment` 各自放什么？**

<details>
<summary>答案</summary>

`rdfs:label` 放给人看的短名字（"客户"），`rdfs:comment` 放定义（"在小网店注册过账号的人，可以下订单"）。

</details>

**5. 想让"订单没有下单客户"时报错，RDFS 做得到吗？该用什么？**

<details>
<summary>答案</summary>

RDFS 做不到，它没有校验的概念。要用 SHACL（第 10 天）。

</details>
