# 第 14 天：收尾项目（下），让 agent 用上你的本体；小测验 2

- 第 14 天 / 共 14 天
- 预计用时：核心约 60 分钟（主题 10 分钟，阅读 5 分钟，练习 20 分钟，小测验 20 分钟，自测 5 分钟）；选做另加 15 分钟

> **开始前必读：费用和清理**
>
> - **会产生费用的步骤**：练习"路径 A"的全部步骤。它需要一个处于 Active 状态的样例 Agent Context（第 12 天建的，或今天重建），样例里的资源**删除之前一直计费**（[Prerequisites](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-prerequisites.html)）。每次提问消耗 agent-unit（[定价页](https://aws.amazon.com/data/context/pricing/)）。关联本体这个任务本身是否消耗 agent-unit：定价页没有单独说明，**不确定**。
> - **今天结束前必须做清理**（练习第 6 步）：
>   1. 删除样例：AWS Context 控制台，左侧 **Agent context**，选中 `agent-context-sample`，**Delete** 并确认（[Clean up](https://docs.aws.amazon.com/context/latest/userguide/gs-cleanup.html)）。
>   2. 如果配过 MCP，把那个 MCP server 从客户端里移除（同一页）。
>   3. 到 Amazon Bedrock、S3、AWS Glue、IAM 的控制台确认样例创建的知识库、桶、数据库、角色没有残留。文档没有说明删除 Agent Context 时它们是否一并删除，**不确定**。样例还建了两个连接（`agent-context-sample-data-catalog` 和 `agent-context-sample-managed-knowledgebase`，见 [Step 1](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-create.html)）。连接在 AWS Context 里是独立的资源，`aws context delete-agent-context help` 只说删除 Agent Context，没有提连接，所以也到 AWS Context 控制台确认这两个连接还在不在。
>   4. 不再需要的话，删除你上传的本体。控制台：左侧 **Ontologies**，点本体前面的单选按钮，**Actions**，**Delete**，在对话框里输入 `confirm`，再点 **Delete**（[Delete an ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-delete.html)，2026-12-17 核对，没有实际执行过）。命令行写法见练习第 6 步。
>   5. 过一两天到账单里确认没有继续产生 AWS Context 和 Bedrock 知识库的费用。
> - **不花钱的替代路径**：练习"路径 B"，在本地推演和验证，不碰 AWS。
> - **preview 提示**：Ontologies 功能目前是 preview（[GA 公告](https://aws.amazon.com/about-aws/whats-new/2026/12/aws-context-is-now-generally-available/)）。关联和 grounding 的界面、行为都可能变化，回答的质量也没有保证。和官方文档不一致时以官方文档为准。
> - 我（Bot）不会替你关联、提问或删除。

## 主题

### 关联之后发生什么

来源：[Start grounding by associating an ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-start.html)、[Entry points at a glance](https://docs.aws.amazon.com/context/latest/userguide/ontology-entry-points.html)。

1. **你把已发布的自定义本体关联到一个 Agent Context。** 这会创建一个后台任务，类型是 Ontology association。
2. **导入。** 任务把本体导入图里。每次导入算一次"审查改动"：默认的审查策略下立即应用；如果策略要求人工审核，要你批准后才应用。
3. **grounding。** 导入应用之后，AWS Context 开始提议把目录里的表链接到它们对应的类。这些提议出现在 Curation 标签页，等你审核。默认的审查策略下，提议停在待审核状态（`PENDING_REVIEW`），你批准了才生效；14 天没人审核会被自动拒绝（[How structured data grounding works](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-how-it-works.html)）。每张表最多对应一个类，每张表每个本体最多一条提议。
4. **检索时使用。** 之后有人提问，检索 agent 搜图时会搜到本体的术语，并能沿着链接走到对应的表。

一个限制：同一个本体只能关联到同一个 Agent Context 一次。自定义本体只有一个版本 `1.0.0`。想让它重新检查所有的表，要把改过的文件作为新本体上传再关联。

### 回答问题时，本体是怎么被用上的

来源：[How a custom ontology is used in agentic retrieval](https://docs.aws.amazon.com/context/latest/userguide/agentic-retrieval-custom-ontology.html)。这一页值得今天完整读一遍，它解释了这两周写的每一样东西最后的去处。

| 你写的东西 | 检索时的作用 |
|---|---|
| 类和属性的**名字**、**定义**（`rdfs:comment`） | 被索引。搜索按关键词和含义匹配它们。这是术语被找到的唯一途径 |
| 标签和别名（`rdfs:label`、`skos:prefLabel`、`skos:altLabel`） | 搜索找到术语之后，用来判断"问题有没有点到这个术语的名" |
| 规则（SHACL 形状、OWL 限制、定义类） | 问题点到某个类的名时，检索 agent 拿到这个类的**完整规则**，用大白话写出来。它可以把规则用作 SQL 的过滤条件 |
| 继承的规则 | 父类的规则也会给，最多往上三层，并标明是继承来的 |
| `owl:equivalentClass`、`owl:sameAs`、`skos:exactMatch` | 告诉检索 agent：这两个词是同一个意思 |
| `rdfs:subClassOf`、`skos:broader` 等 | 告诉检索 agent：一个是另一个的更具体的种类，问到宽泛的词时要把具体的种类也算上 |
| 表到类的 grounding 链接 | 检索 agent 从类走到表，再去查数据 |
| 其他内容（文档举的例子有互斥类、互逆属性、传递属性、对称属性等） | 也在图里，检索 agent 可以读到，但 AWS Context 不会专门解释它们 |

文档自己举的例子和我们的 `HighValueOrder` 是同一个模式：银行的本体里有 `Account` 类和子类 `UnfundedAccount`，子类上有一条 SHACL 规则"余额小于等于零"，表 `acct_mstr` 被 grounding 到了 `Account`。有人问"每个支行有多少 unfunded accounts"，搜索返回这个子类，因为问题点了它的名，检索 agent 拿到规则，写出按余额过滤的 SQL。

对应到小网店：问"有多少 high-value orders"，理想的情况是搜索找到 `HighValueOrder`，agent 拿到"总金额不低于 1000"这条规则，再从 `Order` 走到订单表去数。

### 怎么判断"用上了"

收尾项目第 3 步的标准是：3 个测试问题里，至少 2 个的回答用到了本体里的术语或规则。看两处：

1. **回答本身**：有没有按你本体里的定义来算。例如大额订单的个数，是不是按你定的门槛数的。
2. **Details 里的步骤**：它搜到了什么、跑了什么 SQL。看步骤或来源里有没有出现你的类名，SQL 的过滤条件是不是你的规则。

交产出时算作"用上了"的只有两种情况：回答或步骤里出现了你本体里的术语，或者 SQL 的条件和你本体里的规则一致。回答里的数字是不是按你的定义算的，只当观察记下来，不计入判断。

为了看出差别，要先在**关联之前**问一遍同样的问题，留下对照。

要有心理准备：回答不一定会用上本体。文档写明规则是交给语言模型当指引的，尽力而为（[How business rules are used](https://docs.aws.amazon.com/context/latest/userguide/ontology-business-rules-preserved.html)）。而且前提是搜索或遍历先找到了这个术语。找到之后，AWS Context 主动把完整规则交给检索 agent 的情况有两种：问题点到了这个术语的名字或别名，或者它是一次搜索里最匹配的结果。其他带规则的类，检索 agent 只被告知"这里有规则"，读不读由它决定（[How a custom ontology is used in agentic retrieval](https://docs.aws.amazon.com/context/latest/userguide/agentic-retrieval-custom-ontology.html)）。

### 两周回顾

| 你现在能做的事 | 是哪几天学的 |
|---|---|
| 用能力问题划定一个本体的范围，并把它们当验收测试 | 1、6 |
| 按七步法从业务描述里提炼类、属性、关系 | 2 |
| 读写 Turtle，用 rdflib 解析 | 3 |
| 用 RDFS 和 OWL 写类、层级、属性、等价、互斥、限制、定义类 | 4、8 |
| 用 SPARQL 查图：join、过滤、聚合、路径、否定 | 5、6 |
| 解释开放世界假设，知道推理机会做什么、不会做什么 | 9 |
| 用 SHACL 写校验规则并校验数据 | 10 |
| 给概念加别名，和外部词汇对齐，区分 RDF 图和属性图 | 11 |
| 把一个本体整理成 AWS Context 接受的样子，知道它在检索时怎么被用上 | 12、13、14 |

## 阅读

| 资料 | 读哪里 | 必读/选读 | 用时 |
|---|---|---|---|
| [How a custom ontology is used in agentic retrieval](https://docs.aws.amazon.com/context/latest/userguide/agentic-retrieval-custom-ontology.html) | 全文 | 必读 | 5 分钟 |
| [Start grounding by associating an ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-start.html) | 控制台步骤那一节。走路径 A 时必读 | 走路径 A 时必读 | 3 分钟 |
| [Review and edit grounding proposals](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-review.html) 和 [Troubleshoot structured data grounding](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-troubleshoot.html) | 遇到提议要审核、或关联失败时查（2026-12-17 读过，要点已写进练习第 3 步）。后一页有一节"No grounding proposals appear"，一条提议都没出现时照它逐项排查 | 选读 | 按需 |
| [How structured data grounding works](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-how-it-works.html) | 全文。讲 grounding 的提议怎么产生、默认要你审核、14 天不审自动拒绝 | 选读 | 3 分钟 |

## 练习

两条路径选一条做第 1 到 4 步。第 5 步（小测验 2）和第 7 步（总结）两条路径都要做。

### 三个测试问题

参考答案的本体（[examples/capstone/ontology.ttl](examples/capstone/ontology.ttl)）对应的三个问题如下。如果你改过本体里的术语或规则，按你的本体改写问题，原则是**每个问题点到本体里一个术语的名，并且答案取决于本体里的定义或规则**。

| # | 问题 | 考的是本体里的什么 |
|---|---|---|
| 1 | How many high-value orders are there, and what is their total value? | `HighValueOrder` 的规则：总金额不低于 1000 |
| 2 | Which buyers have pending orders? | `Buyer` 等价于 `Customer`；`PendingOrder` 的定义：状态是 pending |
| 3 | Can a digital product be returned? | `ReturnRequest` 的规则：只有实体商品可以退货；`DigitalProduct` 是 `Product` 的子类 |

### 路径 A：在 AWS Context 里做【会产生费用】

前提：第 13 天第 5 步已经上传成功；样例 `agent-context-sample` 处于 Active（没有的话按第 12 天的第 2 步重建）；本体和样例在同一个区域、同一个账号。

官方另外列出的前提（[Prerequisites for structured data grounding](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-prerequisites.html)，2026-12-17 核对）：

- Agent Context 里有一个状态是 `ACTIVE` 的 AWS Glue Data Catalog 连接，表已经读进来了。样例自带。
- 实体解析（entity resolution）是打开的。这是默认值，grounding 只在它打开时运行。
- 你的身份对这个 Agent Context 有这些权限：`context:StartTask`、`context:GetTask`、`context:ListCurationProposals`、`context:GetCurationProposal`、`context:AcceptCurationProposal`、`context:RejectCurationProposal`、`context:GetChangeSet`、`context:ListChangeSetOperations`、`context:UpdateChangeSet`。

#### 第 1 步：关联之前先问一遍（约 4 分钟）【消耗 agent-unit】

在 `agent-context-sample` 页面点 **Chat with context**，打开 **Details**，把三个问题各问一次。把每个回答和步骤里的 SQL 贴进 `capstone/qa-log.md` 的"关联前"一节。

在 `capstone/qa-log.md` 里写明你走的是路径 A（和页末"当天产出"的合格标准是同一条）。

#### 第 2 步：关联本体（约 5 分钟，含等待）

按 [Start grounding by associating an ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-start.html) 的控制台步骤：

1. 左侧导航选 **Agent context**，点进 `agent-context-sample`。
2. 点 **Actions**，选 **Customize context**。**Next steps** 面板和 **Curation** 标签页上也有 **Customize context**。
3. 在 **Associate ontologies** 卡片上点 **Associate ontologies**。
4. 在表里勾选你昨天上传的本体。表里只列已发布的自定义本体。已经关联过的本体也会列出来，不要重复选它。
5. 点 **Associate ontologies**。

控制台会显示 "Customization task <task-id> created." 并打开 **Curation** 标签页。任务出现在 **Customization tasks** 表里，类型是 **Ontology association**。把 task-id 记进 `capstone/qa-log.md`。

#### 第 3 步：等任务完成，处理提议（约 4 分钟）

在 **Curation** 标签页看任务的运行状态。按文档，任务的最终状态是 `COMPLETED`、`FAILED` 或 `CANCELLED` 之一。

- 如果审查策略把导入留待审核，对应的提议会出现在 Curation 标签页，按 [Review grounding proposals](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-review.html) 批准它。
- 导入应用之后，grounding 的提议（把表链接到类）会陆续出现在同一个标签页。看一看它提议把哪张表链接到哪个类，合理的就批准。
- **默认的审查策略下会怎样**（2026-12-17 按官方文档核对）：导入立即应用，不用你批准（[Start grounding](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-start.html)）；grounding 的提议不会自动应用，停在待审核状态等你批准，14 天不审自动拒绝（[How structured data grounding works](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-how-it-works.html)）。**所以这一步要你动手批准，不批准的话表就不会链接到你的类。** 样例是不是用默认的审查策略，文档没有写，课程也没有实测，**不确定**；以你在 Curation 标签页看到的为准。
- **在控制台审核提议**（[Review and edit grounding proposals](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-review.html)）：在 **Curation** 标签页的 **Changes to review** 里找提议。要看全部，点 **View all changes**，在 **All changes** 页面选 **Pending** 标签页，把 **Generated by** 筛选成 **Ontology grounding**。点 **Change** 一列里的链接，看它要加哪些链接。合理就点 **Approve**，不合理点 **Reject**。只想留一部分链接的话，先点 **Edit change** 去掉不要的，再点 **Apply edited change**。
- 如果任务是 `FAILED`，把 `statusReasonCode` 和 `statusMessage` 记下来，查 [Troubleshoot](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-troubleshoot.html)。`aws context get-task help` 列出的失败原因有四种：`ONTOLOGY_ALREADY_IMPORTED`（这个本体已经导入过这个 Agent Context）、`ONTOLOGY_INVALID`（本体不存在、读不到源文件，或源文件不安全、太大）、`ONTOLOGY_IMPORT_UNAVAILABLE`（临时故障，重新建一个任务）、`GRAPH_NOT_ACTIVE`（任务运行时 Agent Context 被删了或还没准备好）。
- 如果任务是 `COMPLETED`，却一直没有 grounding 的提议出现，按 Troubleshoot 页"No grounding proposals appear"一节排查：导入是不是还被留着等审核、表在不在 Agent Context 里、实体解析是不是打开的、待审核的提议是不是堆满了。

把任务的最终状态、看到的 grounding 提议（哪张表到哪个类）记进 `capstone/qa-log.md`。

#### 第 2、3 步的命令行做法（可选）

控制台是主路径。下面的命令是 2026-12-17 照 AWS 命令行 2.44.2 的帮助文本写的，参数名和取值都来自 `aws context <命令> help`，**这些命令没有实际执行过**。把 `us-east-1` 换成你的区域。提问（第 1、4 步）仍在控制台做。

先找到样例的 ID（只读）：

```bash
aws context list-agent-contexts --region us-east-1
```

样例的 ID 以 `ac-` 开头，控制台 **Integration** 标签页的 **Agent context ID** 也是它（[Step 1: Get the connection details](https://docs.aws.amazon.com/context/latest/userguide/gs-mcp-details.html)）。

把本体关联到 Agent Context：

```bash
aws context start-task \
  --region us-east-1 \
  --agent-context-id <Agent Context 的 ID> \
  --description "Associate small-store ontology" \
  --input-configuration '{"importOntology":{"ontologies":[{"ontologyId":"<本体的 ID>"}]}}' \
  --access-control-config '{"accessControlList":[{"access":"ALLOW","principalId":"*"}]}'
```

| 参数 | 填什么 |
|---|---|
| `--agent-context-id` | 必填。Agent Context 的 ID 或 ARN |
| `--input-configuration` | 必填。三种导入里只能选一种，关联本体用 `importOntology`。`ontologies` 里每项的 `ontologyId` 填第 13 天 `create-ontology` 返回的 `id` 或 `arn`，一次 1 到 10 个。`ontologyVersion` 可以不写，不写就导入默认版本 |
| `--access-control-config` | 谁能看到任务加进来的内容。帮助写明只支持这一种写法：`ALLOW` 加 `principalId` 为 `*`。不写时服务也按这个处理，但文档要求写上，因为以后的版本会拒绝不带它的请求（[Start grounding](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-start.html)） |
| `--description` | 可选。任务的说明，最多 1,024 个字符 |
| `--client-token` | 不用填 |

返回里有任务的 `id`、`type`（`IMPORT_ONTOLOGY`）和 `status`（新任务是 `PENDING`）。把 `id` 记进 `capstone/qa-log.md`。

查看任务状态：

```bash
aws context get-task \
  --region us-east-1 \
  --agent-context-id <Agent Context 的 ID> \
  --task-id <任务的 ID>
```

隔一会儿查一次，直到 `status` 变成 `COMPLETED`、`FAILED` 或 `CANCELLED`。中间状态是 `PENDING`、`IN_PROGRESS`。`FAILED` 时看 `statusReasonCode` 和 `statusMessage`。`statistics.numberOfChangeSetsAutoApproved` 是审查策略没经审核就应用的改动数；它大于 0，说明导入被自动应用了。忘了任务 ID 时，列出这个 Agent Context 的本体导入任务：

```bash
aws context list-tasks \
  --region us-east-1 \
  --agent-context-id <Agent Context 的 ID> \
  --type IMPORT_ONTOLOGY
```

列出等你审核的提议：

```bash
aws context list-curation-proposals \
  --region us-east-1 \
  --agent-context-id <Agent Context 的 ID> \
  --status PENDING_REVIEW
```

`--status` 必填，一次只能列一种状态。返回的每一项里，`id` 是提议的 ID，`revisionId` 是它的修订号，`generatedBy` 是来源（帮助写明这一项可能没有）：`IMPORT_ONTOLOGY_TASK` 是被留待审核的导入，`ONTOLOGY_GROUNDING` 是 grounding 的提议。

批准一条提议：

```bash
aws context accept-curation-proposal \
  --region us-east-1 \
  --agent-context-id <Agent Context 的 ID> \
  --curation-proposal-id <提议的 id> \
  --revision-id <提议的 revisionId>
```

三个参数都必填，后两个从上一条命令的返回里抄。不想要的提议用 `reject-curation-proposal`，参数相同。想先看一条提议里具体要加哪些链接，在控制台看更直观。

查看这个 Agent Context 用了哪些审查策略（只读）：

```bash
aws context list-curation-policies \
  --region us-east-1 \
  --agent-context-id <Agent Context 的 ID>
```

#### 第 4 步：关联之后再问一遍（约 5 分钟）【消耗 agent-unit】

回到 **Chat with context**，打开 **Details**，把同样的三个问题再各问一次。把回答和 SQL 贴进"关联后"一节。对每个问题写一行判断，看它有没有"用上了"你的本体。下面两种情况出现任何一种，就算"用上了"，别的情况都不算：

- 关联后的回答或步骤里出现了你本体里的术语（类名、别名）。
- SQL 的条件和你本体里的规则一致（例如金额 `>= 1000`）。

另外记一条观察：和关联前相比，答案变了吗？变得更符合你的定义了吗？这一条只是观察，不计入判断。

任务状态是 `COMPLETED`，并且三个问题里至少两个"用上了"，收尾项目就走到了第 3 步（和页末"当天产出"的合格标准第 4 条是同一套）。没达到也如实记录：preview 功能的表现没有保证，记录下来的观察本身就是成果。可以想想原因：定义里有没有用到问题里的词？规则和样例的数据对得上吗？表有没有被 grounding 到你的类？

### 路径 B：在本地推演【不花钱】

约 18 分钟。不碰 AWS。做法是：按官方文档的描述，推演每个问题会让检索 agent 拿到本体里的哪些东西，再用本地的数据验证"按本体的定义算，正确答案是什么"。

#### 第 1 步：读文档（约 5 分钟）

读 [How a custom ontology is used in agentic retrieval](https://docs.aws.amazon.com/context/latest/userguide/agentic-retrieval-custom-ontology.html) 全文。

#### 第 2、3 步：对每个问题写推演（约 9 分钟）

在 `capstone/qa-log.md` 里，对三个问题各写四行：

1. **搜索会找到哪个术语，凭什么找到**：指出你本体里哪个类的名字或定义里有问题里的词。抄出那一句定义。
2. **问题有没有点到它的名**：指出匹配上的是类名、`rdfs:label` 还是哪个 `skos:altLabel`。
3. **检索 agent 会拿到什么**：抄出挂在这个类上的规则（SHACL 形状或 OWL 限制，包括从父类继承的），以及相关的链接（等价、子类）。
4. **如果只有表、没有本体，agent 得猜什么**：一句话。

还有两条照着来（和页末"当天产出"的合格标准是同一套）：在 `capstone/qa-log.md` 里写明你走的是路径 B；抄出的定义和规则要确实在你的 `capstone/ontology.ttl` 里。

#### 第 4 步：本地算出"按本体的定义"的正确答案（约 4 分钟）

为三个测试问题各准备一个查询，自己的 5 个里没有的就新写，存进 `capstone/queries/`。对本地数据跑出每个问题的答案，贴进 `capstone/qa-log.md`。下面命令里的查询文件名（`cq5-high-value.rq`、`cq1-pending.rq`）是参考答案的，要换成你自己的：

```bash
python run_query.py capstone/queries/cq5-high-value.rq capstone/ontology.ttl shop-data.ttl
python run_query.py capstone/queries/cq1-pending.rq capstone/ontology.ttl shop-data.ttl
python validate.py capstone/ontology.ttl capstone/ontology.ttl shop-data.ttl bad-data.ttl
```

第三条用第 10 天的坏数据演示"数字商品不能退"这条规则确实在起作用（文件名按你自己的调整）。参考数据上，前两条的结果是 3 个大额订单（O9006、O9003、O9009）和 3 个待处理订单合计 1846.00。

### 第 5 步：小测验 2（约 20 分钟）

共 10 题，每题 10 分，满分 100，覆盖第 8 到 14 天。闭卷做，可以用工具跑代码验证。答案写进 `quiz-2-answers.md`。答案和评分标准在我这里。

10 题都要作答，得分不低于 70 分才算合格。第 5 题的形状我会用你的数据重跑（和页末"当天产出"的合格标准是同一条）。

**第 1 题（OWL）** 下面 4 个属性，在 OWL 里各应声明为 `owl:ObjectProperty` 还是 `owl:DatatypeProperty`？

`shop:returnedProduct`（range 是 `shop:Product`）、`shop:carrier`（range 是 `xsd:string`）、`shop:ships`（range 是 `shop:Order`）、`shop:amount`（range 是 `xsd:decimal`）

**第 2 题（OWL）** `shop:PendingOrder` 是用 `owl:equivalentClass` 定义的，`shop:Order` 上的"有下单客户"是用 `rdfs:subClassOf` 加限制写的。哪一种写法能让推理机自动把个体归入这个类？用"必要条件""充分必要条件"解释。

**第 3 题（OWL）** 用一句大白话说出下面这条公理的意思：

```turtle
shop:ReturnRequest rdfs:subClassOf [
    a owl:Restriction ;
    owl:onProperty shop:returnsOrder ;
    owl:someValuesFrom shop:Order
] .
```

**第 4 题（开放世界）** 本体里 `shop:placedBy` 是函数型属性，并且"每个订单至少有一位下单客户"。(1) 订单 A 没写下单客户，OWL 推理机怎么看？(2) 订单 B 写了两位下单客户 x 和 y，OWL 推理机得出什么？(3) 要让 (2) 变成矛盾，需要补什么？

**第 5 题（SHACL，动手）** 为 `shop:Payment` 写一个 SHACL 形状，表达三条规则：每笔付款对应且只对应一个订单；付款金额是大于 0 的小数；付款方式只能是 `"card"` 或 `"wallet"`。交形状的 Turtle 文本，以及对你的数据校验的结果。属性名用你自己本体里的；本体里没有付款金额或付款方式这两个属性时，先把它们补进本体和数据，再写形状。

**第 6 题（OWL 和 SHACL）** 下面三个需求，各应该用 OWL 还是 SHACL？各用一句话说明理由。

- (a) 订单缺少订单编号时报错。
- (b) 状态是 delivered 的订单自动归入"已送达订单"这个类。
- (c) 发现"同一件商品既是实体商品又是数字商品"这种逻辑冲突。

**第 7 题（SKOS 和 AWS Context）** `skos:altLabel` 是做什么的？按 AWS Context 文档的说法，为什么只把别名写在 `skos:altLabel` 里不够，还应该写进定义？

**第 8 题（AWS Context）** 下面四种情况，上传本体时分别会得到**错误**、**警告**，还是**都没有**？

- (a) 文件里用了 `owl:imports`。
- (b) 某个属性没有写 `rdfs:comment`。
- (c) 文件里一个类都没声明。
- (d) 某个类没有标识属性。

**第 9 题（AWS Context）** (1) 得到一个本体有哪三种办法？(2) 自定义本体可以用在哪种连接上做文档抽取？(3) 什么叫 grounding？

**第 10 题（AWS Context）** (1) 当问题点到本体里一个术语的名时，AWS Context 会额外给检索 agent 哪两样东西？(2) 提问的人需要自己写图查询吗？(3) Ontologies 功能目前是什么发布状态？

### 第 6 步：清理（约 3 分钟，路径 A 必做）

按文件开头的清理清单逐条做，每做完一条在 `capstone/qa-log.md` 末尾记一行（做了什么、什么时间）。

清理记录里至少要有一行说明样例 `agent-context-sample` 已删除，不要求字面相同（和页末"当天产出"的合格标准是同一条）。

控制台是主路径。想用命令行的话，下面是对应的命令，2026-12-17 照 AWS 命令行 2.44.2 的帮助文本写的，**这些命令没有实际执行过**。删除不能撤销，运行前核对 ID。

```bash
# 删除样例 Agent Context。帮助写明删除是异步的
aws context delete-agent-context --region us-east-1 --agent-context-id <Agent Context 的 ID>

# 只读：确认它不在了，再看样例的两个连接还在不在
aws context list-agent-contexts --region us-east-1
aws context list-connections --region us-east-1

# 删除你上传的本体
aws context delete-ontology --region us-east-1 --ontology-id <本体的 ID>

# 只读：确认本体不在了
aws context list-ontologies --region us-east-1
```

删除本体和删除样例谁先谁后都可以：文档写明，通过"关联"用上的本体不拦删除，本体删掉后 Agent Context 里已经载入的内容还在（[What happens when you delete an ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-after-delete.html)）。如果 `list-connections` 里还有样例的连接，文档没有写该不该手动删，**不确定**；帮助里有 `delete-connection` 命令，参数是 `--connection-id`，要等用到它的 Agent Context 删完才删得掉。

### 第 7 步：写一页总结（约 5 分钟）

新建 `capstone/summary.md`，写四段，每段两三句：

1. 你的本体覆盖什么，有多少个类、属性、规则。
2. 收尾项目走到了第几步，依据是什么。
3. 三个测试问题的结果：哪些用上了本体，哪些没有，你认为原因是什么。
4. 如果把这套方法用到你自己工作里的一个领域，你会先写哪 5 个能力问题。

有两条照着来（和页末"当天产出"的合格标准是同一套）：

- 第 1 段的数字要和你的 `capstone/ontology.ttl` 对得上，以 `check_ontology.py` 打印的为准：类的个数看第 2 项，属性的个数看第 4 项，规则看第 10 项的 shape 数和 restriction 数。规则可以把这两个数分开写，也可以写它们的和。
- 第 4 段的 5 个能力问题要合格：每个问题以问号结尾；能用你那个领域的数据回答，答案对错分明；不是决策类、实现类或泛泛的问题。

### 选做：把同样的问题从 Kiro 里问一遍（约 15 分钟，仅路径 A，在清理之前做）

按第 12 天"选做"里的 MCP 配置，从 Kiro 里问第 1 个测试问题，对比它和控制台聊天的回答。文档说控制台的聊天用的是和 agent 相同的检索 API（[Step 3](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-question.html)），所以两边应当一致。做完把 MCP server 移除。

## 当天产出

**交三样东西：`capstone/qa-log.md`、`quiz-2-answers.md`、`capstone/summary.md`。**

合格标准（第 1 到 3 条全部满足算当天合格；收尾项目走到第几步，另按第 4 条记）：

1. `capstone/qa-log.md` 写明走的是路径 A 还是路径 B，三个测试问题齐全。路径 A：每个问题有关联前、关联后两次的回答原文和一行判断，有任务的 task-id 和最终状态。路径 B：每个问题有四行推演，抄出的定义和规则确实在你的 `capstone/ontology.ttl` 里，并附了本地查询的输出。
2. 小测验 2 的 10 题都作答了，得分不低于 70 分。第 5 题的形状我会用你的数据重跑。
3. `capstone/summary.md` 四段齐全，并且：
   - 第 1 段的数字和你的 `capstone/ontology.ttl` 对得上，以 `check_ontology.py` 打印的为准：类的个数看第 2 项，属性的个数看第 4 项，规则看第 10 项的 shape 数和 restriction 数。规则可以把这两个数分开写，也可以写它们的和。
   - 第 4 段有 5 个合格的能力问题：每个问题以问号结尾；能用你那个领域的数据回答，答案对错分明；不是决策类、实现类或泛泛的问题。
4. 收尾项目的进度：
   - **第 3 步**：路径 A，任务状态是 `COMPLETED`，并且三个问题里至少两个，关联后的回答或步骤里出现了你本体里的术语，或者 SQL 的条件和你本体里的规则一致。我按你贴的回答原文逐条判断。
   - **第 2 步**：上传成功（第 13 天的标准），但关联失败，或不足两个问题用上了本体。
   - **第 1 步**：走的是路径 B，本地自检通过。"本地自检通过"指第 13 天合格标准的第 1 到 5 条全部满足。
5. 路径 A：`capstone/qa-log.md` 末尾有清理记录，至少包含"已删除 agent-context-sample"这一条。不要求字面相同，有一行说明样例 `agent-context-sample` 已删除就算。

## 自测题

**1. 关联本体之后，AWS Context 会提议做什么？在哪里看这些提议？**

<details>
<summary>答案</summary>

提议把目录里的表链接到它们对应的类，叫 grounding。提议出现在 Agent Context 的 Curation 标签页，按审查策略自动应用或等你审核；默认的审查策略下是等你审核，14 天不审自动拒绝。来源：[Start grounding by associating an ontology](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-start.html)、[How structured data grounding works](https://docs.aws.amazon.com/context/latest/userguide/ontology-grounding-how-it-works.html)。

</details>

**2. 搜索是靠什么找到本体里的一个术语的？标签和别名在什么时候起作用？**

<details>
<summary>答案</summary>

靠术语的名字和定义。`rdfs:label`、`skos:prefLabel`、`skos:altLabel` 只在搜索已经返回这个术语之后，用来判断问题有没有点到它的名。来源：[How a custom ontology is used in agentic retrieval](https://docs.aws.amazon.com/context/latest/userguide/agentic-retrieval-custom-ontology.html)。

</details>

**3. 为什么要在关联之前先把三个问题问一遍？**

<details>
<summary>答案</summary>

留对照。只有和"没有本体时的回答"比较，才能看出本体带来了什么变化，才能判断回答是不是真的用上了你的定义和规则。

</details>

**4. 你改了本体里一条规则，想让 Agent Context 用新的。怎么做？**

<details>
<summary>答案</summary>

把改过的文件作为一个新本体上传，再把新本体关联到 Agent Context。同一个本体只能关联到同一个 Agent Context 一次，自定义本体也只有 `1.0.0` 一个版本，不能原地更新。

</details>

**5. 做完练习后，哪些东西不删会继续花钱？**

<details>
<summary>答案</summary>

样例 Agent Context 以及它创建的 Bedrock 托管知识库、连接、S3 桶、Glue 数据库等资源，删除前一直计费。删除样例后还要到各服务的控制台确认没有残留，并在一两天后核对账单。

</details>
