# 第 13 天：收尾项目（上），按 AWS Context 的要求整理本体并上传

- 第 13 天 / 共 14 天
- 预计用时：核心约 60 分钟（主题 15 分钟，阅读 8 分钟，练习 32 分钟，自测 5 分钟）；最后的自查表另加 15 分钟（不花钱路径必做）

> **开始前必读：费用和清理**
>
> - **今天不花钱的部分**：练习第 1 到 4 步全部在你自己的电脑上做，不碰 AWS。做到这里就完成了收尾项目的第 1 步（本地自检通过），也是"不花钱的替代路径"。
> - **会在 AWS 账号里创建资源的步骤**：练习第 5 步（上传本体）。它会在你的账号里创建一个本体资源。上传本体是否消耗 agent-unit、本体本身是否收存储费：官方的[定价页](https://aws.amazon.com/data/context/pricing/)没有单独说明，**不确定**。定价页（2026-12-17 重新核对）列出的收费项只有两类：agent 操作按 agent-unit 计，图存储按图的大小每 GB 每月计；没有"本体"这一项。
> - **怎么删除**（2026-12-17 按官方文档 [Delete an ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-delete.html) 核对，没有实际执行过）：控制台左侧选 **Ontologies**，点本体前面的单选按钮，点 **Actions**，选 **Delete**，在 **Delete ontology** 对话框的文本框里输入 `confirm`，再点 **Delete**。命令行是 `aws context delete-ontology`，写法见练习 5.4。如果有 Agent Context 的连接映射（connection mapping）在用这个本体，删除会被拒绝。收尾项目用的是"关联"，不是连接映射：文档写明删除对话框只统计连接映射，本体删掉以后，关联过它的 Agent Context 里仍保留已经载入的本体内容和 grounding 链接（[What happens when you delete an ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-after-delete.html)）。每个账号最多 400 个本体（[Limits](https://docs.aws.amazon.com/context/latest/userguide/ontology-byo-limits.html)）。
> - 今天不需要样例 Agent Context。如果第 12 天建的样例还留着，它仍在计费。
> - **preview 提示**：Ontologies 功能目前是 preview（[GA 公告](https://aws.amazon.com/about-aws/whats-new/2026/12/aws-context-is-now-generally-available/)），界面、检查规则和限制都可能变化。下面的步骤和官方文档不一致时，以官方文档为准。
> - 我（Bot）不会替你上传。要不要做第 5 步由你决定。

## 主题

### 收尾项目的三步

| 步 | 做什么 | 在哪做 | 哪天 |
|---|---|---|---|
| 1 | 本体通过本地自检：能解析、满足 AWS Context 的准备清单、5 个能力问题全过 | 自己的电脑，不花钱 | 今天 |
| 2 | 上传到 AWS Context，发布成功 | AWS 账号 | 今天（可选） |
| 3 | 关联到一个 Agent Context，提问，看回答有没有用上本体的定义 | AWS 账号 | 明天（可选） |

走不通第 2、3 步也没关系，第 1 步本身就是一个能跑、能检查的成果。

### AWS Context 对本体文件的硬性要求

来源：[Prepare your ontology file](https://docs.aws.amazon.com/context/latest/userguide/ontology-prepare-file.html)、[Supported ontology file format](https://docs.aws.amazon.com/context/latest/userguide/ontology-formal-files.html)。不满足这些，上传会失败或者本体用不起来。

| 要求 | 你的现状 | 今天要做的 |
|---|---|---|
| 文件是 Turtle（`.ttl`）。RDF/XML、JSON-LD 要先转成 Turtle | 一直在写 Turtle | 无 |
| 至少声明一个 `owl:Class` 或 `rdfs:Class` | 第 8 天已全部改成 `owl:Class` | 无 |
| 每个属性用 `rdfs:domain` 或 `schema:domainIncludes` 指明所属的类 | 第 4 天起每个属性都有 `rdfs:domain` | 复查有没有漏的 |
| 所有内容在一个文件里，不能用 `owl:imports` | 本体在 `shop.ttl`，规则在 `shop-shapes.ttl`，是两个文件 | **合并成一个文件** |
| 用自己拥有的命名空间 | 用的是 `https://example.org/shop#` | 上传前**换成你自己的** |
| 同一命名空间里类名不重复，同一个类上属性名不重复 | 第 2 天起就避免了重名 | 复查 |
| 不超过大小上限 | 远小于上限 | 自检脚本会查 |

说明：表里第一行"文件是 Turtle"来自 Supported ontology file format 那一页，不在 Prepare your ontology file 的清单里。本课最后的自查表列 13 条（6 条硬性要求、7 条建议），不计这一行。

大小上限（[Limits](https://docs.aws.amazon.com/context/latest/userguide/ontology-byo-limits.html)）：

| 项目 | 用在 Agent Context 里 | 还要用于文档抽取时 |
|---|---|---|
| 文件大小 | 2 MB（2,000,000 字节） | 400 KB（400,000 字节） |
| 类的个数 | 2,048 | 128 |
| 每个类的属性数（含继承的） | 128 | 49 |
| 属性总数 | 7,952 | 2,000 |
| 三元组数 | 200,000 | 表中未列 |
| 单个 IRI 的长度 | 1,024 个字符 | 表中未列 |

超过右边一列的上限仍然可以上传，只是会有一条 `MAPPING_LIMITS_EXCEEDED` 警告，表示不能用于知识库连接。我们的本体只有十几个类，两边都远远够用。

两点补充（2026-12-17 核对）：文档里的 MB 和 KB 是按 1000 进位的，2 MB 就是 2,000,000 字节。命令行的帮助（`aws context create-ontology help`）里，`--source` 的上限写的是长度 2,000,000。常用汉字在 UTF-8 里一个字占 3 个字节，所以定义用中文写的文件，先碰到的是字节数这个上限。

### AWS Context 的建议做法

同样来自 [Prepare your ontology file](https://docs.aws.amazon.com/context/latest/userguide/ontology-prepare-file.html)。这些不是硬性的，但决定了 agent 能不能用好你的本体。

| 建议 | 为什么 | 今天要做的 |
|---|---|---|
| 类和属性的名字用人们提问时说的词 | 搜索要靠名字匹配 | 复查名字，没有缩写和代号 |
| 每个类和属性用 `rdfs:comment` 或 `skos:definition` 写定义 | 搜索会匹配定义，检索 agent 会读定义 | 复查，并改成提问会用的语言（见下） |
| 在定义里提到业务上的其他叫法 | 搜索按名字和定义找，不按标签找（第 11 天讲过） | 把 `skos:altLabel` 里的别名也写进定义的句子里 |
| 相关术语用标准谓词连接：等价用 `owl:equivalentClass`，改名用 `dcterms:replaces`，更具体的用 `rdfs:subClassOf` | 检索 agent 会被告知这些链接的含义 | 第 8 天已有 `Buyer` 等价 `Customer` 和几处子类 |
| 业务规则写成 SHACL 形状或 OWL 限制，挂在它适用的类上 | 问题涉及这个类时，检索 agent 拿到完整的规则 | 合并 `shop-shapes.ttl`，每个形状都有 `sh:targetClass` |
| 一个本体只覆盖一个业务领域 | 保持聚焦 | 已经是 |
| 每个类有一个标识属性（如 `customerId`、`id`），值是字符串或整数 | AWS Context 用它给每个条目生成稳定的 ID。没有的话它会自己加一个 `id`。**上传后这些 ID 不能改** | 第 2 天起每个类都有 `...Id` 属性，复查 |

### 三件文档没明说、但你要自己拿主意的事

**定义用什么语言写。** 文档说搜索会按含义匹配定义，但没有说明支持哪些语言，**不确定**中文定义的效果。样例的表和文档是英文的，明天提问也用英文，所以参考答案 [examples/capstone/ontology.ttl](examples/capstone/ontology.ttl) 把定义写成了英文，把中文叫法放在句子末尾的括号里，同时保留中英文的 `rdfs:label`：

```turtle
shop:HighValueOrder a owl:Class ;
    rdfs:subClassOf shop:Order ;
    rdfs:label "High-value order"@en , "大额订单"@zh ;
    skos:altLabel "big order"@en , "large order"@en , "大单"@zh ;
    rdfs:comment "An order whose total amount is 1000 or more. Also called big order or large order (大额订单、大单)." .
```

如果你打算用自己的中文数据和中文提问，就用中文写定义。原则是：**定义用的语言，和将来提问用的语言一致。**

**规则里的数字要和你的数据一致。** 参考答案里"大额订单是 1000 以上""实体商品 30 天内可退""只有实体商品能退"都是课程编的。如果你第 12 天看过样例，而它的店铺政策或数据和这些不一样，以样例为准去改本体。本体里写错的规则，agent 会照着用。官方文档里能查到的样例事实不多，列在第 12 天"样例里有什么"一节，例如金额的单位是美元。

规则除了写成 SHACL 或 OWL，还要在这个类的定义里用一句大白话说一遍。文档写明规则是交给语言模型当指引的，尽力而为（[How business rules are used](https://docs.aws.amazon.com/context/latest/userguide/ontology-business-rules-preserved.html)）。参考答案里 `HighValueOrder` 的定义就是这样写的。

**不要在本体里放敏感信息。** 文档写明：本体节点不带文档级的访问控制，任何能查询这个 Agent Context 的人都能看到本体里的名字、定义和规则（[How a custom ontology is used in agentic retrieval](https://docs.aws.amazon.com/context/latest/userguide/agentic-retrieval-custom-ontology.html)）。

### 上传之后会看到什么

来源：[Upload an ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-upload-validate.html)、[Errors and warnings after an upload](https://docs.aws.amazon.com/context/latest/userguide/ontology-byo-issues.html)。

检查是当场做的。通过就直接发布，没有草稿环节。问题分两种：**错误**表示本体没有创建，要改文件重新上传；**警告**表示本体已创建，但文件里有一部分没有按你写的方式使用。

| 代码 | 类型 | 意思 | 怎么办 |
|---|---|---|---|
| `RDF_PARSE_ERROR` | 错误 | 不是合法的 Turtle | 按报的行号改语法。本地能解析的话不应出现 |
| `UNSAFE_RDF` | 错误 | 用了 `owl:imports`，或用了 AWS Context 保留的命名空间 | 把导入的术语抄进文件，换成自己的命名空间 |
| `LIMIT_EXCEEDED` | 错误 | 文件太大 | 缩小 |
| `NO_CLASSES` | 错误 | 没有类 | 用 `owl:Class` 声明类 |
| `UNMAPPABLE_CLASS` | 错误 | 两个类重名 | 改名 |
| `MAPPING_LIMITS_EXCEEDED` | 警告 | 超过文档抽取用途的上限 | 仍可用于 Agent Context |
| `SYNTHESIZED_NODE_ID` | 警告 | 某个类没有标识属性，AWS Context 加了一个 `id` | 可以接受，或补上标识属性后作为新本体重新上传 |
| `UNSUPPORTED_DATATYPE` | 警告 | 某个属性用了它不认识的数据类型，按文本处理 | 可以接受，或换一种类型 |

这两张表不是全部的代码。文档把它们叫作"常见的"错误和警告；命令行的帮助（`aws context create-ontology help` 里 `validationIssues` 的 `code` 一项）写明以后还会增加新的代码，遇到不认识的代码要能处理。所以看到表里没有的代码不要慌，读它附带的 `message`。

另外要知道迭代的限制（[Change an uploaded ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-byo-change.html)）：上传后只能改名字和描述。要改类、属性或规则，得把改过的文件**作为一个新本体**上传。所以本地自检要做扎实，不要指望上传后再慢慢改。

改名字和描述的入口（同一页，2026-12-17 核对）：控制台 **Ontologies** 页面选中本体，**Actions** 里选 **Edit details**。同一个 **Actions** 菜单里的 **Download TTL** 可以把你上传的文件下载回来。文档提到 API 里有 `UpdateOntology`，但核对用的命令行（2.44.2）里没有 `update-ontology` 这个命令，改名只能在控制台做。

## 阅读

| 资料 | 读哪里 | 必读/选读 | 用时 |
|---|---|---|---|
| [Prepare your ontology file](https://docs.aws.amazon.com/context/latest/userguide/ontology-prepare-file.html) | 全文。今天的工作清单就是它 | 必读 | 4 分钟 |
| [Bring your own ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-byo.html) 和 [Supported ontology file format](https://docs.aws.amazon.com/context/latest/userguide/ontology-formal-files.html) | 全文 | 必读 | 2 分钟 |
| [Upload an ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-upload-validate.html) 和 [Errors and warnings after an upload](https://docs.aws.amazon.com/context/latest/userguide/ontology-byo-issues.html) | 全文。做第 5 步的话必读 | 做第 5 步时必读 | 4 分钟 |
| [Limits for an uploaded ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-byo-limits.html) 和 [Change an uploaded ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-byo-change.html) | 全文 | 选读 | 3 分钟 |
| [How business rules are used](https://docs.aws.amazon.com/context/latest/userguide/ontology-business-rules-preserved.html) | 全文（2026-12-17 读过）。两个要点：规则是交给语言模型当指引用的，尽力而为，不是硬性执行；除了用 OWL 或 SHACL 写规则，还建议在定义里用大白话把规则说一遍 | 选读 | 3 分钟 |
| [Delete an ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-delete.html) | 控制台步骤那一节。做了第 5 步、之后要删除时读 | 选读 | 2 分钟 |

## 练习

### 第 1 步：合并成一个文件（约 5 分钟）

```bash
mkdir -p capstone/queries
cat shop.ttl shop-shapes.ttl > capstone/ontology.ttl
python parse.py capstone/ontology.ttl | head -1
```

第三条命令有时会多打印两行 `BrokenPipeError`。这是 `head` 提前关掉管道造成的，不影响结果。

两个文件直接拼接是合法的 Turtle：`@prefix` 可以重复声明。拼完打开 `capstone/ontology.ttl`，把中间重复的那几行 `@prefix` 挪到文件开头去重，这样更整洁。确认文件里没有任何实例，也没有 `schema.org` 的内容（对齐文件 `shop-align.ttl` 不要并进来）。

用参考文件做这一步（第 11 天的本体加第 10 天的规则），得到 244 条三元组。

### 第 2 步：跑自检脚本，看缺什么（约 5 分钟）

把 [examples/capstone/check_ontology.py](examples/capstone/check_ontology.py) 复制到 `capstone/` 下：

```bash
python capstone/check_ontology.py capstone/ontology.ttl
```

它按上面的硬性要求和建议做 12 项检查。全部通过时的输出（参考答案的结果）：

```
[通过] 1. 文件是合法的 Turtle：240 条三元组
[通过] 2. 至少声明了一个 owl:Class 或 rdfs:Class：12 个类
[通过] 3. 类的个数在 10 到 20 之间（课程要求）：12 个类
[通过] 4. 每个属性都有 rdfs:domain 或 schema:domainIncludes：26 个属性
[通过] 5. 没有用 owl:imports
[通过] 6. 类和属性都在同一个自己的命名空间里：https://example.org/shop#
[通过] 7. 类名、属性名没有重复
[通过] 8. 每个类和属性都有 rdfs:comment 或 skos:definition
[通过] 9. 每个类（自己或上级类）有一个标识属性（名字是 id 或以 Id 结尾）
[通过] 10. 至少有一条挂在类上的规则（SHACL shape 或 OWL restriction）：3 个 shape，2 个 restriction
[通过] 11. 没有超过文档抽取用途的上限（400 KB、128 个类、每个类 49 个属性）：10895 字节，12 个类，单个类最多 6 个属性
[通过] 12. 文件里没有实例数据（本体只描述概念）
通过 12/12
```

**这个脚本是课程自己写的，不是 AWS Context 的校验器。** 12 项全过只说明你满足了文档里写出来的要求，不保证上传一定成功。第 3 项（10 到 20 个类）是课程对收尾项目规模的要求，不是 AWS 的要求。类不到 10 个的，补到 10 个：可以再加几个定义类，例如 `DeliveredOrder`、`CancelledOrder`。

### 第 3 步：按建议做法改写（约 12 分钟）

逐个类、逐个属性过一遍 `capstone/ontology.ttl`：

1. **定义的语言**：按"主题"里的原则决定用英文还是中文，把每条 `rdfs:comment` 改成一句完整、具体的话。走路径 A 用官方样例的，建议改成英文。
2. **别名进定义**：每个有 `skos:altLabel` 的类，在定义里用 "Also called ..." 或"也叫……"提一下这些别名。
3. **规则的数字**：对照第 12 天记下的样例情况（如果有），调整门槛、天数、状态取值。状态取值改了的话，`PendingOrder` 定义里的 `owl:hasValue` 和形状里的 `sh:in` 要一起改。
4. **本体的头**：`owl:Ontology` 那一段加上 `rdfs:comment`，用一句话说明这个本体覆盖什么；`owl:versionInfo` 改成 "1.0"。

改完再跑一次第 2 步，保持 12/12。

把最后这一次自检脚本的输出贴进对话，或存成文件一起交（文件名自定）。

### 第 4 步：5 个能力问题和规则，对合并后的文件再验一遍（约 5 分钟）

把你第 6 天的 5 个查询复制到 `capstone/queries/`（或者用参考的 [examples/capstone/queries/](examples/capstone/queries/)），对新的本体文件跑：

```bash
for q in capstone/queries/*.rq; do echo "== $q"; python run_query.py "$q" capstone/ontology.ttl shop-data.ttl; done
python validate.py capstone/ontology.ttl capstone/ontology.ttl shop-data.ttl
```

第二条命令把同一个文件既当规则又当本体：形状已经并进去了。参考答案加参考数据的结果：

| 查询 | 结果 |
|---|---|
| `cq1-pending.rq` 待处理订单的个数和总金额 | 3 个，1846.00 |
| `cq2-top-customer.rq` 下单最多的客户 | 林小雨，4 单 |
| `cq3-never-ordered.rq` 从没下过单的客户 | 孙浩、陈静 |
| `cq4-returnable.rq` 订单 O9001 里每件商品的退货期限 | 机械键盘 30 天，电子书 0 天 |
| `cq5-high-value.rq` 总金额不低于 1000 的订单 | O9006 赵敏 1698.00，O9003 林小雨 1299.00，O9009 赵敏 1299.00 |
| SHACL 校验 | 数据合规: True |

你的结果要和你自己查询文件里写的"预期结果"一致。**到这里，收尾项目的第 1 步完成。** 走不花钱路径的，做完本课最后的"对照准备清单写一份自查表"一步就可以交了。

预期结果要和现在的数据对得上。第 11 天扩充过数据的，先确认查询文件里的"预期结果"已经按新数据改过。

第二条命令的结果要是合规，也就是打印"数据合规: True"（和页末"当天产出"的合格标准是同一条）。

### 第 5 步：上传到 AWS Context（约 5 分钟）【在 AWS 账号里创建资源】

先读文件开头的提示。

**5.1 换命名空间。** 文档要求用自己拥有的命名空间。`example.org` 是留给文档举例用的域名，AWS Context 是否接受它：**不确定**。稳妥的做法是换成你能控制的地址，例如你自己的域名或你的代码托管主页：

```bash
sed 's|https://example.org/shop|https://你的域名/shop|g' capstone/ontology.ttl > capstone/ontology-upload.ttl
python capstone/check_ontology.py capstone/ontology-upload.ttl
```

仍然应当是 12/12，第 6 项显示新的命名空间。

**5.2 上传。** 按 [Upload an ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-upload-validate.html) 的控制台步骤：

1. 打开 AWS Context 控制台，进入 **Ontologies** 页面，点 **Import ontology**。
2. **Ontology name** 填一个名字，例如 `small-store-ontology-v1`。
3. **Description** 可选。文档说文件里有描述的话控制台会自动填上。
4. **Definition file** 点 **Choose file**，选 `capstone/ontology-upload.ttl`。也可以把文件拖到页面上。
5. **Tags** 可选，不填。
6. 点 **Import**。

**5.3 记录结果。** 成功的话，本体出现在 Ontologies 页面。把下面这些记进 `capstone/upload-log.md`：本体的名字、区域、上传时间、有没有警告（警告显示在本体页面的 **This ontology was accepted with warnings** 下面）、每条警告的代码。失败的话，错误显示在对话框的 **Failed to import ontology** 下面，把错误代码和行号记下来，对照上面的表改文件，改完重新上传。

可能遇到的警告：`Buyer` 这个类自己没有标识属性（它是 `Customer` 的等价类），AWS Context 可能给它加一个 `id` 并报 `SYNTHESIZED_NODE_ID`。它是否把等价类的属性算在内：**不确定**。这是警告，不影响发布。

**5.4 用命令行做同样的事（可选）。** 控制台是主路径。下面的命令是 2026-12-17 照 AWS 命令行 2.44.2 的帮助文本写的，参数名和取值都来自 `aws context <命令> help`，**这些命令没有实际执行过**。先运行 `aws context help`：如果报 `Found invalid choice`，说明你的命令行版本太旧，还不认识这个服务，升级后再试。把 `us-east-1` 换成你选的区域。

导入并发布本体：

```bash
aws context create-ontology \
  --region us-east-1 \
  --name small-store-ontology-v1 \
  --description "Small online store ontology for the capstone" \
  --source-format TURTLE \
  --source file://capstone/ontology-upload.ttl
```

| 参数 | 填什么 |
|---|---|
| `--name` | 必填。本体的显示名，1 到 128 个字符，不要求唯一 |
| `--description` | 可选。最多 1,024 个字符 |
| `--source-format` | 必填。只支持 `TURTLE` |
| `--source` | 必填。本体文件的全文。`file://` 加路径是 AWS 命令行从文件读取参数值的通用写法（[Loading a parameter from a file](https://docs.aws.amazon.com/cli/latest/userguide/cli-usage-parameters-file.html)），路径相对于当前目录。同一页写明文件的编码要和系统的默认编码一致，macOS 和 Linux 上通常是 UTF-8 |
| `--client-token` | 不用填。帮助里写它是防止重复创建的令牌，[Upload an ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-upload-validate.html) 写明命令行会自动生成 |
| `--tags` | 可选，不填 |

通过检查的话，返回里有 `id`（本体的 ID，后面每条命令都要用）、`arn`、`version`（`1.0.0`）和 `validationIssues`（警告列表，没有警告时不出现或为空）。没通过的话，命令报 `ValidationException`，错误信息里列出每个问题，本体没有创建（[Errors and warnings after an upload](https://docs.aws.amazon.com/context/latest/userguide/ontology-byo-issues.html)）。把返回的 `id` 记进 `capstone/upload-log.md`。

查看本体的状态和校验问题：

```bash
aws context get-ontology \
  --region us-east-1 \
  --ontology-id <本体的 ID> \
  --query '{status: status, version: version, issues: validationIssues}'
```

`--ontology-id` 填 `create-ontology` 返回的 `id` 或 `arn`。`--query` 是命令行通用的筛选参数，这里只留三个字段；去掉它能看到全部返回。帮助里写明：用 `create-ontology` 创建的本体，`status` 一律是 `PUBLISHED`。`validationIssues` 里每一项有 `code`、`message`，能定位时还有 `line`（行号）和 `subject`（出问题的 IRI）。

列出账号里的本体（忘了 ID 时用）：

```bash
aws context list-ontologies --region us-east-1
```

取回你上传的 Turtle 原文（相当于控制台的 **Download TTL**）：

```bash
aws context get-ontology \
  --region us-east-1 \
  --ontology-id <本体的 ID> \
  --source-format TURTLE \
  --query source \
  --output text
```

删除本体（不再需要时；明天还要用就先别删）：

```bash
aws context delete-ontology \
  --region us-east-1 \
  --ontology-id <本体的 ID>
```

成功时没有输出。帮助里写明：有 Agent Context 的连接映射在用这个本体时，报 `ConflictException`；删除一个已经删掉的本体也算成功；删掉的 ID 不会再被使用。删完用 `get-ontology` 再查一次，应当报 `ResourceNotFoundException`（[Delete an ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-delete.html)）。

用到的权限：删除需要 `context:DeleteOntology`（同一页）。创建和读取需要哪些动作，读到的文档页没有逐条列出；[IAM policy examples](https://docs.aws.amazon.com/context/latest/userguide/security-iam.html) 有一份"Ontology owner"策略的说明，正文没有读到，**不确定**。

### 不花钱路径必做：对照准备清单写一份自查表（约 15 分钟）

在 `capstone/self-review.md` 里列一张表，把 [Prepare your ontology file](https://docs.aws.amazon.com/context/latest/userguide/ontology-prepare-file.html) 的 6 条硬性要求和 7 条建议逐条列出，每条写"满足/不满足"和依据（指到你文件里的哪一行，或自检脚本的哪一项）。自检脚本只能查形式，像"名字是不是人们提问时说的词""定义写得清不清楚"要你自己判断。

## 当天产出

**交 `capstone/ontology.ttl`、`capstone/queries/` 下的 5 个查询、自检脚本的输出。** 走不花钱路径的另交 `capstone/self-review.md`。做了第 5 步的另交 `capstone/upload-log.md`。

合格标准（第 1 到 5 条全部满足，收尾项目记为"走到第 1 步"；再满足第 6 条，记为"走到第 2 步"）：

1. 我对 `capstone/ontology.ttl` 重跑 `check_ontology.py`，结果是 12/12。
2. 5 个能力问题查询对 `capstone/ontology.ttl` 加你的 `shop-data.ttl` 都能执行，结果和各自文件里写的"预期结果"一致。
3. `python validate.py capstone/ontology.ttl capstone/ontology.ttl shop-data.ttl` 的结果是合规。
4. 每个带 `skos:altLabel` 的类，它的别名至少有一个也出现在这个类的定义（`rdfs:comment` 或 `skos:definition`）里。
5. 文件里至少有一个 SHACL 形状带 `sh:targetClass`，并且至少有一处 `owl:equivalentClass` 或 `rdfs:subClassOf`。
6. （第 2 步）`capstone/upload-log.md` 写明了本体名、区域、上传时间，结果是发布成功且没有错误；有警告的话列出了警告代码。附一张 Ontologies 页面的截图更好，因为我这边不一定能查到你的账号。
7. 走不花钱路径的：`capstone/self-review.md` 列全了 13 条，每条有结论和依据。

## 自测题

**1. 上传的本体文件必须是什么格式？手上是 RDF/XML 怎么办？**

<details>
<summary>答案</summary>

必须是 Turtle（`.ttl`）。RDF/XML 或 JSON-LD 要先用本体工具（例如 Protégé）导出成 Turtle 再上传。来源：[Supported ontology file format](https://docs.aws.amazon.com/context/latest/userguide/ontology-formal-files.html)。

</details>

**2. 为什么要把 `shop-shapes.ttl` 并进本体文件，不能用 `owl:imports` 引用它？**

<details>
<summary>答案</summary>

AWS Context 要求本体需要的所有术语都在一个文件里，用了 `owl:imports` 的文件不能上传（会报 `UNSAFE_RDF`）。同时文档建议把业务规则写在它适用的类上，这样问题涉及这个类时检索 agent 才拿得到规则。

</details>

**3. 某个类没有标识属性，上传会失败吗？**

<details>
<summary>答案</summary>

不会失败。AWS Context 会给它加一个 `id` 属性，并给出 `SYNTHESIZED_NODE_ID` 警告。但这些 ID 上传后不能改，所以最好事先自己定好标识属性。

</details>

**4. 上传之后发现一个类的定义写错了，怎么改？**

<details>
<summary>答案</summary>

上传后只能改本体的名字和描述。要改类、属性或规则，得改文件后作为一个新本体重新上传，再用新本体替换旧的。来源：[Change an uploaded ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-byo-change.html)。

</details>

**5. 自检脚本 12/12，能说明上传一定成功吗？**

<details>
<summary>答案</summary>

不能。脚本是课程按文档写出来的要求自己实现的，不是 AWS Context 的校验器。而且 Ontologies 还是 preview，检查规则可能变。12/12 只说明已知的要求都满足了。

</details>
