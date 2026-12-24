# qwen3.8-max 送审回稿 (2026-12-24)

- 模型: qwen3.8-max provider=LLM_CHANNEL(AGENT_ROLE) enable_thinking=true thinking_budget=65536
- 送审件: PKG_KB_DECISIONS_20261224.md
- usage: {"prompt_tokens": 2989, "total_tokens": 18427, "completion_tokens": 15438, "prompt_tokens_details": {"cached_tokens": 0, "text_tokens": 2989}, "completion_tokens_details": {"reasoning_tokens": 12419, "text_tokens": 15438}}

## 正文

- Q1:  
  【裁定】选 A。段落级证据面只能定死为“来源追溯 / 证据导航资源”，不得表述为对注释主张的语义支持或文献验证。B 不成立：加限定语仍会在摘要/图注中形成“证据支持”暗示。C 不必全撤：该面板仍可留在主线，但必须以审计/边界结果出现，而不是能力证明。  
  【论文/摘要/图注可用英文措辞】  
  > The literature panel is a source-traceability and evidence-navigation resource: it returns corpus spans that can be located in the frozen literature corpus, but it does not assert semantic support for annotation claims. In the preregistered audit, after remediation 100/100 requests returned traceable spans, but 0/100 met the predefined direct-support criterion; upper-bound diagnosis found direct support in 1/25 sampled claims (4.0%, 95% CP 0.10–20.35) and 1/70 scanned units (1.4%, 95% CP 0.04–7.70).  
  【必须披露的数字】  
  1. 修复后：100/100 可返回可定位段落；  
  2. 修复前后：Direct 均为 0/100；  
  3. 修复前或原始抽样：30/100 未返回段落文字；  
  4. 上限诊断：1/25 = 4.0%，95% CP 0.10–20.35；1/70 = 1.4%，95% CP 0.04–7.70；  
  5. 若提及工程修复，还需给出回归一致性：41/41、86/86；  
  6. 若提及唯一 Direct 上界案例，必须说明它是检索漏检，不作为当前返回通道的支持证据。  
  【是否还值得花时间】不值得为当前投稿继续投入。不要为了“改主张粒度后再测”重开主线评测；那会变成新的研究问题，只能作为未来工作并单独预注册。当前唯一可接受的动作是冻结现有审计结果并写入论文。  
  【依据】工程修复只解决了“能否返回文字/能否定位”，没有解决“返回文字是否直接支持注释主张”。0/100 不是检索偶发失败，且上界诊断显示原文层面 Direct 也极低。因此瓶颈在主张粒度与证据链接关系，不在检索。若保留较高定位，审稿人会合理质疑系统把“来源可定位”误当作“证据支持”。  
  【代价】论文失去一个听起来更强的“文献支持注释”叙事；主线必须收缩到可审计连接、评价映射政策反转、来源追溯审计。对外传播吸引力会下降，但这是当前证据能支撑的边界。  
  【反证条件】只有满足以下条件才可翻转：在新的预注册、独立盲评、第三人裁决下，使用冻结语料和冻结主张集，Direct 比例达到事先声明的可辩护阈值；可执行最低门槛建议为：至少 100 条请求中 Direct ≥25%，且 95% CI 下限 ≥15%。若只是修改判据、放宽 Direct 定义、或事后挑选更容易支持的粒度，不构成翻转依据。

- Q2:  
  【裁定】选 B。B1 现在不得进入主准确率表；只能作为“跨发育期 / 跨输入模式适用边界”研究，报告域适配闸结果、输入门缺陷和拒判行为。当前材料不足以支持其进入主评估。A 作为主评估不成立；C 暂缓也不必要，因为已有六门结果可用于边界分析。  
  【依据】B1 的关键输入门未闭合：使用归一化值而非明确 raw counts，无 QC 列、无预处理记录，exon/intron 计数定义 unknown。这使它不满足主评估所需的可复算输入定义。标签只有 10 个粗类，另有大量匿名簇；与现有叶级体系匹配会产生映射风险。统计单位必须是供者而非核或样本；胎期 snRNA 与既有 3′ 成人/视网膜臂存在明显域差异。若强行进主表，会把不可评或大概率域外的数据包装成验证。  
  【若未来要进入任何准确率表，必须写死的硬约束】  
  1. 统计单位：30 个供者。不得把 402,993 核或 36 样本当独立样本；同一供者的两个样本必须合并、配对或作为供者内重复处理。  
  2. 标签粒度：只使用 `author_cell_type` 的 10 个粗类。匿名簇不得冒充细胞类型，只能用于拒判、未分配或探索性分析。  
  3. 标签映射：22 叶到 10 粗类的映射必须在运行前冻结，并留审计表。模型叶级预测应先坍缩到粗类；无法映射的叶标 `UNMAPPABLE`。宽口径祖先/后代匹配只能作为敏感性分析，不能作为主口径。  
  4. 输入定义：若使用 X，必须明确写“X 为归一化值，约等于 log1p(CP10k)，非 raw counts；无 QC/预处理记录；exon/intron 计数定义 unknown”。若方法要求 raw counts 或明确计数定义而不可得，应标 `UNASSESSABLE`，不得硬跑。  
  5. n_eff：每个报告类别必须给出有效供者数。低支撑类（如仅 3 个供者支撑）必须单独标注，并不进入总体结论；需给出剔除/保留两套敏感性结果。  
  6. 区间：必须报告供者级区间，例如 per-donor metric 后做 donor bootstrap 或 donor-level CI；不得只报核级 CI。  
  7. 域适配闸：冻结阈值 C1≥0.90、C2≤0.25；C3 仅记录。任一硬阈值不满足即 `OUT_OF_DOMAIN`。  
  【若判 OUT_OF_DOMAIN / UNASSESSABLE，论文定位】写成 applicability-domain audit / boundary case，不写成验证臂。可用口径：  
  > The fetal snRNA retina dataset was evaluated against the frozen domain gate and input requirements. It did not satisfy the applicability criteria and is therefore reported as an out-of-domain / unassessable boundary case rather than an accuracy validation.  
  这可以支撑“系统有明确适用域和拒判行为”，但不能支撑泛化到胎期、snRNA 或跨平台。  
  【代价】论文少一个潜在外部验证；需要额外解释为什么不把大规模数据纳入主表；审稿人可能追问为何放弃大样本。但代价低于把输入不清、标签粗、域外风险高的数据塞进主评估。  
  【反证条件】若同时满足以下条件，可考虑升级为次要外部臂，但仍不应直接替代主表：  
  1. 输入门闭合：获得可溯源 raw counts，或明确可复算的计数矩阵、QC/预处理记录、exon/intron 定义；  
  2. 域适配闸 PASS：C1≥0.90 且 C2≤0.25；  
  3. 10 粗类映射冻结且映射后每类供者数足以支持供者级估计；  
  4. 供者级区间可复算；  
  5. 以上变更通过预注册修正案，而不是事后纳入。  
  只过域适配闸但输入门仍不清，不构成进主表条件。

