## ADDED Requirements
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
