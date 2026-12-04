import requests
response = requests.get('https://tbg.edupage.org/timetable/')

if response.status_code == 200:
    with open('tbg.edupage_leht.html', 'w', encoding='UTF-8') as file:
        file.write(response.text)
        
print('Done')
