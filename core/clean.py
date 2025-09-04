with open('n.txt', 'r', encoding='utf-8') as infile:
    content = infile.read()

cleaned_content = content.replace('\x00', '')

with open('output.txt', 'w', encoding='utf-8') as outfile:
    outfile.write(cleaned_content)