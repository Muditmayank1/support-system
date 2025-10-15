import requests

base='http://127.0.0.1:8000'
# 1) Invalid POST to trigger 422
r1 = requests.post(base+'/chat', json={'text':'hello'})
print('Invalid POST status:', r1.status_code)
print(r1.text[:300])

# 2) Valid POST
payload = {'message':'I forgot my password','session_id':'session-1234'}
r2 = requests.post(base+'/chat', json=payload)
print('\nValid POST status:', r2.status_code)
try:
    print(r2.json())
except Exception as e:
    print('Valid POST response text:', r2.text[:400])
