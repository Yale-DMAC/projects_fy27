import csv, json, time
from pathlib import Path as Pather
from connections import API as api

def get(uri, err_writer, env = 'test'):
    '''Retrieves records via API. Defaults to test if no env argument is provided.
    Relies on the connections folder for API details.'''    
    if api.connect(env):
        response = api.client.get(uri)
        code = response.status_code
        if code == 200:
            result = response.json()
            return result
        else:
            error = response.text
            error = json.loads(error)
            to_csv(uri, code, error, err_writer)
            return

def post(uri, data, writer, err_writer, env = 'test'):
    '''Updates records via API. Defaults to test if no env argument is provided.
    Relies on the connections folder for API details.'''
    if api.connect(env):
        response = api.client.post(uri, json=data)
        code = response.status_code
        if code == 200:
            result = response.json()
            to_csv(uri, code, result, writer)
            return result
        else:
            try:
                error = response.text
                error = json.loads(error)
                to_csv(uri, code, error, err_writer)
            except json.JSONDecodeError:
                error = response.text
                to_csv(uri, code, error, err_writer)
            return error

def csv_config(path, name = 'results'):
    '''Creates the folder if it doesn't already exist, then creates a csv that can be used as an arg in to_csv.'''
    Pather(f"{path}").mkdir(parents=True, exist_ok=True)
    date_str = date_str = time.strftime("%y%m%d")
    updatefile = open(f'{path}/{date_str}_{name}.csv', 'a', encoding='utf8', newline='')
    writer = csv.DictWriter(updatefile, fieldnames=['uri', 'code', 'result'])
    writer.writeheader()
    return writer

def to_csv(uri, code, result, writer):
    '''Writes 3 columns to an earlier configured csv.'''
    row_dict = {}
    row_dict['uri'] = uri
    row_dict['code'] = code
    row_dict['result'] = result
    writer.writerow(row_dict)	

def default_json(row):
    '''Used as the default template for process_csv if no template is provided.'''
    return {f"col_{i}": value for i, value in enumerate(row)}

def process_csv(file, template = default_json):
    '''This will by default process the csv into a json with col_#: data for each column in each row.
    To format it into json you prefer, create a function in your script that returns the json format
    and when you call this function do process_csv(file, function) instead of just process_csv(file).
    example:
    def make_json(row):
        return {'uri': row[0], 'title': row[1]}    
    '''
    values = {}
    with open(file, newline='', encoding='utf-8-sig') as csvfile:
        reader = csv.reader(csvfile)
        for i, row in enumerate(reader, start=1):
            if row:
                values[i] = template(row)
    return values

def backup(uri, data, path):
    '''Creates a backups folder if it doesn't already exist in your main folder.
    Names the file after the uri (e.g. 'repositories_3_archival_object_312456.json')
    Save back up jsons in the backups folder.
    '''
    Pather(f"{path}/backups").mkdir(parents=True, exist_ok=True)
    with open(f"{path}/backups/{uri.replace('/','_')}.json", 'w', encoding='utf8') as outfile:
	    json.dump(data, outfile, sort_keys=True, indent=4)