- Q3:  
  【裁定】选 A。按既定 No-Go 执行：12-30 结束时仍无合格候选，即停止扩搜；不启动 C08 Tabula Sapiens Eye 亚集试探；本周起转入收束版。B 不成立：C08 是弱候选，亚集试探会变成事后找数据凑验证。C 不成立：再延扩搜会挤占收束时间，且没有证据表明新通道能产生合格候选。  
  【依据】当前合格候选为 0。C08 只有 4 个眼供者、混合平台、多器官整卷、无角膜缘专属类，且还需要亚集；这不满足外部验证所需的独立性和标签可解释性。项目已有明确 No-Go 条件，现在距离截止只有 6 天，继续扩搜的期望收益低于收束论文的收益。A4 主表已不能支撑“KB 优于基线”的主张，此时再加弱候选只会放大风险。  
  【代价】外部验证面会变窄，论文必须更明确地限定适用范围；可能被审稿人问“为什么没有第二个合格成人眼表验证”。对策是把它作为预注册停止规则和收束版设计的一部分，而不是隐藏。  
  【反证条件】只有 12-30 前出现真正合格候选，才可翻转。合格候选必须同时满足：  
  1. 通过冻结六门，或仅有可立即闭合且不依赖主观清洗的轻微条件；  
  2. 眼表/眼组织相关，且与训练、基线、已有资源独立；  
  3. 统计单位可落到供者，并有足够供者支撑；  
  4. 标签可映射到现有本体，且不依赖大量人工重命名；  
  5. 输入矩阵、平台、计数定义可审计；  
  6. 域适配闸可计算。  
  C08 只有在能形成可冻结眼表亚集、供者数/平台/标签/输入定义全部达标后才可重启；否则不做。  
  【12-24 到 12-30 的顺序与算力分配】  
  1. 第一优先级：Q1 段落证据收束。它决定论文主张边界，必须最先冻结。算力需求低，主要是审计表、图注、措辞和复算。  
  2. 第二优先级：B1 边界分析。只跑域适配闸、输入门判定和必要供者级统计设计；若早期判 `OUT_OF_DOMAIN` 或 `UNASSESSABLE`，立即停止重算力。  
  3. 第三优先级：扩搜/收束。扩搜只保留最低限度候选表更新和 12-30 终审；不投入新算力，不做 C08 亚集试验。  
  建议时间占比：Q1 约 40%，B1 约 35%，扩搜终审与收束整合约 15%，缓冲 10%。

- 落地动作（按先后顺序、谁做、做完怎么验）  
  1. 冻结 Q1 证据面板收束包。  
     负责人：证据审计负责人 + 论文负责人；独立验证人复核。  
     动作：落盘 `q1_evidence_closeout.md`，包含上述英文措辞、必须披露数字、图注、禁词检查。  
     完成判据：文件入库并有版本哈希；0/100、1/25、1/70、30/100、100/100 等数字可从冻结日志复算；独立验证人签字；论文草稿中不再出现“文献支持注释”类正面主张。  
  2. 锁定扩搜 No-Go 与候选表。  
     负责人：数据检索负责人 + 项目负责人。  
     动作：落盘截至 12-24 的候选筛查表，标明合格候选 = 0；写入 12-30 23:59 截止规则；禁止在截止前启动 C08 亚集任务。  
     完成判据：候选表和 No-Go 备忘落盘；任何新任务创建需项目负责人书面豁免；若 12-30 无合格候选，系统生成 `STOP_EXPANSION` 文件。  
  3. 提交 B1 边界研究预注册备忘。  
     负责人：评测负责人 + 数据管理负责人。  
     动作：落盘 `b1_boundary_protocol.md`，写死：统计单位 = 30 供者；只用 10 粗类；匿名簇不入准确率；22 叶到 10 粗类映射冻结；输入为归一化值且计数定义 unknown；域闸阈值 C1≥0.90、C2≤0.25；低支撑类单独标注。  
     完成判据：备忘入库；映射表可查；评测脚本 dry-run 能输出 `PASS/OUT_OF_DOMAIN/UNASSESSABLE`，但默认不输出主表准确率。  
  4. 运行 B1 域适配闸与输入门判定。  
     负责人：评测负责人。  
     动作：按冻结协议计算 C1/C2/C3，并给出输入门结论。  
     完成判据：生成 `b1_gate_report`；若 `OUT_OF_DOMAIN` 或 `UNASSESSABLE`，论文边界段落自动生成并进入草稿；若 `PASS`，不得自动进主表，必须触发预注册修正案并暂停。  
  5. 合并收束版论文主线。  
     负责人：论文负责人。  
     动作：将主线限定为：可审计连接系统、A4 评价映射政策导致排名反转、证据通道来源追溯审计、B1 适用域边界。  
     完成判据：主稿、摘要、图注通过禁词检查；没有将 KB 相对基线优势作为主要结论；没有将段落证据面写成语义支持；内部两人签字后可进入下一轮润色。

## 思考过程

我们需要回答中文。用户要求作为独立技术审稿人/裁决者，对 Q1-Q3 给裁定、依据、代价、反证条件，最后落地动作。需要严格直接，不复述材料，独立判断。我们需要分析材料。

核心：EyeKB 系统论文，有红线禁写某些主张。已有冻结数字：A4 主表宽口径，KB 38.89, CN-v2 77.78, marker 27.78；post-hoc 映射修订后 KB vs 基线反转，已不得把 KB 相对基线优势作主要结论。段落证据通道工程修复有效但直接支持 0/100；来源支持上限诊断 Direct 1/25 4.0%，全70 1/70 1.4%；多数来源不直接支持主张；结论瓶颈在来源支持性上限不在检索；建议降级为来源追溯与证据导航资源。

B1 胎视网膜：六门 5 PASS + 1 CONDITIONAL 输入门 raw/X 归一化，无QC/预处理，计数定义 unknown；规模 402,993 核，30供者，统计单位供者；标签 10粗类 + 43匿名簇；独立性没问题；域适配预注册阈值；已知视网膜两条3′臂过闸，snRNA未见，跨模式会被域适配闸判域外，应降级披露。待裁是否进主评估。

外扩候选：合格候选=0；C08 Tabula Sapiens Eye 弱/条件候选；No-Go：第一周 12-23到12-30结束仍无合格研究则停止扩搜，以现有 A4 + 证据审计完成收束版。今天 12-24，时间约三周到 2027-01中旬。

需要裁定：
Q1 定位。候选 A 降级定死；B 保留较高定位加限定；C 撤出主线只补充。
我认为应选 A 或 C？ 论文定位是可审计连接，证据通道是其中一部分。复测建议降级为来源追溯与证据导航资源。Direct 0/100，上限低。若主线包含证据审计，可以作为审计结果/负结果/边界报告。C 撤出主线可能过度，因为系统论文主张可审计连接，证据通道可以展示“来源可定位”但不主张语义支持。A 定死降级更合适：主线中只作为审计/追溯资源，明确不是证据支持。需要给英文措辞和披露数字。是否值得再花时间：不为当前论文再花时间追求 Direct，除非改变主张粒度/证据链接政策且有预注册新评测；现在停。可考虑把主张粒度改小？ 材料显示上限低，改小可能增加 Direct，但会改变评测对象，且时间不足，不能作为主线。除非有明确资源把 gene-cell-type 主张拆成更细的 expression/localization/mention 并重新预注册。当前停。

