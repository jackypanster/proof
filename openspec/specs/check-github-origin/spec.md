# check-github-origin Specification

## Purpose
TBD - created by archiving change add-github-origin-detector. Update Purpose after archive.
## Requirements
### Requirement: GitHub 来源审计命令
CLI MUST 提供 `audit` 子命令来检查目标 git 仓库的典型 GitHub 指纹。

#### Scenario: 输入是有效仓库路径
- **GIVEN** CLI 以 `proof audit <path>`（`<path>` 为 git 仓库根目录）运行
- **WHEN** 命令执行
- **THEN** 依次运行并收集以下检查项的输出：
  - `git remote -v`
  - `git log --pretty='%h | %an <%ae> | %cn <%ce> | %s' | egrep -i 'github|web-flow|Merge pull request|Co-authored-by' | head -n 50`
  - `git log --pretty=%ae%n%ce | grep -Ei '@users\.noreply\.github\.com|@noreply\.github\.com' | sort -u`
  - `test -d .github && find .github -maxdepth 2 -type f -print`
  - 递归搜索仓库内容，过滤 `node_modules` 与 `dist` 目录，查找包含 `github.com` 或 `actions/` 的行并最多输出 50 条结果（等价于通过 `grep -RInE 'github\.com|actions/'` 实现）。
- **AND** 输出按检查项分组的报告，每段都有清晰的标题。

#### Scenario: 输入不是仓库路径
- **GIVEN** CLI 以非 git 仓库路径运行
- **WHEN** 审计开始
- **THEN** CLI 立即终止并提示该路径不是 git 仓库。

### Requirement: 可疑结果退出码
CLI MUST 用明确的退出码标识是否发现可疑的 GitHub 指纹。

#### Scenario: 检测到可疑信息
- **GIVEN** 任一检查项产生非空输出
- **WHEN** 审计结束
- **THEN** 进程以退出码 `2` 结束，并简要说明检测到可疑 GitHub 指纹。

#### Scenario: 未发现可疑信息
- **GIVEN** 所有检查项输出为空
- **WHEN** 审计结束
- **THEN** 进程以退出码 `0` 结束，并说明未发现 GitHub 指纹。

#### Scenario: 命令执行失败
- **GIVEN** 任一子进程非预期失败
- **WHEN** 审计结束
- **THEN** 进程以退出码 `1` 结束，并输出失败原因。

### Requirement: 详细终端日志输出
CLI MUST 输出易读的日志，确保非技术用户可以理解检查目的。

#### Scenario: 命令执行日志
- **AND** 每个检查 MUST 先输出一行人类可读的说明（不依赖命令行知识），随后才展示将要执行的命令。

### Requirement: 核心集成测试覆盖
CLI MUST 提供自动化测试以验证核心判定逻辑。

#### Scenario: GitHub 仓库被识别为可疑
- **GIVEN** 测试使用真实的 GitHub 仓库（例如 `https://github.com/jackypanster/tetris-web.git`）
- **WHEN** 运行 `proof audit <repo>`
- **THEN** 测试断言退出码为 `2`，且输出包含远程仓库信息。

#### Scenario: 非 GitHub 仓库判定为干净
- **GIVEN** 测试创建一个仅包含本地提交且没有 GitHub 远程的仓库
- **WHEN** 运行 `proof audit <repo>`
- **THEN** 测试断言退出码为 `0`，并输出“未发现 GitHub 指纹。”。

### Requirement: 结果摘要与建议
CLI MUST 在审计结束时输出总结与建议，帮助非技术用户理解结果。

#### Scenario: 检测到可疑信息
- **GIVEN** 至少一个检查标记为可疑
- **WHEN** 审计完成
- **THEN** CLI 输出包含“建议”或等价词汇的段落，提示用户进一步核查，并保留退出码 `2`。

#### Scenario: 未发现可疑信息
- **GIVEN** 所有检查无可疑输出
- **WHEN** 审计完成
- **THEN** CLI 输出一句积极确认并建议后续行动（例如“无需操作”），同时退出码为 `0`。

