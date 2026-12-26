#!/usr/bin/env bash
# Real data fetch for Track 7 day 8. Pulled live 2026-12-26.
set -e
D="${1:-data}"
mkdir -p "$D"

# NASA POWER Kuwait City daily 2024
curl -sS -o "$D/nasa_power_kw.json" \
  "https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M,ALLSKY_SFC_SW_DWN,RH2M,WS2M&community=RE&longitude=47.9774&latitude=29.3759&start=20240101&end=20241231&format=JSON"

# CoinGecko Bitcoin market chart 90 days -> daily aggregate
curl -sS -o "$D/_cg_raw.json" \
  "https://api.coingecko.com/api/v3/coins/bitcoin/market_chart?vs_currency=usd&days=90"
python3 - "$D" <<'PY'
import json, datetime, sys, os
d=json.load(open(os.path.join(sys.argv[1],'_cg_raw.json')))
by={}
for ts,p in d['prices']:
    dt=datetime.datetime.fromtimestamp(ts/1000, datetime.timezone.utc).date().isoformat()
    by.setdefault(dt,{})['price']=p
for ts,v in d['total_volumes']:
    dt=datetime.datetime.fromtimestamp(ts/1000, datetime.timezone.utc).date().isoformat()
    by.setdefault(dt,{})['volume']=v
rows=[{"date":k,"price_usd":round(v['price'],2),"volume_usd":round(v.get('volume',0),2)} for k,v in sorted(by.items())]
json.dump(rows, open(os.path.join(sys.argv[1],'coingecko_btc_daily.json'),'w'), indent=2)
os.remove(os.path.join(sys.argv[1],'_cg_raw.json'))
PY

# Open-Meteo Monaco 90 past + 14 forecast
curl -sS -o "$D/openmeteo_monaco.json" \
  "https://api.open-meteo.com/v1/forecast?latitude=43.7384&longitude=7.4246&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,windspeed_10m_max,weathercode&timezone=Europe/Monaco&past_days=90&forecast_days=14"

echo "done: $D"