需要措辞： "The evidence panel provides traceable source excerpts linked to annotation records; in a preregistered audit it returned text for 100/100 requests, all mapped verbatim to frozen corpus chunks, but 0/100 returned passages met the predefined direct-support criterion. In an upper-bound diagnosis, direct support was observed in 1/25 sampled claims (4.0%, 95% CP 0.10–20.35) and 1/70 scanned units (1.4%, 95% CP 0.04–7.70). These results indicate source navigation rather than semantic validation." 需要必须披露数字：修复后文字返回 100/100? 原材料 100? D/H panel etc. 主要：0/100 Direct; 1/25 and 1/70; maybe 30未返回段落文字原始抽样？ 复测建议补充：原始抽样100个请求中另有30个未返回段落文字？ Wait: "并须补充：原始抽样 100 个请求中另有 30 个未返回段落文字；来源可定位性不等同于证据对主张的语义支持性。" 但前面说 H-panel 文字返回率 51% -> 100%; 线上 108 空段落 328 ->0；可能原始抽样100中修复前30未返回？ 措辞要披露如果适用： in the original 100-request audit, 30 requests did not return passage text before remediation? 或 after? 材料："并须补充：原始抽样 100 个请求中另有 30 个未返回段落文字；来源可定位性不等同于证据对主张的语义支持性。" 可能指最初100请求中30无段落文字（修复前）。需要披露：修复后 100/100? 如果论文写修复后，则可以说 after remediation 100/100 returned text; in the initial sample 30/100 lacked text. 必须披露数字：0/100, 1/25, 1/70, maybe 30/100 no text pre-remediation, 41/41/86/86 regression? Not necessary. But user asks must disclose numbers. Include 0/100 Direct, 1/25 4.0 CI, 1/70 1.4 CI, and if claiming retrieval fixed: 100% text return after fix and 30/100 previously missing. Also Direct 0/100 before and after. Maybe partial distribution? Not necessary but if space.

Q2 B1。候选 A 进主评估，B 只边界研究，C 暂缓。
需要判断。主评估应该基于预注册协议？ B1 是胎期 snRNA，域适配很可能域外。输入门 CONDITIONAL: raw/X is normalized, no QC, no preprocessing, count definition unknown. 对主评估，输入数据定义不清是重大问题。预注册域适配闸阈值，若判域外照实报。但主评估准确率表需要可比标签、统计单位、输入计数定义。B1 标签只有10粗类，现有22叶？匹配问题。若进主评估，需要映射到10粗类或叶？ 22叶与10粗类粒度不同，可能宽口径？ 但主表 A4 是18簇，外部卷？ B1 如果进主评估会引入胎期、snRNA、归一化输入、无QC，可能削弱主评估可解释性。若按已冻结协议走域适配闸，若域外就报域外，可以作为边界/负结果。问题是“现在是否进主评估？” 我倾向 B：只按跨发育期/跨输入模式适用边界研究，不进主准确率表。原因：输入门 CONDITIONAL 且计数定义 unknown，标签粒度粗，统计单位供者，域适配先验很可能域外；主评估需要清晰可复算的计数和标签映射。作为边界研究可报告闸结果和拒判行为，符合论文方法学主张。若域适配判域外，则作为 out-of-domain/UNASSESSABLE 边界案例，不进准确率主表，只进适用域/拒判分析。若竟然过闸，也仍因标签粗和输入条件只作敏感性/补充，除非完成硬约束。用户要求若进给硬约束；若判 OUT_OF_DOMAIN 怎么定位。我们选 B，不是进主评估。但需要可能给如果进？ 也许裁定 B，但仍可写若后续要进必须满足条件。题目要求：若进，必须写死硬约束；若判 OUT_OF_DOMAIN/UNASSESSABLE，论文定位。因为不选 A，可给 B 的硬约束和定位。

但需要检查是否应该选 A 因为预注册已冻结，不能事后改？ 材料：预注册 v1.0 早于下载冻结，闸阈值写死；主臂 DEV-RET-v1 + 副臂 DEV-EYE-v1。已知跨模式臂会被域适配闸判域外，不是读数错，应降级披露。外部卷 B1 已六门，1 CONDITIONAL。若按预注册，可能应进主评估并照实报域外。但“主评估”是否意味着准确率表？ 如果判域外，就不报准确率？ 可以进主评估作为域适配测试。候选 A：进主评估（按冻结协议走域适配闸；若域外照实报域外）。候选 B：只按边界研究，不进主准确率表。二者差异可能是叙事位置。独立判断：由于 B1 输入条件不清且胎期 snRNA 与既有视网膜臂差异大，不适合主准确率结论；但可以作为预注册边界案例。若完全暂缓会浪费已有六门。选 B 较稳。

需要给硬约束：统计单位=30供者；任何准确率/区间必须供者级汇总，不能以核为独立样本；标签只使用 author_cell_type 10粗类，禁止把匿名簇当细胞类型；映射必须预注册，叶到粗类只允许祖先/后代宽口径并单列敏感性；输入必须明确使用 X 归一化值而非 raw counts，披露无 QC/预处理、count definition unknown；域适配闸 C1/C2 阈值冻结，若 C1<0.90 或 C2>0.25 标 OUT_OF_DOMAIN；n_eff 以最小供者数/类计算，低支撑类 lens epithelial 286核≥3供者需单独标低支撑，不进入总体点估计或做剔除敏感性；报告供者级区间（例如 bootstrap供者重采样）；任何胎/成体、3′/snRNA比较不得解释为方法优劣。若判 OUT_OF_DOMAIN/UNASSESSABLE：论文定位为 applicability-domain audit / boundary case，说明系统正确拒绝或降级，不作为性能验证；可写“the frozen domain gate classified B1 as outside the validated domain; therefore no accuracy claim is made.”

Q3 扩搜截止与 C08。候选 A 停止扩搜；B 12-30后 C08亚集试探；C 再延。今天 12-24，No-Go 说到 12-30 无合格即停。合格候选=0，C08弱。独立判断：按 A，12-30 无合格停止，不试 C08。原因：时间余量三周，收束版需要写作/审计；C08 4眼供者、多器官、混合平台、无角膜缘专属类，统计弱，可能引入新偏差；试探会破坏 No-Go 纪律。可设置一个非常有限的例外？ 用户问裁定，选 A。需要给本周三件顺序和时间算力：1) 段落证据收尾（冻结审计文本、图表、措辞）优先级最高，因为论文红线和主线；2) B1 边界分析（域适配闸、输入披露、供者级统计设计）次之，算力中等；3) 扩搜只做到 12-30 形式化关闭，不再投入算力。或者如果 B1 域适配需要算力，但段落证据收尾主要是写作/冻结。今天最该落地：1 冻结证据审计叙事与数字表，生成论文可用句/图注；完成判据：包含 0/100,1/25,1/70,30/100等数字，经独立复算/对照冻结报告，且禁词检查通过。2 下发扩搜停止倒计时与合格候选判定表；完成判据：12-30 23:59 前由两人复核候选表，若无合格则生成 STOP 备忘，不再开启 C08 亚集。或者今天应先做 B1 输入门决策？ 因为 B1 conditional 需要判断是否可做。 但今天最该先落地可能：冻结 Q1 措辞和停止扩搜纪律。 B1 可以明天。

需要落地动作按序编号，谁做，做完怎么验。要具体。

考虑是否需要给 Q1 选 A 而非 C。 A 定死降级为来源追溯与证据导航资源。B 保留较高定位加限定不成立，因为 0 Direct 和上限低，任何较高定位都会被审稿人攻击。C 撤出主线可能损失系统论文的可审计连接主张；可以作为审计结果保留在主线但降级。故 A。

