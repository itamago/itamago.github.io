# Goban - Privacy policy

*Last updated: [DATE]*

Goban is a game of go that runs on your computer. This policy explains what data Goban handles, where it goes, and your rights.

## Who is responsible

Pacôme Danhiez, the publisher of Goban. Contact: [contact@itamago.com](mailto:contact@itamago.com).

## What stays on your computer

- **Your games**: saved as SGF files in `Documents\Goban\Games`, with your rank against KataGo; a game file you open from another folder is saved in that folder. Your games against KataGo, the go engine of Goban, are played on this computer, on its graphics card or its processor: nothing about them is sent anywhere.
- **Your settings**: saved in a file on this computer, in `%LOCALAPPDATA%\Itamago\Goban`.
- **The log**: a text file written on this computer, `Goban.log` in `%LOCALAPPDATA%\Itamago\Goban`, to help fix problems. Each launch of Goban keeps the previous one as `Goban.previous.log` and replaces the older one. It holds no password, no sign-in token and no chat message. About Goban opens its folder.
- **Crash reports**: if Goban stops unexpectedly, a crash report (a minidump: part of what Goban held in memory at that moment) is written in `%LOCALAPPDATA%\Itamago\Goban\crashes`. It may hold a fragment of what Goban was showing, such as a chat message. It stays on this computer: Goban never sends it, and you choose whether to send it to its publisher.

Goban sends nothing to its publisher. It has no advertising, no analytics and no tracking.

## What goes to Online-Go.com

Goban plays online through the Online Go Server ("OGS", https://online-go.com), a third-party service.

- **When Goban starts**, it connects to online-go.com to show the live games: without any account, or with yours if you stayed signed in. As with any website, OGS then receives the IP address of your connection.
- **When you sign in**, the sign-in page of OGS opens in your browser: Goban never sees your password. OGS then gives Goban sign-in tokens. So that you stay signed in from one launch to the next, Goban keeps one of them in the Windows Credential Manager, protected by your Windows account; the others stay in memory while Goban runs. None is ever written to a file or to the log. Signing out deletes it from this computer and asks OGS to revoke it.
- **When you play, watch, challenge or chat**, Goban sends your moves, your challenges and your chat messages to OGS, which shows them to the other players.

What OGS does with this data is described in its own privacy policy: https://online-go.com/docs/privacy-policy.

## The components of Microsoft

Goban runs KataGo through ONNX Runtime and DirectML, components of Microsoft.

- Goban switches the telemetry of ONNX Runtime off.
- DirectML may send diagnostic data to Microsoft, as the diagnostic data settings of Windows allow. See the Microsoft privacy statement: https://aka.ms/privacy.

## Steam and the Microsoft Store

If you obtained Goban through Steam or the Microsoft Store, that platform handles your account and the updates, under its own privacy policy.

## Your rights

Goban keeps no data about you outside your computer: uninstalling Goban and deleting its folders deletes the data above. If you stayed signed in to OGS, sign out first, or delete the entry that starts with Goban/OGS in the Windows Credential Manager.

For the data held by OGS, Steam or Microsoft, contact them.

For any question about this policy, or to exercise your rights under the General Data Protection Regulation (access, rectification, erasure, objection), contact [contact@itamago.com](mailto:contact@itamago.com). You may also lodge a complaint with your data protection authority; in France, the CNIL.

## Changes

A change of this policy is published on this page with its date, and announced in the release notes of Goban.
