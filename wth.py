import forecast
from pprint import pprint
from datetime import datetime

# pprint()
data = forecast.get_forecast(59.42747585559064, 24.535847229404514)

for row in data['properties']['timeseries']:
    local_time = datetime.fromisoformat(row['time']).astimezone()
    print(local_time.strftime('%d.%m.%Y %H:%M') + ':', row['data']['instant']['details']['air_temperature'], data['properties']['meta']['units']['air_temperature'])