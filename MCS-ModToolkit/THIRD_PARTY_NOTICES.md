# 第三方素材与许可说明

本仓库不捆绑游戏、BepInEx、Harmony、Next 或 Steam 的程序集。以下说明适用于工具中参考或包含的第三方内容。

## 1. net-nrbf（MIT）

`02_工作区/scripts/nrbf.py` 的 NRBF 记录解析思路参考了 Kassy2048 的 [net-nrbf](https://github.com/Kassy2048/net-nrbf)，并针对觅长生 `mod.bin` 做了安全限制、损坏输入处理和纯 Python 实现。

```text
MIT License

Copyright (c) 2023 Kassy

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 2. 固定 mod.bin 测试样例

`02_工作区/scripts/tests/fixtures/mod_bin_sample.bin` 提取自 GlossMod 的 [MiChangSheng.ts](https://github.com/GlossMod/gmm-expands/blob/e764272c31d62577e66fd833b72e73033d8943d8/MiChangSheng.ts) 中的 `MOD_BIN_HEX`，仅作为解析器回归测试数据，不包含游戏存档或账号信息。

- 长度：1434 字节
- SHA-256：`29574028ce7f69257d322b1ebf60a021ed08a804978d2da09f3563e32930050c`
- 样例中的标题：`Gloss Mod Manager`

## 3. 固定上游参考快照

`05_资料库/上游参考/` 保存 22 个固定提交/标签的文本文件，用于核对版本、加载机制、API 和修复案例。准确来源、ref、用途与 SHA-256 见同目录 `manifest.json`。这些快照不包含游戏、BepInEx、Harmony、Next 或第三方 Mod 的程序集。

| 上游 | 保存内容 | 许可/权利说明 |
|------|----------|---------------|
| [magicskysword/Next](https://github.com/magicskysword/Next) | 更新记录、版本声明、README、csproj、JSON 补丁、LICENSE | MIT；已保存原始 LICENSE |
| [BepInEx/BepInEx](https://github.com/BepInEx/BepInEx) | Chainloader、插件特性、LICENSE | 已保存上游原始 LICENSE；程序集未捆绑 |
| [pardeike/Harmony](https://github.com/pardeike/Harmony) | README、LICENSE | MIT；已保存原始 LICENSE，程序集未捆绑 |
| [shabbywu/michangsheng](https://github.com/shabbywu/michangsheng) | 工坊、装备、背包、回合、工具 API 源码快照 | 反编译参考，未声明再许可；仅作 API 核对，不得据此重新分发游戏代码 |
| [chiqingsan/MapEnhanced-Fixed](https://github.com/chiqingsan/MapEnhanced-Fixed) | README、插件入口、两项具体补丁 | 未发现明确许可证；源码版权归原作者，仅作修复案例参考 |
| [ranxi0405/mcs-hehuan-fix](https://github.com/ranxi0405/mcs-hehuan-fix) | README、CHANGELOG | 未发现明确许可证；内容版权归原作者，仅作故障案例参考 |

下载工具只会访问固定 GitHub 内容 API，不抓取工坊 Mod，也不执行下载的代码。若上游作者提出权利主张，应从仓库移除对应快照，仅保留 URL、固定 ref 与哈希。

## 4. 其他 API 与格式参考

- [GlossMod/Gloss-Mod-Manager](https://github.com/GlossMod/Gloss-Mod-Manager)：`mod.bin` 字段与工坊 Mod 根标记。
- [Steam 创意工坊实现文档](https://partner.steamgames.com/doc/features/workshop/implementation)：工坊目录与在线元数据回退。

游戏名称、程序集与相关版权归原权利人所有。本项目仅用于个人学习、诊断和自制 Mod。
