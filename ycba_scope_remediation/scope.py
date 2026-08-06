import basefunctions as bf
from tqdm import tqdm

def update(path, value, writer, err_writer, env = 'test'):
    uri = value['uri']
    record = bf.get(uri, err_writer, env)
    bf.backup(uri, record, path)

    if value['scope']:
        for n in record['notes']:
            if n['type'] == 'scopecontent':
                check_subnotes = n.get('subnotes')
                if check_subnotes:
                    subnotes = n['subnotes'][0]
                    if 'content' in subnotes:
                        subnotes['content'] = value['scope']

    if value['physdesc']:
        for n in record['notes']:
            if n['type'] == 'physdesc':
                if 'content' in n:
                        n['content'][0] = value['physdesc']

    bf.post(uri, record, writer, err_writer, env)
    return

def make_json(row):
    return {
        'uri': f'repositories/3/archival_objects/{row[0]}',
        'scope': row[4],
        'physdesc': row[3],
        'arrangement': row[5]
    }

def main():
    env = 'production'
    path = 'files/ycba_scope'
    writer = bf.csv_config(path)
    err_writer = bf.csv_config(path, 'error')
    file = f'{path}/260716_ycba_matchpoint.csv'

    values = bf.process_csv(file, make_json)

    for i in tqdm(values, desc="Processing Records", unit="record"):
        value = values[i]
        update(path, value, writer, err_writer, env)

if __name__ == "__main__":
    main()
