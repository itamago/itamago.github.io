# Goban - Política de privacidade

*Última atualização: 21 de dezembro de 2026*

O Goban é um jogo de go que roda no seu computador. Esta política explica quais dados o Goban trata, para onde eles vão e quais são os seus direitos.

## Quem é o responsável

Pacôme Danhiez, o editor do Goban. Contato: [contact@itamago.com](mailto:contact@itamago.com).

## O que fica no seu computador

- **Suas partidas**: salvas como arquivos SGF em `Documents\Goban\Games`, com o seu rank contra o KataGo; um arquivo de partida que você abre a partir de outra pasta é salvo nessa pasta. Suas partidas contra o KataGo, o motor de go do Goban, são jogadas neste computador, na placa de vídeo ou no processador: nada sobre elas é enviado a lugar nenhum.
- **Suas configurações**: salvas em um arquivo neste computador, em `%LOCALAPPDATA%\Itamago\Goban`.
- **O registro (log)**: um arquivo de texto gravado neste computador, `Goban.log` em `%LOCALAPPDATA%\Itamago\Goban`, para ajudar a corrigir problemas. A cada inicialização, o Goban guarda o registro anterior como `Goban.previous.log` e substitui o mais antigo. Ele não contém nenhuma senha, nenhum token de login e nenhuma mensagem de chat. Sobre o Goban abre a sua pasta.
- **Relatórios de falha**: se o Goban parar inesperadamente, um relatório de falha (um minidump: parte do que o Goban mantinha na memória naquele momento) é gravado em `%LOCALAPPDATA%\Itamago\Goban\crashes`. Ele pode conter um fragmento do que o Goban estava exibindo, como o nome de um jogador. Ele permanece neste computador: o Goban nunca o envia, e cabe a você decidir se o envia ao seu editor.

O Goban não envia nada ao seu editor. Não há publicidade, análise de uso nem rastreamento.

## O que vai para o Online-Go.com

O Goban joga online por meio do Online Go Server (“OGS”, https://online-go.com), um serviço de terceiros.

- **Quando o Goban inicia**, ele se conecta ao online-go.com para exibir as partidas ao vivo: sem nenhuma conta, ou com a sua, se você permaneceu conectado. Como em qualquer site, o OGS recebe então o endereço IP da sua conexão.
- **Quando você entra na sua conta**, a página de login do OGS abre no seu navegador: o Goban nunca vê a sua senha. O OGS fornece então ao Goban tokens de login. Para que você permaneça conectado de uma inicialização para a outra, o Goban guarda um deles no Gerenciador de Credenciais do Windows, protegido pela sua conta do Windows; os outros ficam na memória enquanto o Goban está em execução. Nenhum é gravado em arquivo nem no registro. Sair da conta o exclui deste computador e pede ao OGS que o revogue.
- **Quando você joga, assiste ou desafia**, o Goban envia suas jogadas e seus desafios ao OGS, que os mostra aos outros jogadores.

O que o OGS faz com esses dados está descrito na sua própria política de privacidade: https://online-go.com/docs/privacy-policy.

## Os componentes da Microsoft

O Goban executa o KataGo por meio do ONNX Runtime e do DirectML, componentes da Microsoft.

- O Goban desativa a telemetria do ONNX Runtime.
- O DirectML pode enviar dados de diagnóstico à Microsoft, conforme permitem as configurações de dados de diagnóstico do Windows. Consulte a declaração de privacidade da Microsoft: https://aka.ms/privacy.

## Steam e Microsoft Store

Se você obteve o Goban pela Steam ou pela Microsoft Store, essa plataforma trata a sua conta e as atualizações, de acordo com a sua própria política de privacidade.

## Seus direitos

O Goban não guarda nenhum dado sobre você fora do seu computador: desinstalar o Goban e excluir as suas pastas exclui os dados acima. Se você permaneceu conectado ao OGS, saia da conta antes, ou exclua a entrada que começa com Goban/OGS no Gerenciador de Credenciais do Windows.

Para os dados mantidos pelo OGS, pela Steam ou pela Microsoft, entre em contato com eles.

Para qualquer dúvida sobre esta política, ou para exercer os seus direitos nos termos do Regulamento Geral sobre a Proteção de Dados (acesso, retificação, apagamento, oposição), entre em contato pelo e-mail [contact@itamago.com](mailto:contact@itamago.com). Você também pode apresentar uma reclamação à sua autoridade de proteção de dados; na França, a CNIL.

## Alterações

Uma alteração desta política é publicada nesta página com a sua data e anunciada nas notas de versão do Goban.
