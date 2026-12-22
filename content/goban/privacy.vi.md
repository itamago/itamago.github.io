# Goban - Chính sách quyền riêng tư

*Cập nhật lần cuối: ngày 21 tháng 12 năm 2026*

Goban là một trò chơi cờ vây chạy trên máy tính của bạn. Chính sách này giải thích Goban xử lý những dữ liệu nào, dữ liệu đó đi đến đâu, và các quyền của bạn.

## Ai chịu trách nhiệm

Pacôme Danhiez, nhà phát hành của Goban. Liên hệ: [contact@itamago.com](mailto:contact@itamago.com).

## Những gì ở lại trên máy tính của bạn

- **Các ván cờ của bạn**: được lưu dưới dạng tệp SGF trong `Documents\Goban\Games`, cùng với thứ hạng của bạn so với KataGo; một tệp ván cờ bạn mở từ thư mục khác sẽ được lưu trong thư mục đó. Các ván của bạn với KataGo, engine cờ vây của Goban, được chơi ngay trên máy tính này, trên card đồ họa hoặc bộ xử lý của nó: không có gì về chúng được gửi đi đâu cả.
- **Các cài đặt của bạn**: được lưu trong một tệp trên máy tính này, tại `%LOCALAPPDATA%\Itamago\Goban`.
- **Nhật ký**: một tệp văn bản được ghi trên máy tính này, `Goban.log` trong `%LOCALAPPDATA%\Itamago\Goban`, để giúp khắc phục sự cố. Mỗi lần khởi động Goban giữ lại nhật ký trước đó dưới tên `Goban.previous.log` và thay thế bản cũ hơn. Nó không chứa mật khẩu, mã đăng nhập hay tin nhắn trò chuyện nào. Mục Giới thiệu Goban mở thư mục của nó.
- **Báo cáo sự cố**: nếu Goban dừng đột ngột, một báo cáo sự cố (một minidump: một phần những gì Goban lưu trong bộ nhớ vào thời điểm đó) được ghi trong `%LOCALAPPDATA%\Itamago\Goban\crashes`. Nó có thể chứa một đoạn của những gì Goban đang hiển thị, chẳng hạn tên một người chơi. Nó ở lại trên máy tính này: Goban không bao giờ gửi nó đi, và bạn tự quyết định có gửi nó cho nhà phát hành hay không.

Goban không gửi gì cho nhà phát hành của nó. Goban không có quảng cáo, không có phân tích và không theo dõi.

## Những gì đi đến Online-Go.com

Goban chơi trực tuyến thông qua Online Go Server (“OGS”, https://online-go.com), một dịch vụ của bên thứ ba.

- **Khi Goban khởi động**, nó kết nối đến online-go.com để hiển thị các ván đang diễn ra: không cần tài khoản, hoặc bằng tài khoản của bạn nếu bạn vẫn còn đăng nhập. Như với mọi trang web, OGS khi đó nhận được địa chỉ IP của kết nối của bạn.
- **Khi bạn đăng nhập**, trang đăng nhập của OGS mở trong trình duyệt của bạn: Goban không bao giờ thấy mật khẩu của bạn. Sau đó OGS trao cho Goban các mã đăng nhập. Để bạn vẫn đăng nhập từ lần khởi động này sang lần khác, Goban giữ một trong số đó trong Windows Credential Manager, được bảo vệ bởi tài khoản Windows của bạn; các mã còn lại ở trong bộ nhớ khi Goban đang chạy. Không mã nào từng được ghi vào tệp hay vào nhật ký. Đăng xuất sẽ xóa mã đó khỏi máy tính này và yêu cầu OGS thu hồi nó.
- **Khi bạn chơi, xem hoặc thách đấu**, Goban gửi các nước đi và lời thách đấu của bạn đến OGS, nơi hiển thị chúng cho những người chơi khác.

Việc OGS làm gì với những dữ liệu này được mô tả trong chính sách quyền riêng tư riêng của họ: https://online-go.com/docs/privacy-policy.

## Các thành phần của Microsoft

Goban chạy KataGo thông qua ONNX Runtime và DirectML, các thành phần của Microsoft.

- Goban tắt tính năng thu thập dữ liệu từ xa của ONNX Runtime.
- DirectML có thể gửi dữ liệu chẩn đoán cho Microsoft, theo những gì cài đặt dữ liệu chẩn đoán của Windows cho phép. Xem tuyên bố về quyền riêng tư của Microsoft: https://aka.ms/privacy.

## Steam và Microsoft Store

Nếu bạn nhận được Goban qua Steam hoặc Microsoft Store, nền tảng đó xử lý tài khoản và các bản cập nhật của bạn, theo chính sách quyền riêng tư riêng của họ.

## Các quyền của bạn

Goban không giữ dữ liệu nào về bạn bên ngoài máy tính của bạn: gỡ cài đặt Goban và xóa các thư mục của nó sẽ xóa các dữ liệu nêu trên. Nếu bạn vẫn còn đăng nhập OGS, hãy đăng xuất trước, hoặc xóa mục bắt đầu bằng Goban/OGS trong Windows Credential Manager.

Đối với dữ liệu do OGS, Steam hoặc Microsoft nắm giữ, hãy liên hệ với họ.

Với mọi câu hỏi về chính sách này, hoặc để thực hiện các quyền của bạn theo Quy định chung về bảo vệ dữ liệu (truy cập, chỉnh sửa, xóa, phản đối), hãy liên hệ [contact@itamago.com](mailto:contact@itamago.com). Bạn cũng có thể khiếu nại với cơ quan bảo vệ dữ liệu của mình; tại Pháp, đó là CNIL.

## Thay đổi

Mọi thay đổi của chính sách này được công bố trên trang này kèm ngày tháng, và được thông báo trong ghi chú phát hành của Goban.