需要反证条件：
Q1 反证条件：如果在冻结语料/冻结主张集上，按预定义 Direct 判据，通过主张粒度重构或证据链接政策变更，独立盲评得到 Direct 支持率显著提升且有统计学意义，例如 >? 需要可执行。可设定：新的预注册审计中 Direct ≥ 30% 或下界 > 某个阈值？ 但材料中上限 4%。 反证条件应严谨：只有当改变主张粒度后，在同样预注册、双模型盲评、第三裁决下，Direct 比例在合理样本量下达到可辩护阈值（如 ≥30% 且 95% CI 下限 ≥15%）并且证明不是判据放松/选择偏差，才可恢复较高定位。或者发现冻结语料中大量 Direct 被检索/切分漏掉，且修复后 Direct 从 0/100 变为非零且可复现。但上限诊断已扫描70单元，只有1。反证：证明 1/70 是抽样误差/判据过严，且原文中存在可机器定位的 Direct 段落被漏检，重测达到预定阈值。也可说如果获得新的合格证据语料（非当前冻结语料）且预注册 Direct 达标。需要明确。

Q2 反证条件：如果 B1 的输入门可补齐（获得 raw counts、QC/预处理记录、exon/intron定义），且域适配闸通过（C1≥0.90/C2≤0.25），且标签映射经独立审核稳定，供者级准确率可估计且与既有3′臂不混淆，则可升级为主评估或补充主表。或者如果域适配闸判域外但研究问题就是适用域，则维持边界。若 B1 过闸且粗类映射后供者级结果稳健，可作为补充验证但不替代 A4。反证条件要可判。

Q3 反证条件：如果在 12-30 前出现合格候选：成人眼表、独立供者足够（例如 ≥? 供者）、平台匹配或可域适配、标签可用、无重大缺失、通过六门，则恢复扩搜/纳入。或者 C08 只有当能提供明确角膜缘/眼表亚集、足够供者（如 ≥6?）、平台单一或可分层、标签可映射，才考虑。当前不成立。需要给阈值？ 可执行：合格候选定义为六门全 PASS 或仅可接受 CONDITIONAL且可修复；眼组织相关，独立于训练/基线，供者数足以做供者级统计（≥6供者？ 材料低支撑类≥3供者；但合理至少 6? 可以定 ≥6 供者或每类 ≥3供者且总供者≥10? 需要不要过度发明。可以写“按冻结六门与既有外部卷标准：无未解决 CONDITIONAL，统计单位可落到供者，标签粒度可映射，域适配可计算”。反证：出现这样的候选。

需要代价：
Q1 代价：放弃 evidence-backed 叙事，系统主张变弱，审稿人可能质疑“可审计但不支持”；需要把论文重心转向审计连接与方法学发现；可能影响吸引力。还有不能再用“证据支持注释”宣传。
Q2 代价：B1 不进主表，少一个外部验证；可能被质疑未利用已有大数据；需要写清边界/拒判，增加披露复杂度；若域外，不能支持泛化。若强行进主表代价更大。
Q3 代价：停止扩搜意味着只有 A4 主表，外部验证单薄；论文需要依靠方法学审计和负结果；可能影响完整性；但避免低质量数据凑数。

需要独立判断，不附和倾向。材料里倾向 Q1 A? Q2? Q3 A? 我们可以按自己判断。

需要注意禁写：不要自己使用禁写主张作为正面主张。可以说不能写 evidence-backed annotation 等。英文措辞避免禁词？ 禁写包括 `evidence-backed annotation`/`verified literature-supported annotation`。措辞不要出现这些作为主张。可以用 "source-traceable" "evidence navigation" "audit". Need maybe avoid phrase "evidence-backed". It's okay to mention prohibited? We can mention as prohibition. In English wording, avoid.

Need final format:
- Q1: 【裁定】...【依据】...【代价】...【反证条件】...
- Q2: 同
- Q3: 同
- 最后：落地动作（按序编号，含"完成判据"）

Need be direct, no pleasantries, no restating too much. But need enough detail.

Let's think deeper to ensure decisions robust.

Q1: Is option C maybe better? The paper's strongest claim is "能把知识资源、预测输出、规范本体、评价关系、文献来源做可审计连接的系统" + method finding mapping policy reverses ranking. Evidence panel with Direct 0/100 could be seen as failure if in main line. But if main claim is auditable connections, showing that source links are traceable but semantic support absent is actually an important audit finding. It can be in main text as a negative audit result. If moved to supplement, main claim may lack demonstration of literature source connection. Option A: define as source tracing/navigation resource, report 0 Direct. That is best. Need say not "higher positioning with caveats" because caveats insufficient if abstract/figures imply support. If any figure panel title should be "Source traceability audit" not "Evidence support".

Should we spend time changing claim granularity? The upper-bound diagnosis says bottleneck at claim granularity/evidence link relation. If claim granularity changed to smaller, e.g., gene mentioned in tissue context, might get more Direct. But that would no longer test complete annotation claim (cell type + gene). For a systems paper, could be interesting but time not worth; would move goalposts and risk post-hoc. Stop for current paper. Could include as future work. If doing, must preregister new claim schema and not mix with current audit.

Q2: Need maybe decide A? Let's weigh. The project has pre-registration protocol for B1? It says 域适配：预注册 v1.0 早于下载冻结，闸阈值写死；主臂 DEV-RET-v1 + 副臂 DEV-EYE-v1. "待裁：B1 现在是否进主评估？还是只作边界研究？还是暂缓？" If there is a pre-registration that includes B1? It might be pre-registered as external validation arm? If so, not entering main evaluation could be seen as moving goalposts. But if B1 is conditional and likely out-of-domain, pre-registration may have specified domain gate; if out-of-domain, it doesn't contribute accuracy. Option A says enter main evaluation, run gate, if out-of-domain report out-of-domain. Option B says only boundary, not main accuracy table. The practical difference: If gate passes, would it enter main accuracy table? Under A yes? Under B no. Given input issues and label mismatch, even if passes domain gate, should it enter main accuracy? Probably no unless hard constraints met. So B is safer. But if pre-registration says B1 is an arm, then excluding it entirely if passes could be questionable. However, the materials say B1 is CONDITIONAL input gate: X normalized, no QC, no preprocessing, count definition unknown. This may make UNASSESSABLE. We can rule B with condition: if all conditionalities resolved and gate passes, it may be added as a secondary/supplementary arm, not main A4 table, by pre-registered amendment. But current not main.

Need define "主评估". Could mean main paper evaluation table. We can say not in primary accuracy table; use as applicability-domain audit. If it passes gate after resolving input issues, can be supplementary external arm with donor-level metrics, but not replace A4.

