# Proof CLI

检测 git 仓库是否存在 GitHub 指纹的命令行工具。

## 快速开始

**安装**
```bash
uv sync
```

**使用**
```bash
uv run proof audit /path/to/repo
```

## 退出码

- `0` - 未检测到 GitHub 指纹
- `1` - 命令执行失败（路径无效、git 错误等）
- `2` - 检测到疑似 GitHub 指纹

## 检测项

- Git 远程仓库地址
- 提交历史中的 GitHub 特征（web-flow、PR 合并、Co-authored-by）
- GitHub noreply 邮箱地址
- `.github/` 配置目录
- 源码中的 `github.com` 或 `actions/` 引用

## 示例

检测当前仓库：
```bash
uv run proof audit .
```

输出示例（检测到可疑结果）：
```
[1/5] 检查仓库配置的远程地址，确认是否指向 GitHub。
执行命令：git remote -v
origin  git@github.com:example/repo.git (fetch)
origin  git@github.com:example/repo.git (push)

……

=== 检测总结 ===
检测结果：发现 2 个可能来自 GitHub 的线索。
可疑检查列表：
- [远程仓库] 检查仓库配置的远程地址，确认是否指向 GitHub。
- [源码引用] 扫描代码内容中对 GitHub 或 GitHub Actions 的引用。
建议：请进一步核查仓库来源，并确认遵循原项目许可证。
```

## 依赖

- Python 3.9+
- uv 0.6+
- git、bash、grep、find

## 开发

安装开发依赖（包含 pytest）：

```bash
uv sync --extra dev
```

运行测试（集成测试会克隆公开仓库并执行真实 git 操作，需要网络访问）：

```bash
uv run pytest
```
