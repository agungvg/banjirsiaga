"""Transparent risk heuristic — shared by CLI, API, tests. NOT an official BMKG warning."""
def tier(next72_mm: float) -> dict:
    if next72_mm >= 150: return {"tier":"MERAH","label":"MERAH — siaga banjir","action":"Siapkan posko, cek drainase & sungai, siagakan perahu/evakuasi warga bantaran.","color":"#c0392b"}
    if next72_mm >= 80:  return {"tier":"ORANYE","label":"ORANYE — waspada","action":"Pantau sungai tiap 3 jam, bersihkan saluran, ingatkan warga dataran rendah.","color":"#e67e22"}
    if next72_mm >= 30:  return {"tier":"KUNING","label":"KUNING — pantau","action":"Cek prakiraan lagi besok pagi, pastikan saluran tidak tersumbat.","color":"#b7950b"}
    return {"tier":"HIJAU","label":"HIJAU — aman","action":"Tidak ada tindakan khusus. Tetap pantau prakiraan harian.","color":"#1e8449"}
