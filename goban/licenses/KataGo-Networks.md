# KataGo networks used by Goban

Both stored through Git LFS (`.gitattributes`), loaded by `katago_embed::Engine` (ONNX backend, DirectML or CPU).

| File | Role | Source | Bytes | SHA-256 |
|---|---|---|---|---|
| `kata1-b18c384nbt-s9996604416-d4316597426.bin.gz` | Main network : search, analysis, full strength | `https://media.katagotraining.org/uploaded/networks/models/kata1/kata1-b18c384nbt-s9996604416-d4316597426.bin.gz` | 97 898 094 | `9d7a6afed8ff5b74894727e156f04f0cd36060a24824892008fbb6e0cba51f1d` |
| `b18c384nbt-humanv0.bin.gz` | Human SL network : human-like play from 20k to 9d (`humanSLProfile`) | `https://github.com/lightvector/KataGo/releases/download/v1.15.0/b18c384nbt-humanv0.bin.gz` | 99 066 230 | `637746e44f0efe00ad1245a50aa9bbf0716efe364c43965ead97bd6835d84ab5` |

Downloaded 2026-11-14. Human-like play loads BOTH files : the main network leads the search, the human one gives the moves a player of the chosen rank would play.

## License

From `https://katagotraining.org/network_license/` (read 2026-11-14), which covers the kata1 networks and the "KataGo Human SL Network" :

```
KataGo Neural Network License
Copyright 2026 David J Wu ("lightvector").
Permission is hereby granted, free of charge, to any person obtaining a copy of the neural net files or training weight files (the "Software"), to deal in the Software without restriction,
including without limitation the rights to use, copy, modify, merge, publish, distribute,
sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:
The above copyright notice and this permission notice shall be included in all copies or
substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT
NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```
