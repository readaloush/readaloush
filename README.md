<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/dark/hero.svg">
  <img src="assets/light/hero.svg" width="100%" alt="read aloush, AI and embedded software engineer">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/dark/about.svg">
  <img src="assets/light/about.svg" width="100%" alt="Projects and milestones as a git log">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/dark/stack.svg">
  <img src="assets/light/stack.svg" width="100%" alt="Tools I work with">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/dark/stats.svg">
  <img src="assets/light/stats.svg" width="100%" alt="GitHub numbers for the last year">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/dark/streak.svg">
  <img src="assets/light/streak.svg" width="100%" alt="Contribution graph for the last year">
</picture>

</div>

### Projects with live demos

Every demo runs the model inside the page; nothing you draw, upload or type leaves your device.

| Project | What it is | Result | Links |
| --- | --- | --- | --- |
| **Basira** بصيرة | Brain MRI tumor classification (4 classes) evaluated without the train/test leakage that inflates public benchmarks, plus a U-Net that outlines the tumor | 96% accuracy on a leak-free test; outline Dice 0.86 against radiologists' masks | [demo](https://readaloush.github.io/basira/) · [repo](https://github.com/readaloush/basira) |
| **Sadr** صدر | Chest X-ray classification (COVID-19, pneumonia, TB, normal): how much of the accuracy comes from the lungs, and how small the model can get | A model that never sees the lungs still finds every TB case; pruning + int8 makes it 42 times smaller | [demo](https://readaloush.github.io/sadr/) · [repo](https://github.com/readaloush/sadr) |
| **Nabd** نبض | ECG heartbeat classification on MIT-BIH, tested on patients the model has never seen | 90.8% on new patients against 98.8% when beats are shuffled; ventricular beats 93.0% sensitivity | [demo](https://readaloush.github.io/nabd/) · [repo](https://github.com/readaloush/nabd) |
| **Sanad** سند | Question answering over Saudi law in Arabic, citing the article it rests on: retriever fine-tuning and ALLaM-7B with QLoRA (in progress) | On questions people asked: dense retrieval 63% Recall@1 vs 40% for BM25 | [demo](https://readaloush.github.io/sanad/) · [repo](https://github.com/readaloush/sanad) |
| **Bahth** بحث | Photo search by text in Arabic, Turkish and English: multilingual CLIP fine-tuning, FastAPI service | Recall@1 for Arabic 24.8 → 46.5, Turkish 25.8 → 49.5 | [demo](https://readaloush.github.io/bahth/) · [repo](https://github.com/readaloush/bahth) |
| **Lawha** لوحة | Arabic licence plate recognition: YOLO11 detector + CRNN/CTC reader written in PyTorch | 92.3% of plates read fully correct end to end | [demo](https://readaloush.github.io/lawha/) · [repo](https://github.com/readaloush/lawha) |
| **Harf** حرف | Handwritten letter recognition for Arabic, Turkish and English with two small CNNs | 97.8% Arabic, 95.2% Latin on real handwriting | [demo](https://readaloush.github.io/harf/) · [repo](https://github.com/readaloush/harf) |

### Hardware and other work

| Project | What it is | Code |
| --- | --- | --- |
| **Smoke detector platform** | STM32 + FreeRTOS firmware, point-to-point LoRa, fuzzy-logic false-alarm filtering, AWS IoT Core backend, Flutter app, CV model for board serial-number recognition | closed source |
| **Automated waste sorting** | CNN on Raspberry Pi sorting five material streams in real time, ROS2 bridge to conveyor control | not public |
| **Foldable-wing UAV** | Multi-sensor air-quality payload, ML on telemetry to predict pollution patterns. Funded under TÜBİTAK 2209-A | not public |

### Reach me

[readaloush.com](https://readaloush.com) · [LinkedIn](https://linkedin.com/in/readaloush) · dev@readaloush.com

<sub>The cards above are SVG files drawn by <code>scripts/build.py</code> and refreshed every day from my GitHub numbers.</sub>