Need discuss label matching 10 coarse classes vs 22 leaves. Existing 22 leaves? It says B1 labels 10 coarse classes vs existing 22 leaves. Need handle: Use coarse-to-leaf mapping? If model outputs 22 leaves, to compare to 10 coarse classes, need collapse model predictions to coarse classes according to frozen ontology mapping. Or if using leaf-level, many B1 labels unknown. Should not inflate by assigning anonymous clusters. Hard constraint: only 10 author_cell_type classes; anonymous clusters excluded from accuracy or used only for reject/uncertainty analysis. Matching: map 22 leaves to 10 coarse via frozen ontology; if a leaf has no unambiguous coarse parent, exclude/label UNMAPPABLE. Report both strict leaf-to-coarse (prediction collapsed) and ancestor/descendant wide? But main should be strict exact coarse match; wide sensitivity separate. Need mention n_eff: number of donors per class; classes with <3 donors flagged; overall metric weighted by donors? Need avoid pseudoreplication. Compute per-donor confusion matrix then aggregate? Could use donor-level UWA? Need propose: For each donor, compute per-class accuracy over nuclei, then report median/IQR across donors and bootstrap CI over donors. But classes with few donors not stable. n_eff = number of donors contributing to each class after mapping; total n_eff=30. If class lens epithelial only 3 donors, low-support. Report donor-level intervals. Also sample nested: 36 samples but 30 donors; use donor as independent unit; do not let two samples from same donor count twice; if sample-level analysis, include donor random effect or pair within donor.

Domain gate: C1≥0.90/C2≤0.25. If C3 only record. If OUT_OF_DOMAIN, no accuracy claim; present as boundary case. If UNASSESSABLE due input missing, same.

Potential issue: B1 is fetal snRNA, maybe valuable to show system knows its domain limits. This aligns with method paper. Good.

Q3: Need allocate time and compute from 12-24 to 12-30. Let's design schedule:
- Day 0 (12-24): freeze Q1 audit numbers and wording; issue stop-expansion gate. Also start B1 input memo.
- 12-24 to 12-26: Q1 final audit table/figure and manuscript paragraph. Verify by independent recomputation from frozen registry and evaluation logs; pass prohibited-term lint.
- 12-24 to 12-27: B1 boundary protocol: finalize label mapping, donor-level stats, domain gate run script, conditional disclosure. Run gate once with frozen features; produce OUT_OF_DOMAIN/ASSESSABLE memo. Compute only if gate passes? But likely out. Use limited compute.
- 12-24 to 12-30: expansion monitoring only: automated metadata scan maybe minimal; human review only if candidate passes automatic thresholds. On 12-30 produce STOP/CONTINUE decision.
Priority order: Q1 first because it determines paper claims; B1 second because could add boundary; expansion last, mostly no-op.
Compute: Q1 negligible; B1 moderate for domain adaptation gate and donor-level bootstrap if needed; expansion zero/low. If B1 gate needs heavy mapping of 400k nuclei, allocate after Q1, but if OUT_OF_DOMAIN early, stop before heavy accuracy.

Today's most actionable 1-2 actions:
1. Freeze and sign off Q1 evidence-panel wording and audit table. Owner: evidence/audit lead + manuscript lead + independent verifier. Completion: file in repo with hash; includes required numbers; CI checks reproduce numbers from frozen logs; manuscript lint passes no prohibited claims.
2. Create B1 "boundary-only" analysis plan and stop condition for expansion. Owner: eval lead + data governance. Completion: one-page preregistered memo: B1 not primary; donor unit; label mapping; gate thresholds; STOP expansion criteria; signed by PI; stored with timestamp. Or maybe today's second should be expansion stop memo because deadline. But B1 plan also urgent. Could say today: (1) Q1 freeze; (2) issue 12-30 expansion stop gate and candidate zero status. B1 plan tomorrow. User asks today最该先落地的 1–2 个动作. We can choose Q1 freeze and expansion stop gate. But also need B1? The three tasks order includes B1. Maybe today's 1-2: Q1 freeze; B1 input/domain boundary memo. Expansion stop can be automatic from existing No-Go, but need formalize. Which is more important? Q1 definitely. For Q3, to prevent scope creep, today should lock No-Go: candidate table with 0 qualified, set 12-30 checkpoint. That's low effort. So choose: 1 Q1 freeze; 2 expansion stop checkpoint + B1 boundary memo? Need 1-2 only. Could list two: (1) Q1 audit closeout; (2) joint closeout memo for expansion deadline and B1 non-primary status. But user asks each completion criteria. Maybe separate.

Let's formulate final with concise but thorough.

Need ensure not using "evidence-backed annotation" except as prohibited. In Q1 English wording: avoid. Could say:
"The literature panel is a source-traceability and evidence-navigation interface: for each audited request it returns corpus spans that can be located in the frozen literature corpus. It does not assert that the returned spans semantically support the annotation. In the preregistered audit, direct support was 0/100; upper-bound sampling found 1/25 claims with a directly supporting span (4.0%, 95% CP 0.10–20.35) and 1/70 scanned units (1.4%, 95% CP 0.04–7.70)."
Need include 30/100? Maybe:
"Before remediation, 30/100 audited requests returned no passage text; after remediation, 100/100 returned traceable spans, but direct support remained 0/100." This is good. Must disclose numbers: 30/100 no text before, 100/100 after, 0/100 direct before/after, 1/25, 1/70 with CP. Also maybe 55.7% no gene mention? Not necessary but if claim about source support upper bound, could include 39/70 no gene in chunks. But must disclose enough. Let's list required: 0/100 Direct; 1/25 Direct 4.0% CI; 1/70 Direct 1.4% CI; 30/100 originally no returned text (if reporting remediation); 100/100 post-fix return; maybe 0/100 Direct post-fix. Also if figure includes distribution, Partial/Context etc. But not necessary.

Need mention whether worth time: Stop for current submission. Do not re-test after changing claim granularity unless new preregistration and independent sample; not on critical path. If want future, separate.

Q2 details:
裁定：B. 依据：输入门未闭合（normalized X, no QC, count definition unknown）；标签粒度粗且匿名簇；统计单位供者；域先验不同；主评估需要可复算、可比；作为边界研究能保留价值并避免把域外/不可评当验证。代价：少一个正向外部卷；需写边界和拒判；可能被问为何不用大数据；若后续过闸也只能补充。反证条件：若获得 raw/QC/预处理/计数定义，域适配通过，标签映射稳定，供者级指标可复算，且预注册修正案批准，可升级为次要外部臂；若仅想过闸但输入不清仍不进。

Need include hard constraints even if B: "若后续要进任何准确率表，必须..." and OUT_OF_DOMAIN positioning.

Q3 details:
裁定：A. 依据：合格候选=0；C08不满足（4供者、混合平台、多器官、无角膜缘专属类、需亚集）；时间只剩三周；No-Go已预注册；继续试探是目标移动且挤占收束。代价：外部验证只剩 A4 和 B1边界，论文外部泛化主张要收窄；可能审稿人问覆盖不足。反证条件：12-30前出现合格候选，满足六门 PASS/可修复、独立供者足够、眼表/角膜缘相关、标签可映射、域适配可计算；或 C08 能提供可冻结亚集且供者数/标签/平台达到预设合格标准（例如眼表亚集、≥?供者、单一平台或可分层、六门通过）。 Need avoid inventing too specific? We can set threshold: "至少与 A4/B1 同等可评：统计单位可落到供者且每报告类≥3供者，总供者数不低于现有低支撑外部臂；无未解决输入门". But C08 has 4 eye donors, likely fail. Could say "例如总供者≥6且关键类≥3" but may be arbitrary. Use principle.

