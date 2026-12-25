# Demo video script (~2 min)
0:00 Logo + title: "BanjirSiaga — hujan 72 jam, jadi warna siaga untuk warga."
0:10 Problem: RT/RW staff at night, rain rising, forecast apps show millimetres nobody can act on.
0:25 Dashboard (mobile): Medan ORANYE 80.9 mm/72 jam + action text. Scroll ranking 12 kota.
0:50 Tap Jakarta: detail + daily chart (30 hari lalu biru, 7 hari prakiraan emas).
1:05 Behind it: terminal `python3 src/analyze_chdb.py` — ClickHouse 26.12.1.1, 10,656 baris, query 18 ms. Show schema.sql MergeTree + queries.sql Q1/Q2.
1:30 Langfuse trace export + AWS blueprint diagram (Lambda→S3→ClickHouse Cloud→Amplify), honest "blueprint, siap deploy".
1:50 Close: "Bukan pengganti BMKG. Warna + tindakan, untuk yang bergerak pertama." Repo + demo URL.
