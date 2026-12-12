---
agent:
  effort: high
skill:
  enabled: true
---

# Runbook：新增接口

## 适用场景

- 新增或修改服务端接口（HTTP、WebSocket、gRPC 等）的契约与实现。
- 接口的通用规则与各协议规则见[接口契约](api/contract.md)；本文只写实施步骤。

## 前置读取

- [接口契约](api/contract.md)

## 步骤

1. 确认协议、调用方与契约变更点，在版本 `update/<需求>/technical.md` 写明路径、消息、字段、错误码、鉴权与幂等，确认后实施。
2. 按[接口契约](api/contract.md)的通用规则与所选的协议文档设计契约；分层落点按[服务端分层](layering.md)。
3. 在 `domain` 定义业务规则与端口，`application` 编排事务；handler 职责与分层落点见[服务端分层](layering.md)。
4. 修改契约定义与注释，执行 `<生成命令>`；生成物与源契约一起提交。
5. 补充端到端测试：成功、参数错误、权限拒绝与幂等重复请求；长连接与流式接口覆盖连接建立、重连、超时、背压与取消。
6. 同步更新 `docs/ai/technical/` 的接口文档与错误码说明。

## 验证

- 生成命令无差异：`<生成命令>`
- 端到端测试通过：`<e2e 入口>`
- 接口路径、消息、字段、状态码与错误码和实现、文档一致。
- 新错误码已登记，日志与指标可定位失败原因。
- 长连接与流式接口的重连、超时、背压与取消已覆盖。

## 相关

- [服务端方案实现](implementation.md)
- [服务端分层](layering.md)
- [服务端运行](runtime.md)
- [可观测性](../../problems/observability.md)