Weekly allocation:
- 12-24: Q1 closeout first; Q3 stop gate; B1 plan.
- 12-24–12-26: Q1 manuscript/figures frozen.
- 12-25–12-28: B1 boundary analysis: run domain gate, input disclosure, donor-level schema; if OUT_OF_DOMAIN stop compute.
- 12-29–12-30: expansion checkpoint; if no qualified, STOP memo; integrate into manuscript scope.
Time percentages: Q1 40%, B1 35%, expansion/closeout 15%, buffer 10? But user asks order allocate time and compute. Could say compute priority: Q1 no heavy compute; B1 only domain gate and donor-level bootstrap; expansion zero new compute; if B1 out-of-domain early, reallocate to manuscript. Need not exact percentages but can give.

Need final "落地动作" with owners. Since no actual team names, use roles: manuscript lead, evidence/audit lead, eval lead, data manager, independent verifier, PI/route. Need completion criteria: file落盘, hash, CI, numbers reproducible, gate PASS/STOP memo.

Let's design numbered actions:
1. 冻结 Q1 证据面板收束包。Owner: evidence audit lead + manuscript lead; independent verifier checks. Deliverables: `q1_evidence_closeout.md` with English sentence, figure caption, required numbers, prohibited claim lint pass. Completion: numbers recomputed from frozen logs/registry produce identical values; two sign-offs; manuscript section uses only source-traceability wording.
2. 锁定 B1 为边界研究并生成预注册备忘。Owner: eval lead + data manager. Deliverables: B1 boundary protocol: donor as unit, 10 coarse labels, anonymous clusters excluded, mapping table, low-support flag, domain gate thresholds, conditional disclosure. Completion: memo committed; mapping table reviewed; script dry-run produces gate status without accuracy claim; if OUT_OF_DOMAIN, text template triggered.
3. 运行 B1 域适配闸与输入门披露，不跑全量准确率除非过闸且修正。Owner: eval lead. Completion: gate report with C1/C2/C3, status PASS/OUT_OF_DOMAIN/UNASSESSABLE; if OUT/UNASSESSABLE, paper paragraph committed; if PASS, escalate and halt before main table pending amendment.
4. 执行扩搜停止闸。Owner: data search lead. Deliverables: candidate table as of 12-24 and 12-30; qualified criteria checklist; STOP memo if none. Completion: 12-30 23:59 timestamped decision; if STOP, no C08 subset job launched; manuscript scope updated.
5. 汇总收束版论文主表/审计图。Owner: manuscript lead. Completion: main claims only A4 mapping reversal + audit connections + B1 boundary; all prohibited claims removed; internal review passes.

Need maybe order: Q1 first, expansion stop memo today, B1 protocol. But above okay.

Need mention if Q1 worth more time: no. If future: only separate preregistered claim-granularity study, not current submission.

Need ensure final answer not too verbose? Desired 9, okay detailed.

Potential pitfalls: The user says "不要复述材料". We should avoid long restatement. Use concise basis referencing key numbers but not repeating all. We can cite critical numbers. It's okay.

Need maybe state if info insufficient? Are any insufficient? For Q2, maybe info insufficient to judge B1 accuracy because count definition unknown. We can say currently材料不足以支持主评估. But user asks if信息不足以判某项，明确说材料不足. We can incorporate: Q2 current materials insufficient for primary accuracy because input gate unresolved; therefore B. For Q1 enough. Q3 enough.

Need maybe address Q2 option A not成立? Say "A 现在不成立：输入门 CONDITIONAL 未闭合，主评估不可复算；若仅按闸报域外可以，但不应称为主准确率验证." Good.

Need maybe address Q1 B not成立: "B 不成立：限定语不能改变 0/100 Direct 的实质，仍会让摘要/图注产生暗示。" C not chosen: "C 过度撤退，因为可审计连接需要展示来源链接；但必须降级。"

Need maybe include exact English wording and required numbers under Q1. Could put in 【裁定】 or separate. User asks Q1裁定并给出 (1)(2)(3). Our format can include under Q1 sections. Need maintain requested format: - Q1: 【裁定】...【依据】...【代价】...【反证条件】... But also include (2)(3). We can embed: in Q1 after 反证条件 add 【论文措辞】 and 【是否继续投入】. Or within 【裁定】 include. To satisfy, use:
- Q1:
【裁定】选 A。...
【论文可用英文措辞】...
【必须披露数字】...
【是否继续投入】...
【依据】...
【代价】...
【反证条件】...
This deviates but okay. They specified format but likely okay if fields present. Maybe keep four required tags and include sub-bullets in 裁定? Better:
- Q1:
【裁定】A。附：英文措辞...；必须披露...；不再投入...
【依据】...
【代价】...
【反证条件】...
That works.

Need ensure final includes Q2 if进? Since not进, but user says若进必须写硬约束; we can say "因不选 A，以下为主表准入门槛；未满足前不得进主表". Also OUT_OF_DOMAIN定位.

Need maybe mention "n_eff". In Q2 hard constraints: n_eff = donors not nuclei; for class-level metrics n_eff_class = number of donors with ≥? nuclei; report donor-level CI. Need mention 36 samples nested: collapse to donor or model donor as random effect. If two samples per donor, not independent; either combine within donor or paired analysis.

Need maybe mention "标签粒度 10 粗类与现有 22 叶的匹配问题": Use frozen ontology mapping from 22 leaves to 10 coarse. If model predicts leaves, collapse predictions to coarse; do not map anonymous clusters; ambiguous leaves excluded or marked. Report exact coarse match as primary; wide ancestor/descendant only sensitivity. If mapping many-to-one? Need specify. If a coarse class contains multiple leaves, prediction any leaf under same coarse counts as correct only if collapsed; but if author label coarse and prediction leaf under same coarse, okay under coarse. If prediction leaf outside coarse, wrong. If leaf not mappable, UNMAPPABLE. Do not use post-hoc mapping to improve score; mapping frozen before run.

Need maybe mention "CONDITIONAL input gate" in B1: Since X is normalized, if no raw counts, cannot reconstruct counts; if model requires raw, use X with disclosure? But if method can accept normalized? Need not. Hard constraint: If using X, state "input is normalized values approximating log1p(CP10k), not raw counts; no QC/ preprocessing; exon/intron inclusion unknown"; if these violate model assumptions, mark UNASSESSABLE. Do not pretend raw. If raw/X needed and unavailable, no primary evaluation.

Need maybe mention "C3 only record". Good.

Need maybe mention "A4 post-hoc mapping reversal"? For Q3 basis: main conclusion cannot rely on KB advantage; adding weak C08 won't fix and may compound. Good.

Need maybe include "No-Go" as pre-registered. Good.

Need think about if Q1 should include "Direct 0/100 after remediation" but upper bound 1/25 includes one Direct. There's apparent inconsistency: returned paragraphs Direct 0/100, but source upper bound found 1/25 Direct in original PMID chunks. The one Direct was retrieval miss (C-16). If the one Direct was in corpus but not returned, then if retrieval fixed maybe Direct could be 1/100? But materials say only 1 example Direct is retrieval漏检. Should we recommend fixing retrieval for that one? It might be worth low effort? But user asks whether worth time e.g. claim granularity small or stop. The one Direct is retrieval miss; fixing it could yield 1/100 Direct, still negligible. Not worth for claim. But for audit integrity, if known retrieval miss, should either fix or disclose? It says唯一1例Direct是检索漏检. If paper reports 0/100 returned direct, but corpus upper bound has 1 direct not returned, okay if disclose. Could a reviewer ask why not fix? It may be worth a minimal patch to include that one? But changing retrieval after audit could be post-hoc. Better: do not alter main audit; report as audit finding. If easily fixable, could run a frozen regression? But time? The question: "是否还值得为它再花时间（例如把主张粒度改小后再测，还是停）" I'd say stop except for one narrow correction? Maybe no, because even if retrieved, Direct remains ≤1%. But if the only Direct was missed, it demonstrates retrieval not perfect; however upper-bound diagnosis already covers. For current paper, no re-test. Could note: only allowable minimal action is to add the known missed Direct to the audit narrative as a retrieval miss, not to re-run or claim improvement. But maybe not necessary. Let's include: no further optimization; if the one known miss is to be mentioned, label it as upper-bound diagnosis finding, not a new evidence-support result.

