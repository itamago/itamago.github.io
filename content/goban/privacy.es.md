# Goban - Política de privacidad

*Última actualización: 21 de diciembre de 2026*

Goban es un juego de go que se ejecuta en su equipo. Esta política explica qué datos trata Goban, adónde van y cuáles son sus derechos.

## Responsable

Pacôme Danhiez, editor de Goban. Contacto: [contact@itamago.com](mailto:contact@itamago.com).

## Lo que permanece en su equipo

- **Sus partidas**: se guardan como archivos SGF en `Documents\Goban\Games`, con su rango frente a KataGo; una partida que abra desde otra carpeta se guarda en esa carpeta. Sus partidas contra KataGo, el motor de go de Goban, se juegan en este equipo, en su tarjeta gráfica o en su procesador: nada de ellas se envía a ninguna parte.
- **Sus ajustes**: se guardan en un archivo de este equipo, en `%LOCALAPPDATA%\Itamago\Goban`.
- **El registro**: un archivo de texto escrito en este equipo, `Goban.log` en `%LOCALAPPDATA%\Itamago\Goban`, para ayudar a corregir problemas. En cada inicio de Goban se conserva el anterior como `Goban.previous.log` y se reemplaza el más antiguo. No contiene ninguna contraseña, ningún token de inicio de sesión ni ningún mensaje de chat. Acerca de Goban abre su carpeta.
- **Los informes de fallos**: si Goban se detiene inesperadamente, se escribe un informe de fallo (un minivolcado: parte de lo que Goban tenía en memoria en ese momento) en `%LOCALAPPDATA%\Itamago\Goban\crashes`. Puede contener un fragmento de lo que Goban mostraba, como el nombre de un jugador. Permanece en este equipo: Goban nunca lo envía, y usted decide si lo envía a su editor.

Goban no envía nada a su editor. No tiene publicidad, ni analítica, ni seguimiento.

## Lo que va a Online-Go.com

Goban juega en línea a través del Online Go Server («OGS», https://online-go.com), un servicio de terceros.

- **Al iniciarse Goban**, se conecta a online-go.com para mostrar las partidas en directo: sin ninguna cuenta, o con la suya si dejó la sesión iniciada. Como en cualquier sitio web, OGS recibe entonces la dirección IP de su conexión.
- **Cuando inicia sesión**, la página de inicio de sesión de OGS se abre en su navegador: Goban nunca ve su contraseña. OGS entrega entonces a Goban tokens de inicio de sesión. Para que su sesión siga iniciada de un inicio al siguiente, Goban conserva uno de ellos en el Administrador de credenciales de Windows, protegido por su cuenta de Windows; los demás permanecen en memoria mientras Goban se ejecuta. Ninguno se escribe nunca en un archivo ni en el registro. Al cerrar la sesión se elimina de este equipo y se pide a OGS que lo revoque.
- **Cuando juega, observa o desafía**, Goban envía sus jugadas y sus desafíos a OGS, que se los muestra a los demás jugadores.

Lo que OGS hace con estos datos se describe en su propia política de privacidad: https://online-go.com/docs/privacy-policy.

## Los componentes de Microsoft

Goban ejecuta KataGo mediante ONNX Runtime y DirectML, componentes de Microsoft.

- Goban desactiva la telemetría de ONNX Runtime.
- DirectML puede enviar datos de diagnóstico a Microsoft, según lo permitan los ajustes de datos de diagnóstico de Windows. Consulte la declaración de privacidad de Microsoft: https://aka.ms/privacy.

## Steam y Microsoft Store

Si obtuvo Goban a través de Steam o de Microsoft Store, esa plataforma gestiona su cuenta y las actualizaciones, conforme a su propia política de privacidad.

## Sus derechos

Goban no conserva ningún dato sobre usted fuera de su equipo: desinstalar Goban y eliminar sus carpetas elimina los datos anteriores. Si dejó la sesión iniciada en OGS, cierre primero la sesión, o elimine la entrada que empieza por Goban/OGS en el Administrador de credenciales de Windows.

Para los datos que conservan OGS, Steam o Microsoft, diríjase a ellos.

Para cualquier pregunta sobre esta política, o para ejercer sus derechos conforme al Reglamento General de Protección de Datos (acceso, rectificación, supresión, oposición), escriba a [contact@itamago.com](mailto:contact@itamago.com). También puede presentar una reclamación ante su autoridad de protección de datos; en Francia, la CNIL.

## Cambios

Todo cambio de esta política se publica en esta página con su fecha y se anuncia en las notas de la versión de Goban.
