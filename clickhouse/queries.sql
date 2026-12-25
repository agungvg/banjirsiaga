-- Q1: 72-hour accumulation per city (past observed + next-72h forecast split)
SELECT city,
       round(sumIf(precip_mm, kind='observed_past' AND ts_local >= now() - INTERVAL 72 HOUR),1) AS past72_mm,
       round(sumIf(precip_mm, kind='forecast' AND ts_local < now() + INTERVAL 72 HOUR),1) AS next72_mm
FROM banjirsiaga.rain_hourly GROUP BY city ORDER BY next72_mm DESC;

-- Q2: Risk tier for non-technical RT / village staff (plain-language bands)
-- Bands are a transparent heuristic on next-72h rain, NOT an official BMKG warning.
SELECT city, next72_mm,
  multiIf(next72_mm >= 150, 'MERAH — siaga banjir',
          next72_mm >= 80,  'ORANYE — waspada',
          next72_mm >= 30,  'KUNING — pantau',
                            'HIJAU — aman') AS risk_tier
FROM (SELECT city, round(sumIf(precip_mm, kind='forecast' AND ts_local < now()+INTERVAL 72 HOUR),1) AS next72_mm
      FROM banjirsiaga.rain_hourly GROUP BY city)
ORDER BY next72_mm DESC;

-- Q3: City ranking — wettest last 30 days + peak hour
SELECT city, round(sum(precip_mm),1) AS total_30d_mm, round(max(precip_mm),1) AS peak_hour_mm,
       countIf(precip_mm >= 10) AS heavy_hours_ge10mm
FROM banjirsiaga.rain_hourly WHERE kind='observed_past'
GROUP BY city ORDER BY total_30d_mm DESC;

-- Q4: Daily series for one city (dashboard chart)
SELECT toDate(ts_local) AS day, round(sum(precip_mm),1) AS mm
FROM banjirsiaga.rain_hourly WHERE city='Jakarta'
GROUP BY day ORDER BY day;

-- Q5: Hour-of-day pattern (when does heavy rain hit? for ronda/jaga planning)
SELECT toHour(ts_local) AS hour_wib, round(avg(precip_mm),3) AS avg_mm, countIf(precip_mm>=5) AS heavy_hits
FROM banjirsiaga.rain_hourly GROUP BY hour_wib ORDER BY hour_wib;
