import json

def format_json_single_line(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('[\n')
        f.write(',\n'.join(json.dumps(entry, ensure_ascii=False) for entry in data))
        f.write('\n]')

if __name__ == "__main__":
    input_file = '/Users/virginiahamra/Documents/code/sura/scripts/input.json'
    output_file = 'output.json'
    format_json_single_line(input_file, output_file)
    print(f"Formatted JSON saved to {output_file}")
