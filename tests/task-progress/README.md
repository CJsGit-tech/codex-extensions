# Task Progress tests

[繁體中文](README.zh-TW.md)

From the repository root, run `python3 -B tests/task-progress/run.py` with Python 3.10+, Node.js 22.19+. Tests use disposable profiles and fixtures. They need no Codex credentials, working account or external network.

- Unit tests cover state transitions, evidence, rerun queues, revisions, expiry and offline selection examples.
- Integration tests cover the packaged manifest, hook, read-only status tool, JSON-RPC, inline behavior and a simulated JavaScript host bridge.
- Security tests verify credential masking and chat isolation, including scoped view handles and no HTTP listener even on explicit reopen. The engine tests reject automated manual approval.
- The separate smoke script exercises the package in a clean directory.

These tests do not verify an actual macOS Desktop session, a human confirmation or the quality of live model choices.

The engine, checks, selection, hook, protocol, native, status and security fixtures adapt [Task Progress 0.4.0](https://github.com/CJsGit-tech/task-progress/tree/f01aad1699eec92830e0b1c0be3db17d73f209b6) under its [MIT license](LICENSE). Adaptations resolve paths from this repository and limit the manual confirmation case to verifying rejection of agent approval.
