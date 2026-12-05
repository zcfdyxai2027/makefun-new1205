# World in Brief — December 5, 2026 Global News Infographic

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/zcfdyxai2027/makefun-new1205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/zcfdyxai2027/makefun-new1205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

Entry for the [make.fun December 5, 2026 Global News in One Image Bounty](https://make.fun/bounty/news-image-20261205) (`slug: news-image-20261205`).

![World in Brief — Dec 05, 2026](entry.png)

## Overview

`main.py` renders a deterministic, publication-grade `1024x1024` RGB PNG briefing summarizing six defining global news dispatches from **Saturday, December 5, 2026**:

1. **Top Story · Asia-Pacific** — Papua clashes leave 62 dead as Indonesia orders security inquiry *(AP News, Straits Times)*
2. **Europe & Security** — Blast at Russia's Sarov nuclear center kills five *(Reuters, CFR)*
3. **Americas** — Cuba scrambles jets as mystery plane drops leaflets over Havana *(AP News, BBC)*
4. **Markets & AI** — Wall Street slides on AI revenue jitters and tech rotation *(Reuters, Bloomberg)*
5. **Middle East** — US F-16 crashes near Hormuz; Saudi defenses down missile *(AP News, Al Jazeera)*
6. **Diplomacy & UN** — Putin expected to skip Miami G20; UN warns on Gaza floods *(Straits Times, UN News)*

## Visual & Technical Highlights

- **Asymmetric Swiss Grid Editorial Style**: Inspired by *The Economist* and *Monocle* print editions with warm paper ground (`#F5F2EB`), ivory cards (`#FCFBF8`), deep forest ink (`#142D26`), and terracotta alert accents (`#C74B32`).
- **2x Supersampled Vector Rendering**: Drawn at `2048x2048` with true RGBA alpha-composited diagrams and downsampled via `LANCZOS` to a crisp `1024x1024` RGB PNG (`461,090` bytes, strictly `IHDR`/`IDAT`/`IEND` chunks).
- **100% Deterministic & Offline**: Zero network calls, zero randomness, zero timestamps, zero PNG text metadata chunks — consecutive runs produce byte-identical output (`sha256: b3e4f6faf1bbb7b186f59515c18be6c694f1814ed40b115f1ff4affaa20a1cce`).
- **Cross-Font Zero-Crash Typography**: Uses an 8% horizontal safety margin (`safe_w = int(max_w * 0.92)`), adaptive font shrinking, word wrapping, graceful ellipsis truncation, and vertical height budgeting — verified with macOS system fonts, Pillow's bitmap `load_default()`, and wide monospace `Courier New`.

## Quick Start

```bash
pip install -r requirements.txt
python3 main.py -o entry.png
```

## License

MIT License — see [LICENSE](LICENSE).
