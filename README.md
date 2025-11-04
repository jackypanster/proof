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
