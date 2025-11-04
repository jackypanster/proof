## MODIFIED Requirements
### Requirement: 详细终端日志输出
CLI MUST 输出易读的日志，确保非技术用户可以理解检查目的。

#### Scenario: 命令执行日志
- **AND** 每个检查 MUST 先输出一行人类可读的说明（不依赖命令行知识），随后才展示将要执行的命令。

## ADDED Requirements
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
