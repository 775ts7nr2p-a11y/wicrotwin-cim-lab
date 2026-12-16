# MicroTwin US · GitHub 存算一体项目发布指南

这是一份发布候选稿，尚未上线。美国业务可先通过一个可复现的阵列实验对接模拟存算芯片设计、器件建模和推理仿真团队。

## 先看两处

- 打开 `microtwin-cim-lab/results/range-vs-bits.png` 看首发图。直接在 GitHub 预览 README 时，这张图会出现在首屏附近。
- 打开 `microtwin-cim-lab/experiment.ipynb` 看四步实验。文件已包含输出，运行时需要把同目录下的 `cim.py` 一起保留。也可以在该目录运行 `python3 -m pip install -r requirements.txt` 和 `python3 cim.py`。

## 确认公开边界

建议只把 `microtwin-cim-lab/` 目录里的内容放入新的美国组织仓库，包含隐藏的 `.github` 和 `.gitignore`。本指南与 `launch/` 留作内部使用。选定代码和样例的许可范围后再发布。当前草稿未替公司选择许可证，未将其标为开源。

现有受限客户专区、客户实验、未发布的对照结果、邮件、研发主库、内部材料及其他公司的信息均无需公开。公开仓库不引用受限网址。对外只留美国业务邮箱。已有官网首页与本实验的受众不同，先用仓库首页展示实验。后续配套独立的美国站英文存算一体介绍页，再把 About 链接指到该页，并使用 `utm_source=github`。

## 第一周

1. 在独立的美国 GitHub 组织下新建 `microtwin-cim-lab`，先完成预览和检查。只提交候选目录的内容。建议描述用 “Reproducible analog compute-in-memory experiments on device variation, ADC calibration and matrix-vector error.”
2. 添加 `compute-in-memory`、`analog-computing`、`in-memory-computing`、`crossbar`、`adc`、`numpy`。组织主页置顶项目。可将 `launch/organization-profile.md` 用在组织的公开 `.github/profile/README.md`。
3. 首个 Release 用 `launch/release-notes.md`。在自己的 GitHub Discussions 或允许的技术社区中使用 `launch/post.md` 并附实际仓库地址及首发图。先请有兴趣的研究工程师尝试复现 128 行、4 bit 的反例。请他们只反馈公开的模拟器版本、量程规则和偏差，避免索取客户参数。
4. 接下来只选一个真实对照环境。把同一组合成输入和写入后的权重交给独立实现，先关掉额外噪声，再核对矩阵方向、差分顺序、零点和量化步长。未经实跑不宣称外部兼容或背书。只有在真正用 AIHWKit 做过实验后，再考虑向其 Show and Tell 分享复现笔记。
5. 第 7 天和第 14 天记录访客、完整克隆次数、外部复现、技术问题、美国邮箱中主题带 GitHub 的有效咨询及试点意向。前两项可在 Insights → Traffic 查看。阅读量高但无人复现时，先检查安装流程和范例，再扩展模型。

## 如何介绍结果

在 2% 逐器件写入标准差、256 行、五组配对随机种子的合成测试下，6 bit 保留原量程时平均相对输出误差为 18.65%，仅增加至 8 bit 时为 18.60%。6 bit 校准量程后为 5.63%。完整模型、逐次结果与局限见仓库里的 MODEL.md 和 results/。另一个 128 行、4 bit 的配置显示，减小削顶未必能改善总误差。请勿把数据解释为芯片实测、特定器件参数、LLM 准确率或真实产线收益。

## 入口

- [GitHub 存算一体主题页](https://github.com/topics/compute-in-memory)
- [设置主题](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics)
- [组织主页与置顶仓库](https://docs.github.com/en/organizations/collaborating-with-groups-in-organizations/customizing-your-organizations-profile)
- [查看仓库流量](https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/viewing-traffic-to-a-repository)
- [AIHWKit Show and Tell](https://github.com/IBM/aihwkit/discussions/categories/show-and-tell)
