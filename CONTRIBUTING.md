# 贡献指南

[返回首页](README.md)

## 推荐文章或补充资料

欢迎推荐中国互联网与科技公司在职员工、离职员工或管理者公开发表的工作自述、离职复盘、公开信和独立回应。包含具体工作经历、组织实践或技术决策的短帖也可以投稿。跨年份和跨公司均可。

提交 [文章推荐](https://github.com/sorenjing/china-tech-workplace-archive/issues/new?template=recommend.yml)时，请至少提供标题、涉及公司和一个公开来源。有首发日期、转载或回应链接也可一并附上。已有条目可提交[资料补充或纠正](https://github.com/sorenjing/china-tech-workplace-archive/issues/new?template=correction.yml)。

## 提交 PR

1. 先按标题、别名或公司查找现有记录。同文转载补入该记录的来源栏。独立回应另建条目，在两篇记录之间添加链接。
2. 复制[记录模板](templates/article.md)到 `articles/`，用小写字母、数字和连字符命名。更新已有文章时沿用它的文件名。
3. 注明首发与最早公开传播证据。`索引日期` 用 `YYYY-MM-DD`，年份或时间无法定位可填 `待核`。`日期依据` 可填 `首发`、`据报道`、`公开传播`、`至迟` 或 `待核`。同一篇涉及多家公司时，用 `、` 分隔公司名，后面用 ` · ` 接业务线。
4. 一两句话概括作者具体谈了什么。根据作者、回应方和媒体各自的陈述明确归属。优先使用可公开打开的原帖链接，其次补可读存档、节选和报道。请勿上传未经许可的全文、长图或附有非公开个人信息的材料。
5. 运行 `python scripts/update_indexes.py` 更新目录。也可在 PR 中仅提交条目，由维护者生成目录。`python scripts/update_indexes.py --check` 可检查目录是否同步。

提交原创整理内容即同意按 [CC BY 4.0](LICENSE) 授权该贡献。引用第三方材料时请注明来源，材料适用自身的许可。
