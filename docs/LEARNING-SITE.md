# 发布教材站：导航、公开范围与构建验收

**语言 / Language:** 中文 · [English](/en/LEARNING-SITE.md)

<span id="编写指南"></span>

这页说明怎样组织教材站导航、从私有仓库生成公开站，以及上线前后检查什么。想改写章节正文，可以另看 [中文技术文档写作](https://github.com/redtidev1918/docsite/tree/main/skills/plain-chinese-docs)。

<span id="导航示例"></span>

## 组织导航

首页链接第一章和参考索引。侧边栏链接独立页面；各章的小节由页内目录组织。章节编号只用于阅读顺序。参考索引按读者会查找的词或问题分类。

中文侧边栏写在 `docs/_sidebar.md`，英文侧边栏写在 `docs/en/_sidebar.md`。英文链接以 `/en/` 开头。修改后在站点仓库根目录运行：

```bash
python3 /path/to/docsite/docsite.py update
python3 /path/to/docsite/docsite.py navcheck .
```

检查路径、分组和双语入口，详见[导航规则](/NAVIGATION.md)。

<span id="教材与私有资料共仓时-单独生成公开站"></span>
<span id="教材与私有资料共仓时，单独生成公开站"></span>

## 确定公开范围

私有仓库可以保留一份完整的本地阅读站。公开站从空暂存目录单独构建，只复制明确批准的页面、图片、组件和组件依赖的数据。

1. 维护公开内容白名单，不复制整个 `docs/` 或 `public/`。检查搜索索引、主题导入、静态文件复制和构建钩子是否会带出白名单外的内容。
2. 为公开站生成独立配置。关闭源码映射和指向私有仓库的编辑链接，删掉或改写暂存副本里的内部链接。不改源 Markdown。
3. 部署时只上传通过检查的产物目录。本地完整站的产物不进公开部署。设好目标路径对应的 VitePress `base`：根域名与 GitHub Pages 仓库子路径的配置不同。

<span id="减少维护成本"></span>
<span id="发布前检查清单"></span>

## 验收构建和生产站

1. **构建。** 用锁文件安装依赖（如 `npm ci`），运行目标站的公开构建命令。普通 docsite 使用 `npm run docs:build`；隔离公开站则使用该项目自己的构建入口。
2. **检查实际产物。** 核对部署目录中的页面、资源和链接。扫描 HTML、JS、CSS、JSON、SVG 等文本产物，检查凭据、个人联系方式和内部路径。对允许的图片等二进制资源另做人工检查。不要用本次输出反推允许列表，也不要把隐藏导航当成访问控制。任何一项检查失败就停止部署。
3. **回读生产站。** 打开首页、代表章节和已知锚点。检查站内搜索、语言切换和移动端侧栏，再直接访问一条应排除的私有路径。确认线上已部署本次版本。首次配置自动发布时，再用一次普通生产分支更新验证同一条发布链路。

可选的 [verify_public_dist.py](https://github.com/redtidev1918/docsite/blob/main/skills/docsite-publish/scripts/verify_public_dist.py) 只依赖 Python 标准库。把[示例策略](https://github.com/redtidev1918/docsite/blob/main/skills/docsite-publish/assets/public-policy.example.json) 改成项目实际允许的页面和资源，再检查部署目录：

```bash
python3 /path/to/docsite/skills/docsite-publish/scripts/verify_public_dist.py build/public/dist --policy public-policy.json
```

需要匹配项目自己的敏感字面量时，把 `--deny-file` 指向产物之外的本地文件。不要把这些值提交到公开模板或打印到 CI 日志。脚本不能代替链接、锚点、交互和二进制资源检查。完整流程见 [docsite-publish](https://github.com/redtidev1918/docsite/tree/main/skills/docsite-publish)。

<span id="vitepress-样式兼容-侧栏滚动条与长标题"></span>
<span id="vitepress-样式兼容：侧栏滚动条与长标题"></span>

VitePress 侧栏样式问题见[侧栏滚动条与长标题](/NAVIGATION.md#sidebar-scrollbar-and-long-titles)。