Need consider Q1 option C: If the evidence panel is a failure, maybe move to supplement to avoid reviewer focus. But system paper's audit connection may require it. A is transparent. Good.

Need maybe include "must not use phrase 'evidence-backed' or 'verified literature-supported' in abstract/figures". Good.

Need final tone: direct, no fluff. Use Chinese with English sentence.

Let's draft final.

Detailed Q1:
【裁定】选 A。将段落证据面定死为 source-traceability/evidence-navigation resource；不得作为语义支持或文献验证。主线可保留为审计对象，但不得作为性能/证据支持主张。B 不成立；C 不必全撤，但图/表必须降级。
【论文可用英文措辞】"The literature panel provides source traceability and evidence navigation: it returns corpus spans that can be located in the frozen literature corpus and linked to annotation records. It does not assert semantic support for the annotation. In the preregistered audit, after remediation 100/100 requests returned traceable spans, but 0/100 met the predefined direct-support criterion; before remediation 30/100 requests returned no span and direct support was also 0/100. Upper-bound diagnosis found direct support in 1/25 sampled claims (4.0%, 95% CP 0.10–20.35) and 1/70 scanned source units (1.4%, 95% CP 0.04–7.70)."
Maybe too long but okay. Must disclose numbers list.
【是否继续投入】停。不为当前投稿再测主张粒度改小。若未来做，必须新预注册、独立样本、不得与本次审计混同。
【依据】工程修复解决返回/定位，不改变语义支持；0/100 和上限诊断表明瓶颈在主张-证据关系，不在检索；保留较高定位会暗示未证实能力；撤出主线会削弱可审计连接展示。
【代价】失去 evidence-backed 叙事；论文主张变窄；需要把重点转向可审计连接和映射政策反转；审稿可能认为资源不够强。
【反证条件】在冻结语料和冻结主张集上，预注册独立盲评显示 Direct 显著非零且达到预定可辩护阈值（例如 Direct ≥30%且95%CI下限≥15%，或事先声明的等效阈值），且证明非判据放松/抽样偏差；或发现可复现的检索/切分缺陷导致大量 Direct 漏检，修复后在锁定测试集上 Direct 显著提升。否则不翻转。

Need be careful: setting threshold 30% may be arbitrary but actionable. Could say "例如" but maybe should be firm. Use "最低可考虑阈值：Direct ≥20%且95% CI下限≥10%"? Which is more reasonable? With 100 samples, 0/100. To change positioning, need substantial. 30/100 maybe high. But as adjudicator, can set. Maybe "Direct ≥25%且95%CI下限≥15%"? Need not too arbitrary. Use "≥30%且下限≥15%" to be strict. Or avoid numeric and say "足以支持语义支持主张的预注册阈值". User asks可执行结论; numeric better. Let's choose: Direct ≥30% and CI lower bound ≥15% on at least 100 requests, or upper-bound Direct ≥20% with CI lower bound ≥10%? Hmm. The current upper bound 4%. To overturn, need strong. Let's state: "在当前冻结主张集上，除非重测 Direct ≥20%且95% CI下限≥10%，且上限诊断 Direct ≥15%且下限≥7%，才可考虑改定位." But multiple thresholds. Simpler: "在预注册、盲评、至少100条请求中，Direct ≥25%且95%CI下限≥15%". That is actionable. Add if claim granularity changed, must be new claim set and threshold pre-registered; cannot use same audit.

Q2:
【裁定】选 B。当前不得进主准确率表；作为跨发育期/跨输入模式适用边界/拒判研究。当前材料不足以支持主评估（输入门未闭合）。
【依据】输入 X normalized, no QC, count definition unknown ->不可复算；标签粗+匿名簇->可比性差；统计单位供者；域差异先验强；若强行主表会把不可评数据当验证。边界研究符合论文方法学。
【硬约束/准入门槛】（若未来要进任何准确率表/次要表）：1 统计单位=30供者；任何点估计/区间按供者聚合；36样本嵌套，不得独立计数；2 标签仅用10粗类，匿名簇不入准确率；3 映射冻结：22叶→10粗类，模型预测先坍缩；不可映射标 UNMAPPABLE；宽口径只敏感性；4 输入披露：使用 X 归一化值，说明无QC/预处理、计数定义 unknown；若方法要求 raw/明确 exon/intron 而不可得，标 UNASSESSABLE；5 n_eff：每类报告供者数，低支撑类（<3供者或核少）单独列/剔除敏感性；6 报告供者级区间（donor bootstrap或per-donor metrics）；7 域适配闸冻结 C1≥0.90/C2≤0.25，C3记录；不过闸即 OUT_OF_DOMAIN。
【OUT_OF_DOMAIN/UNASSESSABLE定位】论文写为 applicability-domain/boundary audit: "B1 was evaluated against the frozen domain gate; it did not satisfy the domain criteria / input requirements, so it is reported as out-of-domain/unassessable and not used for accuracy validation." 可展示拒判是系统边界而非失败。不得暗示泛化到胎期/snRNA。
【代价】少一个外部验证；可能被认为未充分利用大样本；需要额外披露；主表仍单薄。若误进主表代价更高。
【反证条件】若输入门补齐（raw或可追溯计数、QC/预处理、exon/intron定义），域适配 PASS，标签映射冻结且可审计，供者级指标稳定，并经预注册修正案批准，可升级为次要外部臂；若仅通过域闸但输入/标签问题未解决，仍不进主表。

Q3:
【裁定】选 A。12-30无合格即停扩搜；不启动 C08亚集；转入收束版。
【依据】合格候选0；C08弱（4眼供者、混合平台、多器官、无角膜缘专属类、需亚集）；预注册 No-Go；时间三周应收束；A4主表已有映射反转，不能靠弱候选补外部验证。继续扩搜会目标移动。
【代价】外部验证面窄；论文需明确限定适用范围；可能被质疑候选不足；但比低质量凑数好。
【反证条件】12-30前出现合格候选：通过冻结六门或仅可立即闭合的轻微条件；眼组织/眼表相关；独立于训练/基线；统计单位可落到供者且供者数/每类支撑足以做供者级估计；标签可映射；域适配可计算。C08只有在形成可冻结眼表亚集、供者/平台/标签满足上述标准后才可重启；否则不翻转。
【一周分配】顺序：12-24 Q1收束与扩搜停止备忘；12-24~26 Q1稿件冻结；12-25~28 B1边界分析（先域闸，若OUT即停）；12-29~30 扩搜终审与论文范围合并。算力：Q1低；B1仅域闸/必要供者级统计，若OUT不跑全量；扩搜0新增。

