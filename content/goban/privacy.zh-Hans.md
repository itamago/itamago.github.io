# Goban - 隐私政策

*最后更新：2026年12月21日*

Goban 是一款在您的电脑上运行的围棋游戏。本政策说明 Goban 处理哪些数据、这些数据去向何处，以及您享有的权利。

## 责任方

Pacôme Danhiez，Goban 的发行方。联系方式：[contact@itamago.com](mailto:contact@itamago.com)。

## 保留在您电脑上的内容

- **您的对局**：以 SGF 文件保存在 `Documents\Goban\Games` 中，并附有您对战 KataGo 的等级；您从其他文件夹打开的对局文件，则保存在该文件夹中。您与 KataGo（Goban 的围棋引擎）的对局在这台电脑上进行，使用其显卡或处理器：与之相关的任何内容都不会被发送到任何地方。
- **您的设置**：保存在这台电脑上的文件中，位于 `%LOCALAPPDATA%\Itamago\Goban`。
- **日志**：写在这台电脑上的文本文件，即 `%LOCALAPPDATA%\Itamago\Goban` 中的 `Goban.log`，用于帮助修复问题。Goban 每次启动时，会把上一份保留为 `Goban.previous.log`，并替换更早的一份。其中不含密码、登录令牌或聊天消息。“关于 Goban”可打开其所在文件夹。
- **崩溃报告**：如果 Goban 意外停止，会在 `%LOCALAPPDATA%\Itamago\Goban\crashes` 中写入一份崩溃报告（小型转储文件：Goban 当时内存中的一部分内容）。其中可能含有 Goban 当时所显示内容的片段，例如某位棋手的名字。它保留在这台电脑上：Goban 绝不会发送它，是否将其发送给发行方由您决定。

Goban 不向其发行方发送任何内容。它没有广告、没有分析统计，也没有追踪。

## 发送到 Online-Go.com 的内容

Goban 通过 Online Go Server（“OGS”，https://online-go.com）进行在线对局，这是一项第三方服务。

- **Goban 启动时**，会连接到 online-go.com 以显示实时对局：无需任何账号，或者如果您保持登录状态，则使用您的账号。与任何网站一样，OGS 随后会收到您连接的 IP 地址。
- **当您登录时**，OGS 的登录页面会在您的浏览器中打开：Goban 绝不会看到您的密码。随后 OGS 会向 Goban 提供登录令牌。为了让您在多次启动之间保持登录状态，Goban 将其中一个令牌保存在 Windows 凭据管理器中，由您的 Windows 账号加以保护；其余令牌在 Goban 运行期间保留在内存中。任何令牌都不会被写入文件或日志。退出登录会将其从这台电脑上删除，并请求 OGS 撤销它。
- **当您对局、观战或发起挑战时**，Goban 会将您的着法和挑战发送给 OGS，由 OGS 展示给其他棋手。

OGS 如何处理这些数据，请见其自身的隐私政策：https://online-go.com/docs/privacy-policy。

## Microsoft 的组件

Goban 通过 ONNX Runtime 和 DirectML 运行 KataGo，它们都是 Microsoft 的组件。

- Goban 已关闭 ONNX Runtime 的遥测。
- DirectML 可能会依照 Windows 诊断数据设置所允许的范围，向 Microsoft 发送诊断数据。请参阅 Microsoft 隐私声明：https://aka.ms/privacy。

## Steam 和 Microsoft Store

如果您通过 Steam 或 Microsoft Store 获得 Goban，则由该平台依其自身隐私政策处理您的账号和更新。

## 您的权利

Goban 不在您的电脑之外保留任何关于您的数据：卸载 Goban 并删除其文件夹，即可删除上述数据。如果您保持登录 OGS，请先退出登录，或在 Windows 凭据管理器中删除以 Goban/OGS 开头的条目。

对于 OGS、Steam 或 Microsoft 所持有的数据，请联系它们。

如对本政策有任何疑问，或要行使《通用数据保护条例》规定的权利（访问、更正、删除、反对），请联系 [contact@itamago.com](mailto:contact@itamago.com)。您也可以向您所在地的数据保护机构投诉；在法国，该机构为 CNIL。

## 变更

本政策的任何变更都会连同日期发布在本页面上，并在 Goban 的发行说明中公布。
