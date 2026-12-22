# Goban - 隱私權政策

*最後更新：2026年12月21日*

Goban 是在您的電腦上執行的圍棋遊戲。本政策說明 Goban 處理哪些資料、這些資料流向何處，以及您的權利。

## 負責人

Pacôme Danhiez，Goban 的發行者。聯絡方式：[contact@itamago.com](mailto:contact@itamago.com)。

## 留在您電腦上的資料

- **您的對局**：以 SGF 檔案儲存於 `Documents\Goban\Games`，並附上您對 KataGo 的段級；若您從其他資料夾開啟對局檔案，則會儲存在該資料夾中。您與 KataGo（Goban 的圍棋引擎）的對局，都在這台電腦上，由其顯示卡或處理器進行：與對局有關的任何資料都不會傳送到任何地方。
- **您的設定**：儲存在這台電腦上的一個檔案中，位於 `%LOCALAPPDATA%\Itamago\Goban`。
- **記錄檔**：寫在這台電腦上的文字檔，即 `%LOCALAPPDATA%\Itamago\Goban` 中的 `Goban.log`，用來協助排除問題。每次啟動 Goban 時，會將前一份保留為 `Goban.previous.log`，並取代更早的一份。其中不含密碼、登入權杖或聊天訊息。「關於 Goban」可開啟其資料夾。
- **當機報告**：如果 Goban 意外停止，會在 `%LOCALAPPDATA%\Itamago\Goban\crashes` 寫入一份當機報告（minidump：Goban 當時記憶體中的一部分內容）。其中可能含有 Goban 當時所顯示內容的片段，例如某位棋手的名稱。它只會留在這台電腦上：Goban 絕不會傳送它，是否將它寄給發行者，由您決定。

Goban 不會向其發行者傳送任何資料。它沒有廣告、沒有分析，也沒有追蹤。

## 傳送到 Online-Go.com 的資料

Goban 透過 Online Go Server（「OGS」，https://online-go.com）進行線上對弈，這是一項第三方服務。

- **Goban 啟動時**，會連線到 online-go.com 以顯示進行中的對局：不需要任何帳號；若您保持登入，則使用您的帳號。和任何網站一樣，OGS 此時會收到您連線的 IP 位址。
- **當您登入時**，OGS 的登入頁面會在您的瀏覽器中開啟：Goban 絕不會看到您的密碼。OGS 隨後會給 Goban 登入權杖。為了讓您在每次啟動之間保持登入，Goban 會將其中一個保存在 Windows 認證管理員中，並受您的 Windows 帳號保護；其餘的在 Goban 執行期間只留在記憶體中。這些權杖絕不會寫入檔案或記錄檔。登出時，會從這台電腦刪除該權杖，並請 OGS 撤銷它。
- **當您對弈、觀戰或發出挑戰時**，Goban 會將您的棋步與挑戰傳送給 OGS，由 OGS 顯示給其他棋手。

OGS 如何處理這些資料，請見其自身的隱私權政策：https://online-go.com/docs/privacy-policy。

## Microsoft 的元件

Goban 透過 ONNX Runtime 與 DirectML 執行 KataGo，這兩者都是 Microsoft 的元件。

- Goban 會關閉 ONNX Runtime 的遙測。
- DirectML 可能會依 Windows 診斷資料設定所允許的範圍，向 Microsoft 傳送診斷資料。請參閱 Microsoft 隱私權聲明：https://aka.ms/privacy。

## Steam 與 Microsoft Store

如果您是透過 Steam 或 Microsoft Store 取得 Goban，則由該平台依其自身的隱私權政策，處理您的帳號與更新。

## 您的權利

Goban 不會在您的電腦之外保留任何與您有關的資料：解除安裝 Goban 並刪除其資料夾，就會刪除上述資料。如果您一直保持登入 OGS，請先登出，或在 Windows 認證管理員中，刪除以 Goban/OGS 開頭的項目。

對於 OGS、Steam 或 Microsoft 所持有的資料，請聯絡它們。

如對本政策有任何疑問，或欲行使您依《一般資料保護規則》（GDPR）享有的權利（存取、更正、刪除、反對），請聯絡 [contact@itamago.com](mailto:contact@itamago.com)。您亦可向您的資料保護主管機關提出申訴；在法國，則為 CNIL。

## 變更

本政策如有變更，將連同日期公布於本頁，並在 Goban 的版本說明中公告。
