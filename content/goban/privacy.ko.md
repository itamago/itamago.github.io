# Goban - 개인정보 처리방침

*최종 업데이트: 2026년 12월 21일*

Goban은 사용자의 컴퓨터에서 실행되는 바둑 게임입니다. 이 방침은 Goban이 어떤 데이터를 다루는지, 그 데이터가 어디로 가는지, 그리고 사용자의 권리를 설명합니다.

## 책임자

Goban의 발행인 Pacôme Danhiez입니다. 연락처: [contact@itamago.com](mailto:contact@itamago.com).

## 사용자의 컴퓨터에 남는 것

- **대국 기록**: SGF 파일로 `Documents\Goban\Games`에 저장되며, KataGo를 상대로 한 급수도 함께 저장됩니다. 다른 폴더에서 연 대국 파일은 그 폴더에 저장됩니다. Goban의 바둑 엔진인 KataGo와의 대국은 이 컴퓨터의 그래픽 카드 또는 프로세서에서 진행되며, 그에 관한 어떤 정보도 어디로도 전송되지 않습니다.
- **설정**: 이 컴퓨터의 `%LOCALAPPDATA%\Itamago\Goban`에 있는 파일에 저장됩니다.
- **로그**: 문제 해결을 돕기 위해 이 컴퓨터에 기록되는 텍스트 파일로, `%LOCALAPPDATA%\Itamago\Goban`의 `Goban.log`입니다. Goban을 실행할 때마다 이전 로그는 `Goban.previous.log`로 보관되고, 그보다 오래된 로그는 교체됩니다. 로그에는 비밀번호, 로그인 토큰, 채팅 메시지가 들어 있지 않습니다. Goban 정보에서 이 폴더를 열 수 있습니다.
- **충돌 보고서**: Goban이 예기치 않게 종료되면 충돌 보고서(미니덤프: 그 순간 Goban이 메모리에 가지고 있던 내용의 일부)가 `%LOCALAPPDATA%\Itamago\Goban\crashes`에 기록됩니다. 여기에는 대국자의 이름처럼 Goban이 화면에 표시하던 내용의 일부가 들어 있을 수 있습니다. 보고서는 이 컴퓨터에 남으며, Goban은 이를 절대 전송하지 않습니다. 발행인에게 보낼지는 사용자가 선택합니다.

Goban은 발행인에게 아무것도 보내지 않습니다. 광고도, 분석 도구도, 추적도 없습니다.

## Online-Go.com으로 전송되는 것

Goban은 제3자 서비스인 Online Go Server(“OGS”, https://online-go.com)를 통해 온라인으로 대국합니다.

- **Goban을 시작할 때** 실시간 대국을 보여 주기 위해 online-go.com에 연결합니다. 계정 없이 연결하거나, 로그인 상태를 유지했다면 사용자의 계정으로 연결합니다. 모든 웹사이트와 마찬가지로 OGS는 이때 사용자의 연결 IP 주소를 받습니다.
- **로그인할 때** OGS의 로그인 페이지가 브라우저에서 열리며, Goban은 비밀번호를 전혀 보지 못합니다. 그런 다음 OGS가 Goban에 로그인 토큰을 줍니다. 실행할 때마다 다시 로그인하지 않아도 되도록 Goban은 그중 하나를 Windows 자격 증명 관리자에 보관하며, 이는 사용자의 Windows 계정으로 보호됩니다. 나머지는 Goban이 실행되는 동안 메모리에만 있습니다. 어느 것도 파일이나 로그에 기록되지 않습니다. 로그아웃하면 이 컴퓨터에서 해당 토큰이 삭제되고 OGS에 그 폐기를 요청합니다.
- **대국하거나 관전하거나 대국을 신청할 때** Goban은 사용자의 수와 대국 신청을 OGS로 보내며, OGS는 이를 다른 대국자들에게 보여 줍니다.

OGS가 이 데이터를 어떻게 처리하는지는 OGS 자체의 개인정보 처리방침에 설명되어 있습니다: https://online-go.com/docs/privacy-policy.

## Microsoft의 구성 요소

Goban은 Microsoft의 구성 요소인 ONNX Runtime과 DirectML을 통해 KataGo를 실행합니다.

- Goban은 ONNX Runtime의 원격 분석을 끕니다.
- DirectML은 Windows의 진단 데이터 설정이 허용하는 범위에서 Microsoft에 진단 데이터를 보낼 수 있습니다. Microsoft 개인정보 보호 정책을 참조하십시오: https://aka.ms/privacy.

## Steam과 Microsoft Store

Steam 또는 Microsoft Store를 통해 Goban을 받으셨다면, 해당 플랫폼이 자체 개인정보 처리방침에 따라 사용자의 계정과 업데이트를 처리합니다.

## 사용자의 권리

Goban은 사용자의 컴퓨터 밖에는 사용자에 관한 어떤 데이터도 보관하지 않습니다. Goban을 제거하고 그 폴더를 삭제하면 위의 데이터가 삭제됩니다. OGS에 로그인 상태를 유지했다면 먼저 로그아웃하거나, Windows 자격 증명 관리자에서 Goban/OGS로 시작하는 항목을 삭제하십시오.

OGS, Steam 또는 Microsoft가 보유한 데이터에 대해서는 해당 업체에 문의하십시오.

이 방침에 관한 질문이 있거나 일반 데이터 보호 규정(GDPR)에 따른 권리(열람, 정정, 삭제, 처리 반대)를 행사하시려면 [contact@itamago.com](mailto:contact@itamago.com)으로 문의하십시오. 또한 관할 개인정보 보호 기관에 민원을 제기하실 수도 있으며, 프랑스에서는 CNIL입니다.

## 변경

이 방침이 변경되면 날짜와 함께 이 페이지에 게시하며, Goban의 릴리스 노트로 알립니다.