落地动作:
1. 发布 Q1 收束包。Who: evidence audit lead + manuscript lead; independent verifier. Done: file committed; numbers reproducible; lint pass; English wording adopted.
2. 锁定扩搜 No-Go 与候选表。Who: data search lead + PI. Done: candidate table timestamped; qualified=0; 12-30 checkpoint calendar; if no qualified auto STOP; no C08 job created.
3. 提交 B1 边界研究预注册备忘。Who: eval lead + data manager. Done: memo committed with constraints; mapping table; donor unit; gate thresholds; sign-off.
4. 运行 B1 域适配闸与输入门判定。Who: eval lead. Done: report C1/C2/C3 and status; if OUT/UNASSESSABLE, manuscript paragraph; if PASS, hold and require amendment.
5. 合并论文收束版大纲/主图。Who: manuscript lead. Done: main claims limited to auditable connections, A4 mapping reversal, evidence traceability audit, B1 boundary; prohibited claims removed; internal sign-off.

Need maybe include "完成判据" like file落盘/数字可复算/某门 PASS. Good.

Need ensure no prohibited phrases as positive. In English wording, "evidence navigation" okay. "evidence-backed" not used. In Chinese, may mention prohibited words as constraints. Fine.

Potential issue: The user says "禁写：领域空白/首创/更准/`evidence-backed annotation`/`verified literature-supported annotation`." We should avoid writing these as claims. In final, if I mention them, do as prohibition. Good.

Need maybe not say "更准" in Q2? Could say "方法优劣" not "更准". Avoid.

Need maybe mention "post-hoc EVAL_MAPPING_v1 单列不进主表"? Not necessary.

Need maybe state "材料不足" explicitly for Q2 primary evaluation. Use in 裁定: "当前材料不足以支持其进入主评估。" Good.

Let's consider if Q1 should include "Direct 0/100 after remediation" but upper bound 1/70. If we say "after remediation 100/100 returned traceable spans" but original says "复测主指标：返回段落对注释主张的直接支持=0/100，修复前同样0/100". It also says H-panel文字返回率100%; D-panel空段落率0/100; online explain 108 empty 0. So yes.

Need maybe include "来源可定位性不等同于语义支持性" in wording. Already.

Need maybe include "30/100未返回段落文字" exactly: "原始抽样100个请求中另有30个未返回段落文字". If after remediation all 100 returned, then before remediation 30 no text. Our wording says before remediation 30/100 returned no span. Good.

Need maybe include "41/41 and 86/86 regression"? Not necessary for paper. Must disclose numbers? Maybe not. The key is direct support. But if claiming engineering fix, include 100% return and regression. But user asks必须披露的数字. We can list more: "若写工程修复，需披露修复前30/100无段落、修复后100/100有段落、回归41/41与86/86全等；若不写工程修复，至少披露0/100、1/25、1/70." Good. Add in Q1.

Need maybe include "Direct 0/100 both pre/post" and "CP intervals". Good.

Need maybe include "Partial/Context distribution"? If figure shows distribution, disclose full distribution or at least Direct=0. Not necessary.

Need maybe include "the one Direct C-16 MUC4 was a retrieval miss"? If paper mentions upper bound, could disclose that the sole Direct was not returned by retrieval. Should we require? It's material. If we report 1/70, a reviewer may ask where. Could include in supplementary. Must disclose if using upper-bound: "the single direct-support case was identified in corpus but missed by retrieval." Add to required notes. Good.

Q1 English wording maybe too long; can be 2 sentences? User asks 1-2 sentences. Our sentence is long maybe 3. Need 1-2 sentences. Let's craft 2 sentences:
"The literature panel is a source-traceability and evidence-navigation resource: it returns corpus spans that can be located in the frozen literature corpus, but it does not assert semantic support for annotation claims. In the preregistered audit, after remediation 100/100 requests returned traceable spans yet 0/100 met the predefined direct-support criterion; upper-bound diagnosis found direct support in 1/25 sampled claims (4.0%, 95% CP 0.10–20.35) and 1/70 scanned units (1.4%, 95% CP 0.04–7.70)."
This is 2 sentences, but includes many numbers. Need also 30/100 before? Could add in caption or required disclosure. Maybe 2 sentences cannot include all. Could make second sentence longer: "...; before remediation 30/100 requests returned no span, and direct support was 0/100 both before and after remediation." That's 3. User asks 1-2 sentences + must disclose numbers separately. So provide 2 sentence main wording, and list required numbers including 30/100. Maybe okay. The wording can be 2 sentences but not all numbers; then required numbers list. Let's do:
English wording (abstract/figure):
"The literature panel is a source-traceability and evidence-navigation resource: it returns corpus spans that can be located in the frozen literature corpus, but it does not assert semantic support for annotation claims. In the preregistered audit, after remediation 100/100 requests returned traceable spans, but 0/100 met the predefined direct-support criterion; upper-bound diagnosis found direct support in 1/25 sampled claims (4.0%, 95% CP 0.10–20.35) and 1/70 scanned units (1.4%, 95% CP 0.04–7.70)."
Must disclose elsewhere: before remediation 30/100 no span, direct 0/100 pre/post, the sole direct in upper bound was retrieval miss, if engineering fix claimed regression 41/41/86/86. Good.

Need maybe ensure "after remediation 100/100" not conflict with original 100 requests where 30 no returned? It's before. Good.

Need maybe include "source traceability not evidence support" in figure title.

Now, final answer in Chinese. Need be direct.

Double-check no hidden requirement: "你是不属于本项目的独立技术裁决者。请针对 Q1–Q3 逐条给出【裁定】【依据】【代价】【反证条件】，最后给一段「落地动作（按先后顺序、谁做、做完怎么验）」。要求：独立判断，不因材料里列了倾向案就附和；若认为某个选项不成立，请直接说；如果信息不足以判某项，明确说「材料不足」。不要复述材料。"

We need maybe explicitly say option B/C not成立. We'll include.

Need maybe if information insufficient for Q2? We'll say.

Need maybe not too much restatement. But some numbers necessary. Fine.

Let's craft final with headings.

Potential nuance: Q2 candidate A "进主评估（按冻结预注册协议，走域适配闸；若判域外就照实报域外）" could be interpreted as not necessarily accuracy table if domain out. But I can say "如果'进主评估'仅指进入域适配审计，可以；但不得进入主准确率表。为防歧义，裁 B。" Good.

Need maybe mention "B1 现在材料不足以判其可评估，因此不能进主评估". Good.

Need maybe include "若 B1 域适配 OUT, 论文定位 out-of-domain; 若 UNASSESSABLE due input, 定位 input gate failure; both not validation." Good.

Need maybe include "C08 no-go exception only if pre-defined qualified candidate appears; not post-hoc subset fishing." Good.

Let's produce final. Ensure final answer only. Use bullet format.

One more thought: For Q1, should we choose C because Direct 0/100 could dominate reviewer attention? But the paper's strongest claim includes literature source auditable connection. If moved to supplement, main claim may be unsupported. A with negative result is more scientifically honest and can be framed as audit. Good.

For Q3, maybe should allow C08 subset if 12-30 no qualified? No, stop. Good.

Need maybe include "本周时间分配" in Q3. We'll provide a mini table.

Let's write final in Chinese with enough detail.
