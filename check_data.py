import json
data = json.load(open('data.json', encoding='utf-8'))
print(f'data.json has {len(data)} entries')
print('First 3 entries:')
for i in range(3):
    print(f'\n{i+1}. Q: {data[i]["question"]}')
    print(f'   A: {data[i]["answer"][:80]}...')
