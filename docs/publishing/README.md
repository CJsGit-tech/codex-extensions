# Release checklist

[繁體中文](README.zh-TW.md)

1. Compare the owner's source with the last published revision. Confirm distribution rights for code, media and dependencies. Work in a clean checkout.
2. Copy only distributable files. Keep the skill name and plugin identity stable. Update versions, changelog, prerequisites, instructions, demo and acceptance tests.
3. Update the root catalog. Add plugins to `.agents/plugins/marketplace.json` with a local path. Keep each package self-contained.
4. Run `python3 -B tests/check.py`, extend coverage for new behavior and try example prompts in fresh chats. Review staged files, including binaries and hidden files, for secrets, personal paths and unintended changes.
5. After authorized publication, check the public commit and repeat installation from a fresh anonymous clone. Report any unverified behavior separately.
